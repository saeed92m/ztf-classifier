"""Acquire and hash bounded Phase Alpha label-source snapshots.

Raw files are downloaded to a temporary directory and removed after inspection.
Only a compact manifest is retained. No raw dataset is uploaded as a workflow artifact.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import tempfile
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

import pyarrow.parquet as pq
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ztf_classifier.validation.sources import get_source

CONFIG = Path("configs/datasets/phase_alpha_public_sources.json")


def _session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.headers.update({"User-Agent": "ztf-classifier-source-snapshot/1"})
    return session


def _download(session: requests.Session, url: str, destination: Path) -> dict[str, Any]:
    digest = hashlib.sha256()
    size = 0
    with session.get(url, stream=True, timeout=(20, 180)) as response:
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "")
        with destination.open("wb") as stream:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                stream.write(chunk)
                digest.update(chunk)
                size += len(chunk)
        return {
            "http_status": response.status_code,
            "content_type": content_type,
            "size_bytes": size,
            "sha256": digest.hexdigest(),
        }


def _normalise_column(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def _find_column(headers: list[str], candidates: tuple[str, ...]) -> str | None:
    normalised = {_normalise_column(name): name for name in headers}
    for candidate in candidates:
        found = normalised.get(_normalise_column(candidate))
        if found is not None:
            return found
    return None


def summarise_leaves_csv(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        headers = reader.fieldnames or []
        if not headers:
            raise ValueError("LEAVES CSV has no header")
        id_column = _find_column(
            headers,
            ("ASASSN-V_ID", "ASASSN-V", "source_id", "sourceid", "object_id", "oid", "id", "name", "designation"),
        )
        class_column = _find_column(
            headers,
            ("class", "class_name", "type", "label", "variability_type"),
        )
        band_column = _find_column(headers, ("band", "filter", "fid"))
        if id_column is None or class_column is None:
            raise ValueError(
                f"Unrecognised LEAVES label schema: headers={headers!r}; "
                f"id_column={id_column!r}; class_column={class_column!r}"
            )

        row_count = 0
        null_id_rows = 0
        null_class_rows = 0
        exact_rows: set[tuple[str, ...]] = set()
        duplicate_rows = 0
        ids: set[str] = set()
        id_bands: set[tuple[str, str]] = set()
        classes: Counter[str] = Counter()
        bands: Counter[str] = Counter()
        id_classes: dict[str, set[str]] = defaultdict(set)

        for row in reader:
            row_count += 1
            source_id = (row.get(id_column) or "").strip()
            class_name = (row.get(class_column) or "").strip()
            band = (row.get(band_column) or "").strip() if band_column else ""
            if not source_id:
                null_id_rows += 1
            else:
                ids.add(source_id)
                if band_column:
                    id_bands.add((source_id, band))
                if class_name:
                    id_classes[source_id].add(class_name)
            if not class_name:
                null_class_rows += 1
            else:
                classes[class_name] += 1
            if band_column and band:
                bands[band] += 1
            signature = tuple((row.get(header) or "") for header in headers)
            if signature in exact_rows:
                duplicate_rows += 1
            else:
                exact_rows.add(signature)

    conflicts = {
        source_id: sorted(labels)
        for source_id, labels in id_classes.items()
        if len(labels) > 1
    }
    return {
        "status": "PARSED",
        "row_count": row_count,
        "headers": headers,
        "id_column": id_column,
        "class_column": class_column,
        "band_column": band_column,
        "unique_source_ids": len(ids),
        "unique_source_id_band_pairs": len(id_bands) if band_column else None,
        "class_counts": dict(sorted(classes.items())),
        "band_counts": dict(sorted(bands.items())),
        "null_id_rows": null_id_rows,
        "null_class_rows": null_class_rows,
        "exact_duplicate_rows_after_first": duplicate_rows,
        "conflicting_source_ids": len(conflicts),
        "conflict_examples": dict(list(sorted(conflicts.items()))[:25]),
    }


def acquire(output: Path, code_version: str = "unknown") -> dict[str, Any]:
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    session = _session()
    manifest: dict[str, Any] = {
        "schema_version": "phase-alpha-source-snapshot-evidence-v1",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "code_version": code_version,
        "purpose": config["purpose"],
        "source_terms_scope": "non-commercial research prototype",
        "sources": [],
        "errors": [],
    }

    with tempfile.TemporaryDirectory(prefix="ztf-phase-alpha-source-") as tmp:
        temp_root = Path(tmp)
        for source in config["sources"]:
            terms = get_source(source["source_id"])
            source_result: dict[str, Any] = {
                "source_id": source["source_id"],
                "name": source["name"],
                "license": source["license"],
                "terms_url": terms.terms_url,
                "allowed_use": terms.allowed_use,
                "attribution": terms.attribution,
                "rights_notes": terms.rights_notes,
                "status": "IN_PROGRESS",
            }
            try:
                if source["source_id"] == "star_embed_ztf_40k":
                    source_result.update(
                        {
                            "publisher_url": source["publisher_url"],
                            "revision": source["revision"],
                            "files": [],
                        }
                    )
                    for file_info in source["files"]:
                        name = file_info["name"]
                        file_path = file_info.get("path", f"data/{name}")
                        url = (
                            f"https://huggingface.co/datasets/StarEmbed/ZTF_40k/"
                            f"resolve/{source['revision']}/{quote(file_path, safe='/')}?download=true"
                        )
                        local = temp_root / name
                        metadata = _download(session, url, local)
                        parquet = pq.ParquetFile(local)
                        metadata.update(
                            {
                                "name": name,
                                "url": url,
                                "expected_sha256": file_info["sha256"],
                                "hash_matches_pinned_revision": (
                                    metadata["sha256"] == file_info["sha256"]
                                ),
                                "row_count": parquet.metadata.num_rows,
                                "schema": str(parquet.schema_arrow),
                            }
                        )
                        source_result["files"].append(metadata)
                    all_match = all(
                        item["hash_matches_pinned_revision"]
                        for item in source_result["files"]
                    )
                    source_result["status"] = (
                        "PINNED_FILES_VERIFIED" if all_match else "HASH_MISMATCH"
                    )
                    if not all_match:
                        manifest["errors"].append(
                            "One or more StarEmbed files do not match the pinned SHA-256."
                        )

                elif source["source_id"] == "leaves_dr1":
                    source_result.update(
                        {
                            "record_url": source["record_url"],
                            "doi": source["doi"],
                            "file_name": source["file_name"],
                            "download_url": source["download_url"],
                            "previous_audit_sha256": source["previous_audit_sha256"],
                        }
                    )
                    local = temp_root / source["file_name"]
                    metadata = _download(session, source["download_url"], local)
                    summary = summarise_leaves_csv(local)
                    source_result.update(metadata)
                    source_result["previous_audit_hash_comparison"] = (
                        "MATCHES_PREVIOUS_AUDIT"
                        if metadata["sha256"] == source["previous_audit_sha256"]
                        else "DIFFERS_FROM_PREVIOUS_AUDIT"
                    )
                    source_result["csv_summary"] = summary
                    source_result["status"] = "SOURCE_FILE_SNAPSHOTTED"
                else:
                    source_result["status"] = "UNSUPPORTED_SOURCE_TYPE"
                    manifest["errors"].append(
                        f"Unsupported source in snapshot config: {source['source_id']}"
                    )
            except Exception as exc:  # evidence must retain a failed acquisition
                source_result["status"] = "ACQUISITION_ERROR"
                source_result["error"] = f"{type(exc).__name__}: {exc}"
                manifest["errors"].append(
                    f"{source['source_id']}: {type(exc).__name__}: {exc}"
                )
            manifest["sources"].append(source_result)

    star = next((x for x in manifest["sources"] if x["source_id"] == "star_embed_ztf_40k"), {})
    leaves = next((x for x in manifest["sources"] if x["source_id"] == "leaves_dr1"), {})
    manifest["status"] = (
        "PASS"
        if star.get("status") == "PINNED_FILES_VERIFIED"
        and leaves.get("status") == "SOURCE_FILE_SNAPSHOTTED"
        and not manifest["errors"]
        else "BLOCKED"
    )
    manifest["scientific_approval"] = "NOT_GRANTED"
    manifest["limitations"] = [
        "Source-file hashes and schemas do not establish physical identity.",
        "Catalogue-derived labels are not independent spectroscopic truth.",
        "The StarEmbed publisher split overlap remains disqualifying; use only the separately audited group-safe derivative after revalidation.",
        "The LEAVES label conflicts, malformed designations and source-component identity require separate scientific disposition.",
        "This acquisition does not approve training, calibration or independent test splits.",
        "Raw source files are temporary and are not included in the output artifact.",
    ]
    output.mkdir(parents=True, exist_ok=True)
    target = output / "source_snapshot_manifest.json"
    target.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    manifest["manifest_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"source_snapshot_manifest={target}")
    print(f"status={manifest['status']}")
    for source in manifest["sources"]:
        print(f"{source['source_id']}={source['status']}")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="reports/scientific_validation/source_snapshot")
    parser.add_argument("--code-version", default="unknown")
    args = parser.parse_args()
    result = acquire(Path(args.output), args.code_version)
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
