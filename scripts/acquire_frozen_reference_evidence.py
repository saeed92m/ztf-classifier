"""Acquire immutable historical benchmark archives and emit evidence manifests.

This intentionally separates immutable published/reference snapshots from live
ALeRCE/VizieR services. Large archives are never committed to Git.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import tarfile
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen


SOURCES = {
    "alerce_reference_frozen_20200609": {
        "url": "https://zenodo.org/records/4279623/files/files_for_lc_classifier_SanchezSaez2020.tar.gz?download=1",
        "filename": "files_for_lc_classifier_SanchezSaez2020.tar.gz",
        "md5": "f0c8c47fb530613718a3cf0c4678a3e4",
        "expected_size_bytes": 1121636335,
        "archive_type": "tar.gz",
        "required_members": {
            "labeled_set_lc_classifier_SanchezSaez_2020.csv",
            "features_for_lc_classifier_20200609.csv",
            "ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv",
        },
    },
    "ztf_periodic_730k_published": {
        "url": "https://zenodo.org/records/5764899/files/Zenodo.zip?download=1",
        "filename": "Zenodo.zip",
        "md5": "7fc6562d4208cbfa97366351984810e3",
        "expected_size_bytes": 186371469,
        "archive_type": "zip",
        "required_members": set(),
    },
    "ztf_cpvs_parent_table2_20200609": {
        "url": "https://zenodo.org/records/3886372/files/Table2.txt.zip?download=1",
        "filename": "Table2.txt.zip",
        "md5": "24dd4cf138a2687901d64b2d029cc624",
        "expected_size_bytes": 63989551,
        "archive_type": "zip",
        "required_members": {"Table2.txt"},
    },
}


def _md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download(
    url: str,
    target: Path,
    *,
    expected_size_bytes: int | None = None,
) -> None:
    request = Request(url, headers={"User-Agent": "ztf-classifier-scientific-validation/1.0"})
    with urlopen(request, timeout=120) as response:
        content_length = response.headers.get("Content-Length")
        if expected_size_bytes is not None and content_length is not None:
            try:
                declared_size = int(content_length)
            except ValueError as exc:
                raise RuntimeError("archive Content-Length is not an integer") from exc
            if declared_size != expected_size_bytes:
                raise RuntimeError(
                    "archive Content-Length mismatch: "
                    f"expected {expected_size_bytes}, got {declared_size}"
                )

        downloaded = 0
        with target.open("wb") as handle:
            while chunk := response.read(1024 * 1024):
                downloaded += len(chunk)
                if expected_size_bytes is not None and downloaded > expected_size_bytes:
                    raise RuntimeError(
                        f"archive exceeds the {expected_size_bytes}-byte size limit"
                    )
                handle.write(chunk)

        if expected_size_bytes is not None and downloaded != expected_size_bytes:
            raise RuntimeError(
                f"archive size mismatch: expected {expected_size_bytes}, got {downloaded}"
            )


def _members(path: Path, archive_type: str) -> list[str]:
    if archive_type == "zip":
        with zipfile.ZipFile(path) as archive:
            return archive.namelist()
    with tarfile.open(path, "r:gz") as archive:
        return archive.getnames()


def _download_verified(source: dict, archive: Path, benchmark_id: str) -> str:
    """Download to a bounded temporary file and retry once if size or MD5 fails."""
    expected_size = source.get("expected_size_bytes")
    if expected_size is not None and (
        type(expected_size) is not int or expected_size <= 0
    ):
        raise ValueError(f"{benchmark_id}: expected_size_bytes must be a positive integer")

    if archive.exists():
        existing_size = archive.stat().st_size
        existing_md5 = _md5(archive)
        if (
            existing_md5 == source["md5"]
            and (expected_size is None or existing_size == expected_size)
        ):
            return existing_md5
        # A previous interrupted/invalid download must not poison future retries.
        archive.unlink()

    temporary = archive.with_name(f".{archive.name}.part")
    last_error: Exception | None = None
    for attempt in range(1, 3):
        temporary.unlink(missing_ok=True)
        try:
            _download(
                source["url"],
                temporary,
                expected_size_bytes=expected_size,
            )
            actual_size = temporary.stat().st_size
            if expected_size is not None and actual_size != expected_size:
                raise RuntimeError(
                    f"archive size mismatch on attempt {attempt}: "
                    f"expected {expected_size}, got {actual_size}"
                )
            actual_md5 = _md5(temporary)
            if actual_md5 == source["md5"]:
                temporary.replace(archive)
                return actual_md5
            last_error = RuntimeError(
                f"MD5 mismatch on attempt {attempt}: expected {source['md5']}, got {actual_md5}"
            )
        except Exception as exc:
            last_error = exc
        finally:
            temporary.unlink(missing_ok=True)

    raise RuntimeError(
        f"{benchmark_id}: verified download failed after 2 attempts: {last_error}"
    ) from last_error


def acquire(benchmark_id: str, output: Path) -> Path:
    source = SOURCES[benchmark_id]
    output.mkdir(parents=True, exist_ok=True)
    archive = output / source["filename"]
    actual_md5 = _download_verified(source, archive, benchmark_id)

    members = _members(archive, source["archive_type"])
    basenames = {Path(member).name for member in members}
    missing = sorted(set(source["required_members"]) - basenames)
    if missing:
        raise RuntimeError(
            f"{benchmark_id}: required archive members are missing: {missing}"
        )

    manifest = {
        "benchmark_id": benchmark_id,
        "source_url": source["url"].split("?")[0],
        "archive": source["filename"],
        "size_bytes": archive.stat().st_size,
        "expected_size_bytes": source.get("expected_size_bytes"),
        "md5": actual_md5,
        "sha256": _sha256(archive),
        "member_count": len(members),
        "required_members": sorted(source["required_members"]),
        "members": sorted(members),
    }
    manifest_path = output / "evidence_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("benchmark_id", choices=sorted(SOURCES))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(acquire(args.benchmark_id, args.output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
