#!/usr/bin/env python3
"""Audit the frozen ALeRCE labelled-set CSV without extracting or retaining raw data.

The report is diagnostic. It does not promote ALeRCE labels to independent
ground truth and does not approve model training by itself.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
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
            import io
            text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
            reader = csv.DictReader(text)
            if reader.fieldnames is None:
                raise ValueError("Labelled-set CSV has no header")
            row_audit = audit_rows(reader, list(reader.fieldnames))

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
        "scientific_interpretation": {
            "label_status": "weak_reference_labels_not_independent_ground_truth",
            "training_approval": "NOT_GRANTED",
            "notes": [
                "ALeRCE labels are catalogue-derived and inherit source-catalogue limitations.",
                "This audit checks structural integrity and label distribution, not astrophysical truth.",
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
        "output": str(args.output),
    }, indent=2))
    return 0 if report["archive"]["md5_match"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
