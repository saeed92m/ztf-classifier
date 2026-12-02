#!/usr/bin/env python3
"""Audit the frozen ALeRCE labelled-set CSV without extracting or retaining raw data.

The report is diagnostic. It does not promote ALeRCE labels to independent
ground truth and does not approve model training by itself.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import tarfile
from collections import Counter
from pathlib import Path
from typing import BinaryIO, Iterable

EXPECTED_MEMBERS = {
    "labeled_set_lc_classifier_SanchezSaez_2020.csv",
    "features_for_lc_classifier_20200609.csv",
    "ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv",
}
ARCHIVE_MD5 = "f0c8c47fb530613718a3cf0c4678a3e4"
OBJECT_ID_COLUMN = "oid"
LABEL_COLUMN_CANDIDATES = ("classALeRCE", "class")


def _digest(path: Path, algorithm: str) -> str:
    digest = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _open_csv_member(archive: tarfile.TarFile, member: tarfile.TarInfo) -> BinaryIO:
    extracted = archive.extractfile(member)
    if extracted is None:
        raise ValueError(f"Cannot read archive member: {member.name}")
    return extracted


def audit_rows(rows: Iterable[dict[str, str]], fieldnames: list[str]) -> dict:
    label_column = next(
        (name for name in LABEL_COLUMN_CANDIDATES if name in fieldnames),
        None,
    )
    if OBJECT_ID_COLUMN not in fieldnames or label_column is None:
        raise ValueError(
            f"Required columns missing: {OBJECT_ID_COLUMN!r} and one of "
            f"{LABEL_COLUMN_CANDIDATES!r}; found {fieldnames}"
        )

    row_count = 0
    null_ids = 0
    null_labels = 0
    ids: set[str] = set()
    duplicate_ids: Counter[str] = Counter()
    labels_by_id: dict[str, set[str]] = {}
    class_counts: Counter[str] = Counter()
    column_nulls: Counter[str] = Counter()
    malformed_ids = 0

    for row in rows:
        row_count += 1
        for name in fieldnames:
            if row.get(name) is None or not str(row.get(name, "")).strip():
                column_nulls[name] += 1

        oid = str(row.get(OBJECT_ID_COLUMN, "") or "").strip()
        label = str(row.get(label_column, "") or "").strip()
        if not oid:
            null_ids += 1
        else:
            if not oid.isdigit():
                malformed_ids += 1
            if oid in ids:
                duplicate_ids[oid] += 1
            else:
                ids.add(oid)
            labels_by_id.setdefault(oid, set()).add(label)

        if not label:
            null_labels += 1
        else:
            class_counts[label] += 1

    observed_classes = set(class_counts)

    conflicting_ids = sorted(
        oid for oid, labels in labels_by_id.items()
        if oid and len({label for label in labels if label}) > 1
    )
    total_labels = sum(class_counts.values())
    if total_labels:
        probabilities = [count / total_labels for count in class_counts.values()]
        entropy = -sum(p * math.log(p) for p in probabilities)
        effective_classes = math.exp(entropy)
    else:
        entropy = 0.0
        effective_classes = 0.0

    return {
        "row_count": row_count,
        "unique_nonempty_object_ids": len(ids),
        "null_object_id_rows": null_ids,
        "non_numeric_object_id_rows": malformed_ids,
        "duplicate_object_id_groups": len(duplicate_ids),
        "duplicate_object_id_excess_rows": sum(duplicate_ids.values()),
        "conflicting_label_object_ids": len(conflicting_ids),
        "conflicting_label_object_id_examples": conflicting_ids[:25],
        "null_label_rows": null_labels,
        "class_counts": dict(sorted(class_counts.items())),
        "observed_class_count": len(observed_classes),
        "class_entropy_nats": round(entropy, 6),
        "effective_number_of_classes": round(effective_classes, 6),
        "column_null_counts": dict(sorted(column_nulls.items())),
        "label_column": label_column,
        "columns": fieldnames,
        "_object_ids": ids,
    }


def _id_set_digest(values: set[str]) -> str:
    payload = "\n".join(sorted(values)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def audit_csv_member(archive: tarfile.TarFile, member: tarfile.TarInfo) -> tuple[dict, set[str]]:
    """Stream-audit a CSV member and retain only its source identifier set."""
    with _open_csv_member(archive, member) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        reader = csv.DictReader(text)
        if reader.fieldnames is None:
            raise ValueError(f"CSV member has no header: {member.name}")
        fieldnames = list(reader.fieldnames)
        id_column = OBJECT_ID_COLUMN if OBJECT_ID_COLUMN in fieldnames else None
        ids: set[str] = set()
        duplicate_ids: Counter[str] = Counter()
        column_nulls: Counter[str] = Counter()
        row_count = 0
        null_id_rows = 0
        for row in reader:
            row_count += 1
            for name in fieldnames:
                if row.get(name) is None or not str(row.get(name, "")).strip():
                    column_nulls[name] += 1
            if id_column is not None:
                value = str(row.get(id_column, "") or "").strip()
                if not value:
                    null_id_rows += 1
                elif value in ids:
                    duplicate_ids[value] += 1
                else:
                    ids.add(value)

    summary = {
        "row_count": row_count,
        "columns": fieldnames,
        "column_count": len(fieldnames),
        "object_id_column": id_column,
        "unique_nonempty_object_ids": len(ids),
        "null_object_id_rows": null_id_rows if id_column else None,
        "duplicate_object_id_groups": len(duplicate_ids) if id_column else None,
        "duplicate_object_id_excess_rows": sum(duplicate_ids.values()) if id_column else None,
        "object_id_set_sha256": _id_set_digest(ids) if id_column else None,
        "column_null_counts": dict(sorted(column_nulls.items())),
    }
    return summary, ids


def _id_crosswalk(left_name: str, right_name: str, left: set[str], right: set[str]) -> dict:
    if not left or not right:
        return {
            "status": "NOT_POSSIBLE",
            "left_member": left_name,
            "right_member": right_name,
            "reason": "A source-native oid column or non-empty identifier set is unavailable.",
        }
    intersection = left & right
    return {
        "status": "MEASURED",
        "left_member": left_name,
        "right_member": right_name,
        "left_unique_ids": len(left),
        "right_unique_ids": len(right),
        "intersection_ids": len(intersection),
        "left_ids_missing_from_right": len(left - right),
        "right_ids_not_in_left": len(right - left),
        "left_coverage_in_right": round(len(intersection) / len(left), 8),
        "intersection_id_set_sha256": _id_set_digest(intersection),
    }


def audit_archive(archive_path: Path) -> dict:
    if not archive_path.is_file():
        raise FileNotFoundError(archive_path)

    actual_md5 = _digest(archive_path, "md5")
    actual_sha256 = _digest(archive_path, "sha256")
    with tarfile.open(archive_path, mode="r:gz") as archive:
        members = [m for m in archive.getmembers() if m.isfile()]
        basenames = [Path(m.name).name for m in members]
        required = [name for name in basenames if name in EXPECTED_MEMBERS]
        if set(required) != EXPECTED_MEMBERS or len(required) != len(EXPECTED_MEMBERS):
            raise ValueError(
                "Archive member contract mismatch: "
                f"expected={sorted(EXPECTED_MEMBERS)}, observed={sorted(basenames)}"
            )
        labelled_members = [
            member for member in members
            if Path(member.name).name == "labeled_set_lc_classifier_SanchezSaez_2020.csv"
        ]
        if len(labelled_members) != 1:
            raise ValueError(f"Expected one labelled-set CSV, found {len(labelled_members)}")

        with _open_csv_member(archive, labelled_members[0]) as raw:
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            reader = csv.DictReader(text)
            if reader.fieldnames is None:
                raise ValueError("Labelled-set CSV has no header")
            row_audit = audit_rows(reader, list(reader.fieldnames))
        labelled_ids = row_audit.pop("_object_ids")

        other_member_audits: dict[str, dict] = {}
        other_member_ids: dict[str, set[str]] = {}
        for member in members:
            basename = Path(member.name).name
            if basename == "labeled_set_lc_classifier_SanchezSaez_2020.csv":
                continue
            if basename in EXPECTED_MEMBERS:
                summary, identifiers = audit_csv_member(archive, member)
                other_member_audits[basename] = summary
                other_member_ids[basename] = identifiers

        features_name = "features_for_lc_classifier_20200609.csv"
        unlabeled_name = "ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv"
        crosswalks = {
            "labelled_to_features": _id_crosswalk(
                "labeled_set_lc_classifier_SanchezSaez_2020.csv",
                features_name,
                labelled_ids,
                other_member_ids.get(features_name, set()),
            ),
            "labelled_to_unlabeled_outputs": _id_crosswalk(
                "labeled_set_lc_classifier_SanchezSaez_2020.csv",
                unlabeled_name,
                labelled_ids,
                other_member_ids.get(unlabeled_name, set()),
            ),
        }

    return {
        "schema_version": "1.0",
        "benchmark_id": "alerce_reference_frozen_20200609",
        "source": "Zenodo 4279623",
        "doi": "10.5281/zenodo.4279623",
        "published_version": "v1",
        "published_at": "2020-11-18",
        "data_cutoff": "2020-06-09",
        "license": "CC BY 4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "license_evidence": {
            "source": "Zenodo record rights metadata",
            "record_url": "https://zenodo.org/records/4279623",
            "record_version": "v1",
            "verified_at": "2026-12-02",
        },
        "object_id_format_note": (
            "Object IDs are source-native strings; non-numeric values are not invalid."
        ),
        "archive": {
            "filename": archive_path.name,
            "size_bytes": archive_path.stat().st_size,
            "expected_md5": ARCHIVE_MD5,
            "actual_md5": actual_md5,
            "md5_match": actual_md5 == ARCHIVE_MD5,
            "sha256": actual_sha256,
        },
        "archive_member_count": len(members),
        "archive_members": sorted(basenames),
        "labelled_set": row_audit,
        "other_archive_csvs": other_member_audits,
        "identifier_crosswalks": crosswalks,
        "scientific_interpretation": {
            "label_status": "weak_reference_labels_not_independent_ground_truth",
            "training_approval": "NOT_GRANTED",
            "notes": [
                "ALeRCE labels are catalogue-derived and inherit source-catalogue limitations.",
                "This audit checks archive-member schemas, row/identifier integrity and labelled-set structure, not astrophysical truth.",
                "Identifier overlap is a data-table crosswalk only; it does not confirm physical-source identity.",
                "Object-ID uniqueness does not establish independence from other benchmark sources.",
                "The frozen 2020-06-09 snapshot is not a live DR24 dataset.",
            ],
        },
        "disposition": (
            "FAIL_ARCHIVE_HASH" if actual_md5 != ARCHIVE_MD5
            else "AUDIT_REVIEW_REQUIRED"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit_archive(args.archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "disposition": report["disposition"],
        "archive_md5_match": report["archive"]["md5_match"],
        "labelled_rows": report["labelled_set"]["row_count"],
        "unique_oids": report["labelled_set"]["unique_nonempty_object_ids"],
        "observed_classes": report["labelled_set"]["observed_class_count"],
        "other_csv_rows": {
            name: audit["row_count"] for name, audit in report["other_archive_csvs"].items()
        },
        "output": str(args.output),
    }, indent=2))
    return 0 if report["archive"]["md5_match"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
