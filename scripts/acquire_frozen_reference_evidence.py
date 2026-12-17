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
) -> tuple[dict[str, object], set[str] | None, dict[str, str] | None]:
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
        label_map: dict[str, str] | None = (
            {} if id_column and label_column else None
        )
        label_conflict_count = 0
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
                    if label_map is not None and identifier:
                        previous_label = label_map.get(identifier)
                        if previous_label is not None and previous_label != label:
                            label_conflict_count += 1
                        label_map[identifier] = label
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
        "label_conflict_count": label_conflict_count if label_map is not None else None,
    }
    return summary, identifiers, label_map


def _summarize_required_members(
    archive_path: Path,
    archive_type: str,
    members: list[str],
    required_members: set[str],
) -> tuple[
    dict[str, dict[str, object]],
    dict[str, int],
    dict[str, set[str]],
    dict[str, dict[str, str]],
]:
    """Summarize required CSV members and calculate exact object-ID overlaps."""
    if not required_members:
        return {}, {}, {}, {}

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
    label_maps: dict[str, dict[str, str]] = {}
    for basename in sorted(required_members):
        summary, identifiers, label_map = _summarize_csv_member(
            archive_path,
            archive_type,
            member_paths[basename],
        )
        summaries[basename] = summary
        if identifiers is not None:
            identifier_sets[basename] = identifiers
        if label_map is not None:
            label_maps[basename] = label_map

    overlaps: dict[str, int] = {}
    names = sorted(identifier_sets)
    for index, left in enumerate(names):
        for right in names[index + 1 :]:
            overlaps[f"{left}::{right}"] = len(
                identifier_sets[left] & identifier_sets[right]
            )
    return summaries, overlaps, identifier_sets, label_maps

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



def _audit_v02_baseline(
    repo_root: Path,
    member_identifier_sets: dict[str, set[str]],
    member_label_maps: dict[str, dict[str, str]],
    raw_feature_columns: set[str],
) -> dict[str, object]:
    """Compare the frozen 150-object baseline with its recorded ALeRCE source."""
    manifest_path = repo_root / "data/processed/benchmark_v0.2/reproducibility_manifest.json"
    dataset_path = repo_root / "data/processed/benchmark_v0.2/features.parquet"
    schema_path = repo_root / "reports/tables/final_feature_set_v0.2.parquet"
    if not all(path.is_file() for path in (manifest_path, dataset_path, schema_path)):
        return {
            "status": "NOT_AVAILABLE",
            "reason": "One or more frozen v0.2 dataset/schema files are unavailable.",
        }

    try:
        import pandas as pd

        reproducibility = json.loads(manifest_path.read_text(encoding="utf-8"))
        dataset = pd.read_parquet(dataset_path)
        feature_schema = pd.read_parquet(schema_path)
    except Exception as exc:
        return {
            "status": "ERROR",
            "reason": f"Could not read the frozen v0.2 baseline: {type(exc).__name__}",
        }

    expected_dataset_hash = reproducibility.get("dataset", {}).get("sha256")
    expected_schema_hash = reproducibility.get("feature_schema", {}).get("sha256")
    actual_dataset_hash = _sha256(dataset_path)
    actual_schema_hash = _sha256(schema_path)

    feature_column = next(
        (
            name
            for name in ("feature", "feature_name", "name")
            if name in feature_schema.columns
        ),
        None,
    )
    id_column = next(
        (
            name
            for name in ("oid", "object_id", "objectid", "ztf_id")
            if name in dataset.columns
        ),
        None,
    )
    label_column = next(
        (
            name
            for name in ("classALeRCE", "class_alerce", "class_name", "class", "label")
            if name in dataset.columns
        ),
        None,
    )
    if feature_column is None or id_column is None or label_column is None:
        return {
            "status": "NOT_AVAILABLE",
            "reason": "The baseline Parquet schema lacks a recognized feature, OID or label column.",
            "dataset_columns": list(dataset.columns),
            "feature_schema_columns": list(feature_schema.columns),
        }

    feature_names = [
        str(value) for value in feature_schema[feature_column].dropna().tolist()
    ]
    baseline_ids = set(dataset[id_column].dropna().astype(str).str.strip())
    baseline_labels = {
        str(oid).strip(): str(label).strip()
        for oid, label in zip(dataset[id_column], dataset[label_column], strict=False)
        if pd.notna(oid) and pd.notna(label)
    }
    class_counts = {
        str(key): int(value)
        for key, value in dataset[label_column].value_counts(dropna=False).items()
    }

    labeled_name = "labeled_set_lc_classifier_SanchezSaez_2020.csv"
    feature_name = "features_for_lc_classifier_20200609.csv"
    frozen_label_map = member_label_maps.get(labeled_name, {})
    frozen_labeled_ids = member_identifier_sets.get(labeled_name, set())
    frozen_feature_ids = member_identifier_sets.get(feature_name, set())

    label_mismatches = [
        {
            "oid": oid,
            "baseline_label": baseline_labels[oid],
            "frozen_ALeRCE_label": frozen_label_map[oid],
        }
        for oid in sorted(baseline_ids & frozen_labeled_ids)
        if oid in baseline_labels
        and oid in frozen_label_map
        and baseline_labels[oid] != frozen_label_map[oid]
    ]
    missing_feature_names = sorted(set(feature_names) - set(dataset.columns))
    raw_feature_overlap = sorted(set(feature_names) & raw_feature_columns)
    missing_from_frozen_labels = sorted(baseline_ids - frozen_labeled_ids)
    missing_from_frozen_features = sorted(baseline_ids - frozen_feature_ids)

    expected_objects = reproducibility.get("dataset", {}).get("object_count")
    expected_features = reproducibility.get("dataset", {}).get("feature_count")
    checks = {
        "dataset_hash_matches_manifest": actual_dataset_hash == expected_dataset_hash,
        "feature_schema_hash_matches_manifest": actual_schema_hash == expected_schema_hash,
        "object_count_matches_manifest": len(dataset) == expected_objects,
        "unique_oid_count_matches_rows": len(baseline_ids) == len(dataset),
        "feature_count_matches_manifest": len(feature_names) == expected_features,
        "all_schema_features_present_in_dataset": not missing_feature_names,
        "class_count_is_15": len(class_counts) == 15,
        "class_distribution_is_10_each": bool(class_counts) and set(class_counts.values()) == {10},
        "all_baseline_oids_in_frozen_ALeRCE_labels": not missing_from_frozen_labels,
        "all_baseline_oids_in_frozen_feature_table": not missing_from_frozen_features,
        "baseline_labels_match_frozen_ALeRCE": not label_mismatches,
    }
    status = "PASS" if all(checks.values()) else "BLOCKED"
    return {
        "status": status,
        "source_interpretation": (
            "This audit verifies consistency with frozen ALeRCE reference labels only. "
            "Those labels are not independent astrophysical ground truth."
        ),
        "dataset_path": str(dataset_path.relative_to(repo_root)),
        "dataset_sha256": actual_dataset_hash,
        "expected_dataset_sha256": expected_dataset_hash,
        "feature_schema_path": str(schema_path.relative_to(repo_root)),
        "feature_schema_sha256": actual_schema_hash,
        "expected_feature_schema_sha256": expected_schema_hash,
        "dataset_rows": len(dataset),
        "unique_oid_count": len(baseline_ids),
        "oid_column": id_column,
        "label_column": label_column,
        "class_count": len(class_counts),
        "class_counts": dict(sorted(class_counts.items())),
        "feature_schema_count": len(feature_names),
        "feature_columns_present_in_dataset": len(feature_names) - len(missing_feature_names),
        "missing_feature_names_in_dataset": missing_feature_names,
        "feature_names_also_present_in_frozen_ALeRCE_table": len(raw_feature_overlap),
        "feature_names_missing_from_frozen_ALeRCE_table": sorted(
            set(feature_names) - set(raw_feature_columns)
        ),
        "baseline_oids_missing_from_frozen_ALeRCE_labels": len(missing_from_frozen_labels),
        "baseline_oids_missing_from_frozen_ALeRCE_features": len(missing_from_frozen_features),
        "baseline_label_mismatch_count": len(label_mismatches),
        "baseline_label_mismatch_examples": label_mismatches[:10],
        "checks": checks,
    }

def acquire(
    benchmark_id: str,
    output: Path,
    *,
    repo_root: Path | None = None,
) -> Path:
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

    member_summaries, id_overlaps, member_identifier_sets, member_label_maps = (
        _summarize_required_members(
            archive,
            source["archive_type"],
            members,
            set(source["required_members"]),
        )
    )
    raw_feature_columns = set(
        member_summaries.get("features_for_lc_classifier_20200609.csv", {}).get(
            "columns", []
        )
    )
    baseline_audit = (
        _audit_v02_baseline(
            repo_root or Path.cwd(),
            member_identifier_sets,
            member_label_maps,
            raw_feature_columns,
        )
        if benchmark_id == "alerce_reference_frozen_20200609"
        else {"status": "NOT_APPLICABLE"}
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
        "baseline_v02_audit": baseline_audit,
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
