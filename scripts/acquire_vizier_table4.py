"""Acquire and validate the published VizieR CPVS Table 4.

This is a bounded reference-data acquisition. It preserves the raw file only in
the runner's temporary directory and emits a small evidence manifest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen
from typing import Any

SOURCE_URLS = (
    "https://cdsarc.cds.unistra.fr/ftp/J/ApJ/932/118/table4.dat",
    "https://vizier.cfa.harvard.edu/ftp/J/ApJ/932/118/table4.dat",
)
SOURCE_DOI = "10.26093/cds/vizier/ba-x4-3p"
EXPECTED_ROWS = 730184
RECORD_LENGTH_BYTES = 63
MAX_SIZE_BYTES = 60_000_000
HTTP_TIMEOUT_SECONDS = 120
CHUNK_BYTES = 1024 * 1024


def _hashes(path: Path) -> dict[str, str]:
    md5 = hashlib.md5(usedforsecurity=False)
    sha256 = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK_BYTES), b""):
            md5.update(chunk)
            sha256.update(chunk)
    return {"md5": md5.hexdigest(), "sha256": sha256.hexdigest()}


def _download(url: str, target: Path) -> dict[str, str | None]:
    request = Request(
        url,
        headers={"User-Agent": "ztf-classifier-cpvs-audit/1.0"},
    )
    with urlopen(request, timeout=HTTP_TIMEOUT_SECONDS) as response:
        headers = response.headers
        content_length = headers.get("Content-Length")
        if content_length is not None:
            try:
                declared_size = int(content_length)
            except ValueError as exc:
                raise RuntimeError("VizieR Content-Length is not an integer") from exc
            if declared_size > MAX_SIZE_BYTES:
                raise RuntimeError(
                    f"VizieR table exceeds the {MAX_SIZE_BYTES}-byte limit: "
                    f"Content-Length={declared_size}"
                )

        downloaded = 0
        with target.open("wb") as handle:
            while chunk := response.read(CHUNK_BYTES):
                downloaded += len(chunk)
                if downloaded > MAX_SIZE_BYTES:
                    raise RuntimeError(
                        f"VizieR table exceeds the {MAX_SIZE_BYTES}-byte limit"
                    )
                handle.write(chunk)

        if content_length is not None and downloaded != int(content_length):
            raise RuntimeError(
                "VizieR Content-Length mismatch: "
                f"expected {content_length}, received {downloaded}"
            )
        return {
            "content_length": content_length,
            "etag": headers.get("ETag"),
            "last_modified": headers.get("Last-Modified"),
        }


def _parse_record(record: bytes) -> dict[str, str]:
    if len(record) != RECORD_LENGTH_BYTES:
        raise ValueError(
            f"Table 4 record length mismatch: expected {RECORD_LENGTH_BYTES}, "
            f"got {len(record)}"
        )
    try:
        return {
            "ztf": record[0:22].decode("ascii").strip(),
            "id": record[23:29].decode("ascii").strip(),
            "class": record[30:35].decode("ascii").strip(),
            "ra": record[36:45].decode("ascii").strip(),
            "dec": record[46:55].decode("ascii").strip(),
            "score": record[56:63].decode("ascii").strip(),
        }
    except UnicodeDecodeError as exc:
        raise ValueError("Table 4 contains non-ASCII bytes") from exc


def validate_table(
    path: Path,
    *,
    expected_rows: int = EXPECTED_ROWS,
    expected_sha256: str | None = None,
) -> dict[str, Any]:
    row_count = 0
    ztf_names: set[str] = set()
    internal_ids: set[str] = set()
    class_counts: dict[str, int] = {}
    duplicate_ztf_names = 0
    duplicate_internal_ids = 0
    first_record: dict[str, str] | None = None

    with path.open("rb") as handle:
        for raw_line in handle:
            record = raw_line.rstrip(b"\r\n")
            if not record:
                raise ValueError("Table 4 contains an empty record")
            parsed = _parse_record(record)
            row_count += 1
            if not parsed["ztf"]:
                raise ValueError(f"Table 4 row {row_count} has an empty ZTF identifier")
            if not parsed["id"].isdigit():
                raise ValueError(f"Table 4 row {row_count} has a non-numeric internal ID")
            if not parsed["class"]:
                raise ValueError(f"Table 4 row {row_count} has an empty class")
            for field in ("ra", "dec", "score"):
                try:
                    numeric_value = float(parsed[field])
                    if not math.isfinite(numeric_value):
                        raise ValueError(f"Table 4 row {row_count} has a non-finite {field} value")
                except ValueError as exc:
                    raise ValueError(
                        f"Table 4 row {row_count} has an invalid {field} value"
                    ) from exc

            if parsed["ztf"] in ztf_names:
                duplicate_ztf_names += 1
            ztf_names.add(parsed["ztf"])
            if parsed["id"] in internal_ids:
                duplicate_internal_ids += 1
            internal_ids.add(parsed["id"])
            class_counts[parsed["class"]] = class_counts.get(parsed["class"], 0) + 1
            if first_record is None:
                first_record = parsed

    if row_count != expected_rows:
        raise ValueError(
            f"Table 4 row count mismatch: expected {expected_rows}, got {row_count}"
        )
    if duplicate_ztf_names:
        raise ValueError(f"Table 4 has {duplicate_ztf_names} duplicate ZTF identifiers")

    hashes = _hashes(path)
    if expected_sha256 is not None and hashes["sha256"] != expected_sha256:
        raise ValueError(
            f"Table 4 SHA-256 mismatch: expected {expected_sha256}, "
            f"got {hashes['sha256']}"
        )
    return {
        "row_count": row_count,
        "record_length_bytes": RECORD_LENGTH_BYTES,
        "unique_ztf_identifiers": len(ztf_names),
        "unique_internal_ids": len(internal_ids),
        "duplicate_ztf_identifiers": duplicate_ztf_names,
        "duplicate_internal_ids": duplicate_internal_ids,
        "class_counts": dict(sorted(class_counts.items())),
        "first_record_sample": first_record,
        **hashes,
    }


def acquire(
    output_dir: Path,
    *,
    expected_sha256: str | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "table4.dat"
    temporary = output_dir / ".table4.dat.part"
    target.unlink(missing_ok=True)
    last_error: Exception | None = None
    response_metadata: dict[str, str | None] = {}
    successful_url: str | None = None

    # Two bounded attempts: primary CDS endpoint, then one VizieR mirror.
    for url in SOURCE_URLS:
        temporary.unlink(missing_ok=True)
        try:
            response_metadata = _download(url, temporary)
            validation = validate_table(
                temporary,
                expected_sha256=expected_sha256,
            )
            temporary.replace(target)
            successful_url = url
            break
        except (OSError, URLError, RuntimeError, ValueError) as exc:
            last_error = exc
            temporary.unlink(missing_ok=True)
    else:
        raise RuntimeError(
            f"VizieR Table 4 acquisition failed after two endpoints: {last_error}"
        ) from last_error

    manifest = {
        "source": "VizieR J/ApJ/932/118/table4.dat",
        "doi": SOURCE_DOI,
        "source_url": successful_url,
        "rights_status": (
            "Refer to CDS usage; commercial reuse and redistribution terms "
            "not yet verified"
        ),
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "file_name": target.name,
        "file_size_bytes": target.stat().st_size,
        "max_size_bytes": MAX_SIZE_BYTES,
        "expected_sha256": expected_sha256,
        "http": response_metadata,
        "validation": validation,
        "raw_file_retained_in_artifact": False,
    }
    manifest_path = output_dir / "table4_evidence.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-sha256")
    args = parser.parse_args()
    manifest = acquire(args.output_dir, expected_sha256=args.expected_sha256)
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
