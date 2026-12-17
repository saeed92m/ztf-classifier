"""Acquire immutable historical benchmark archives and emit evidence manifests.

This intentionally separates immutable published/reference snapshots from live
ALeRCE/VizieR services. Large archives are never committed to Git.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import tarfile
import zipfile
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from urllib.request import Request, urlopen


SOURCES = {
    "alerce_reference_frozen_20200609": {
        "url": "https://zenodo.org/records/4279623/files/files_for_lc_classifier_SanchezSaez2020.tar.gz?download=1",
        "filename": "files_for_lc_classifier_SanchezSaez2020.tar.gz",
        "md5": "f0c8c47fb530613718a3cf0c4678a3e4",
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
        "archive_type": "zip",
        "required_members": set(),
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


def _download(url: str, target: Path) -> None:
    request = Request(
        url,
        headers={"User-Agent": "ztf-classifier-scientific-validation/1.0"},
    )
    with urlopen(request, timeout=120) as response, target.open("wb") as handle:
        while chunk := response.read(1024 * 1024):
            handle.write(chunk)


def _members(path: Path, archive_type: str) -> list[str]:
    if archive_type == "zip":
        with zipfile.ZipFile(path) as archive:
            return archive.namelist()
    with tarfile.open(path, "r:gz") as archive:
        return archive.getnames()



@contextmanager
def _open_member(path: Path, archive_type: str, member_name: str):
    """Open one archive member as a byte stream without extracting it."""
    if archive_type == "zip":
        with zipfile.ZipFile(path) as archive:
            with archive.open(member_name) as stream:
                yield stream
        return
    if archive_type == "tar.gz":
        with tarfile.open(path, "r:gz") as archive:
            member = archive.getmember(member_name)
            stream = archive.extractfile(member)
            if stream is None:
                raise RuntimeError(
                    f"archive member is not a regular file: {member_name}"
                )
            with stream:
                yield stream
        return
    raise ValueError(f"unsupported archive type: {archive_type}")


def _summarize_csv_member(
    archive_path: Path,
    archive_type: str,
    member_name: str,
) -> tuple[dict[str, object], set[str] | None]:
    """Record member hash, CSV schema, row counts, IDs and label counts."""
    digest = hashlib.sha256()
    member_bytes = 0
    with _open_member(archive_path, archive_type, member_name) as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
            member_bytes += len(chunk)

    with _open_member(archive_path, archive_type, member_name) as stream:
        text_stream = io.TextIOWrapper(stream, encoding="utf-8-sig", newline="")
        reader = csv.DictReader(text_stream)
        columns = list(reader.fieldnames or [])
        normalized_columns = {column.strip().lower(): column for column in columns}
        id_column = next(
            (
                normalized_columns[name]
                for name in (
                    "oid", "object_id", "objectid", "ztf_id",
                    "ztfid", "source_id", "sourceid", "id",
                )
                if name in normalized_columns
            ),
            None,
        )
        label_column = next(
            (
                normalized_columns[name]
                for name in (
                    "classalerce", "class_name", "class", "label",
                    "class_label", "classlabel", "lc_class",
                    "predicted_class", "type", "target",
                )
                if name in normalized_columns
            ),
            None,
        )

        row_count = 0
        missing_id_count = 0
        duplicate_id_count = 0
        missing_label_count = 0
        identifiers: set[str] | None = set() if id_column else None
        labels: Counter[str] = Counter()
        for row in reader:
            row_count += 1
            if id_column and identifiers is not None:
                identifier = (row.get(id_column) or "").strip()
                if not identifier:
                    missing_id_count += 1
                elif identifier in identifiers:
                    duplicate_id_count += 1
                else:
                    identifiers.add(identifier)
            if label_column:
                label = (row.get(label_column) or "").strip()
                if label:
                    labels[label] += 1
                else:
                    missing_label_count += 1

    summary: dict[str, object] = {
        "member_sha256": digest.hexdigest(),
        "member_bytes": member_bytes,
        "row_count": row_count,
        "columns": columns,
        "id_column": id_column,
        "unique_id_count": len(identifiers) if identifiers is not None else None,
        "duplicate_id_count": duplicate_id_count if identifiers is not None else None,
        "missing_id_count": missing_id_count if identifiers is not None else None,
        "label_column": label_column,
        "label_semantics": (
            "ALeRCE_reference_label"
            if label_column and label_column.strip().lower() == "classalerce"
            else "ALeRCE_classifier_prediction"
            if label_column and label_column.strip().lower() == "predicted_class"
            else "unspecified_category"
            if label_column
            else None
        ),
        "label_counts": dict(sorted(labels.items())),
        "missing_label_count": missing_label_count if label_column else None,
    }
    return summary, identifiers


def _summarize_required_members(
    archive_path: Path,
    archive_type: str,
    members: list[str],
    required_members: set[str],
) -> tuple[dict[str, dict[str, object]], dict[str, int]]:
    """Summarize required CSV members and calculate exact object-ID overlaps."""
    if not required_members:
        return {}, {}

    member_paths: dict[str, str] = {}
    for member_path in members:
        basename = Path(member_path).name
        if basename not in required_members:
            continue
        if basename in member_paths:
            raise RuntimeError(f"duplicate archive member basename: {basename}")
        member_paths[basename] = member_path

    summaries: dict[str, dict[str, object]] = {}
    identifier_sets: dict[str, set[str]] = {}
    for basename in sorted(required_members):
        summary, identifiers = _summarize_csv_member(
            archive_path,
            archive_type,
            member_paths[basename],
        )
        summaries[basename] = summary
        if identifiers is not None:
            identifier_sets[basename] = identifiers

    overlaps: dict[str, int] = {}
    names = sorted(identifier_sets)
    for index, left in enumerate(names):
        for right in names[index + 1 :]:
            overlaps[f"{left}::{right}"] = len(
                identifier_sets[left] & identifier_sets[right]
            )
    return summaries, overlaps

def _download_verified(source: dict, archive: Path, benchmark_id: str) -> str:
    """Download to a temporary file and retry once if transport bytes fail MD5."""
    if archive.exists():
        existing_md5 = _md5(archive)
        if existing_md5 == source["md5"]:
            return existing_md5
        # A previous interrupted/invalid download must not poison future retries.
        archive.unlink()

    temporary = archive.with_name(f".{archive.name}.part")
    last_error: Exception | None = None
    for attempt in range(1, 3):
        temporary.unlink(missing_ok=True)
        try:
            _download(source["url"], temporary)
            actual_md5 = _md5(temporary)
            if actual_md5 == source["md5"]:
                temporary.replace(archive)
                return actual_md5
            last_error = RuntimeError(
                f"MD5 mismatch on attempt {attempt}: expected "
                f"{source['md5']}, got {actual_md5}"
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

    member_summaries, id_overlaps = _summarize_required_members(
        archive,
        source["archive_type"],
        members,
        set(source["required_members"]),
    )
    manifest = {
        "benchmark_id": benchmark_id,
        "source_url": source["url"].split("?")[0],
        "archive": source["filename"],
        "md5": actual_md5,
        "sha256": _sha256(archive),
        "member_count": len(members),
        "required_members": sorted(source["required_members"]),
        "members": sorted(members),
        "member_summaries": member_summaries,
        "id_overlaps": id_overlaps,
        "scientific_interpretation": (
            "Archive hashes, schemas, row counts, ID overlaps and label counts are "
            "source-provenance diagnostics. ALeRCE classifier labels are reference "
            "outputs, not independent astrophysical ground truth."
            if benchmark_id == "alerce_reference_frozen_20200609"
            else "Archive metadata and label counts do not establish independent "
            "ground truth or approve a training cohort."
        ),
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
