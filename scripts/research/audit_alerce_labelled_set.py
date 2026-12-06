#!/usr/bin/env python3
"""Audit the frozen ALeRCE labelled-set CSV without modifying source data.

This is an acquisition/schema/provenance audit. It does not approve a training
cohort and it does not treat catalogue labels as independent ground truth.
Only summary and discrepancy files are written to the requested output folder.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ID_ALIASES = {
    "oid",
    "object_id",
    "objectid",
    "ztf_oid",
    "ztf_object_id",
    "source_id",
    "sourceid",
}
LABEL_ALIASES = {
    "class",
    "class_name",
    "class_label",
    "label",
    "label_class",
    "lc_class",
    "lc_classification",
    "type",
}
SOURCE_TOKENS = (
    "catalog",
    "catalogue",
    "label_source",
    "class_source",
    "reference_catalog",
    "label_origin",
    "classification_source",
)


def normalise_column(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")


def choose_column(
    columns: list[str], aliases: set[str], explicit: str | None, role: str
) -> str:
    if explicit:
        if explicit not in columns:
            raise ValueError(f"{role} column {explicit!r} is not in the CSV header")
        return explicit
    matches = [column for column in columns if normalise_column(column) in aliases]
    if len(matches) != 1:
        raise ValueError(
            f"Cannot select one {role} column automatically; "
            f"matches={matches!r}; columns={columns!r}. "
            f"Pass --{role}-column explicitly."
        )
    return matches[0]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_csv(path: Path, header: list[str], rows: list[list[Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def audit_csv(
    csv_path: Path,
    output_dir: Path,
    id_column: str | None = None,
    label_column: str | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)

    with csv_path.open("r", encoding="utf-8-sig", newline="") as stream:
        sample = stream.read(8192)
        stream.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(stream, dialect=dialect)
        columns = list(reader.fieldnames or [])
        if not columns:
            raise ValueError("CSV has no header")
        if len(set(columns)) != len(columns):
            raise ValueError(f"CSV has duplicate header names: {columns!r}")

        selected_id = choose_column(columns, ID_ALIASES, id_column, "id")
        selected_label = choose_column(columns, LABEL_ALIASES, label_column, "label")
        source_columns = [
            column
            for column in columns
            if normalise_column(column) in {"source", "source_name"}
            or any(token in normalise_column(column) for token in SOURCE_TOKENS)
        ]

        missing = Counter()
        class_counts = Counter()
        source_counts: dict[str, Counter[str]] = {
            column: Counter() for column in source_columns
        }
        class_source_counts: Counter[tuple[str, str, str]] = Counter()
        id_rows: dict[str, list[tuple[int, str]]] = defaultdict(list)
        row_hash_counts = Counter()
        row_count = 0

        for row_number, row in enumerate(reader, start=2):
            row_count += 1
            values = [row.get(column, "") or "" for column in columns]
            for column, value in zip(columns, values, strict=True):
                if not value.strip() or value.strip().lower() in {
                    "null",
                    "none",
                    "nan",
                    "na",
                    "n/a",
                }:
                    missing[column] += 1

            object_id = (row.get(selected_id) or "").strip()
            label = (row.get(selected_label) or "").strip()
            if object_id:
                id_rows[object_id].append((row_number, label))
            if label:
                class_counts[label] += 1

            for source_column in source_columns:
                source_value = (row.get(source_column) or "").strip()
                if source_value:
                    source_counts[source_column][source_value] += 1
                    if label:
                        class_source_counts[(label, source_column, source_value)] += 1

            canonical_row = json.dumps(
                values, ensure_ascii=False, separators=(",", ":")
            )
            row_hash_counts[
                hashlib.sha256(canonical_row.encode("utf-8")).hexdigest()
            ] += 1

    duplicate_groups = {
        object_id: entries for object_id, entries in id_rows.items() if len(entries) > 1
    }
    conflict_groups = {
        object_id: entries
        for object_id, entries in duplicate_groups.items()
        if len({label for _, label in entries if label}) > 1
    }
    missing_id_rows = missing[selected_id]
    missing_label_rows = missing[selected_label]
    duplicate_rows = sum(len(entries) - 1 for entries in duplicate_groups.values())
    duplicate_exact_rows = sum(
        count - 1 for count in row_hash_counts.values() if count > 1
    )

    write_csv(
        output_dir / "duplicate_ids.csv",
        ["object_id", "occurrences", "row_numbers", "labels"],
        [
            [
                object_id,
                len(entries),
                ";".join(str(row_number) for row_number, _ in entries),
                ";".join(sorted({label for _, label in entries if label})),
            ]
            for object_id, entries in sorted(duplicate_groups.items())
        ],
    )
    write_csv(
        output_dir / "conflicting_labels.csv",
        ["object_id", "labels", "row_numbers"],
        [
            [
                object_id,
                ";".join(sorted({label for _, label in entries if label})),
                ";".join(str(row_number) for row_number, _ in entries),
            ]
            for object_id, entries in sorted(conflict_groups.items())
        ],
    )
    write_csv(
        output_dir / "class_counts.csv",
        ["label", "rows"],
        [[label, count] for label, count in sorted(class_counts.items())],
    )
    write_csv(
        output_dir / "source_catalog_counts.csv",
        ["source_column", "source_value", "rows"],
        [
            [column, value, count]
            for column in source_columns
            for value, count in sorted(source_counts[column].items())
        ],
    )
    write_csv(
        output_dir / "class_source_counts.csv",
        ["label", "source_column", "source_value", "rows"],
        [
            [label, source_column, source_value, count]
            for (label, source_column, source_value), count in sorted(
                class_source_counts.items()
            )
        ],
    )
    write_csv(
        output_dir / "column_missingness.csv",
        ["column", "missing_rows", "missing_fraction"],
        [
            [
                column,
                missing[column],
                (missing[column] / row_count) if row_count else 0.0,
            ]
            for column in columns
        ],
    )

    unique_ids = len(id_rows)
    rows_with_source = 0
    if source_columns:
        # Count a row as provenance-covered when at least one source field is populated.
        # This is not a semantic validation of that field's meaning.
        with csv_path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, dialect=dialect)
            rows_with_source = sum(
                any((row.get(column) or "").strip() for column in source_columns)
                for row in reader
            )

    source_status = (
        "NOT_PRESENT"
        if not source_columns
        else "PRESENT_FOR_ALL_ROWS"
        if rows_with_source == row_count
        else "PARTIAL"
    )
    row_integrity_status = (
        "REVIEW_REQUIRED"
        if duplicate_groups or conflict_groups or missing_id_rows or missing_label_rows
        else "NO_DUPLICATE_OR_MISSING_ID_LABELS_DETECTED"
    )

    summary = {
        "audit_type": "frozen_alerce_labelled_set_csv",
        "audit_scope": "acquisition_schema_row_integrity_and_source_field_presence_only",
        "cohort_approval": "NOT_APPROVED",
        "csv_file": csv_path.name,
        "csv_size_bytes": csv_path.stat().st_size,
        "csv_sha256": sha256_file(csv_path),
        "row_count": row_count,
        "column_count": len(columns),
        "columns": columns,
        "selected_id_column": selected_id,
        "selected_label_column": selected_label,
        "source_provenance_columns": source_columns,
        "rows_with_any_source_field": rows_with_source,
        "source_field_status": source_status,
        "unique_nonempty_ids": unique_ids,
        "missing_id_rows": missing_id_rows,
        "missing_label_rows": missing_label_rows,
        "duplicate_id_groups": len(duplicate_groups),
        "duplicate_id_rows_beyond_first": duplicate_rows,
        "conflicting_label_id_groups": len(conflict_groups),
        "exact_duplicate_rows": duplicate_exact_rows,
        "class_counts": dict(sorted(class_counts.items())),
        "row_integrity_status": row_integrity_status,
        "limitations": [
            "This audit does not verify astronomical source identity or ZTF DR24 association.",
            "This audit does not approve a train/validation/calibration/test split.",
            "Catalogue-derived labels are not independent astrophysical ground truth.",
            "A populated source field is not proof that its catalogue provenance is complete or correct.",
        ],
    }
    (output_dir / "audit.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--id-column")
    parser.add_argument("--label-column")
    args = parser.parse_args()

    try:
        summary = audit_csv(
            args.csv,
            args.out_dir,
            id_column=args.id_column,
            label_column=args.label_column,
        )
    except (OSError, ValueError, csv.Error) as error:
        print(f"ALeRCE source audit blocked: {error}", file=sys.stderr)
        return 2

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
