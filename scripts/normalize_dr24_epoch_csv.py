"""Normalize DR24 epoch CSV columns after checkpoint JSON reloads.

Checkpoint JSON uses sorted keys. A DataFrame built from reloaded dictionaries
can therefore inherit alphabetical columns instead of the declared epoch schema.
This utility reorders CSV fields only. It does not transform row values.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

EPOCH_COLUMNS = (
    "objectid",
    "filterid",
    "fieldid",
    "rcid",
    "hmjd",
    "mag",
    "magerr",
    "clrcoeff",
    "catflags",
)


def sha256_file(path: Path) -> str:
    """Return the SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_epoch_csv(
    csv_path: Path,
    manifest_path: Path,
    *,
    expected_rows: int,
) -> dict[str, Any]:
    """Reorder epoch CSV fields without changing row order or field values."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    epoch_metadata = manifest.get("outputs", {}).get("epochs")
    if not isinstance(epoch_metadata, dict):
        raise ValueError("Retrieval manifest has no epoch output metadata.")
    if epoch_metadata.get("rows") != expected_rows:
        raise ValueError("Epoch row count in manifest does not match the expected count.")

    source_sha256 = sha256_file(csv_path)
    if epoch_metadata.get("sha256") != source_sha256:
        raise ValueError("Epoch CSV hash does not match the pre-normalization manifest.")

    with csv_path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        source_columns = reader.fieldnames
        if (
            source_columns is None
            or len(source_columns) != len(EPOCH_COLUMNS)
            or set(source_columns) != set(EPOCH_COLUMNS)
        ):
            raise ValueError("Epoch CSV columns do not match the declared DR24 schema.")
        rows = list(reader)

    if len(rows) != expected_rows:
        raise ValueError("Epoch CSV row count does not match the expected count.")
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError("Epoch CSV contains rows with missing or extra fields.")

    temporary_path = csv_path.with_suffix(csv_path.suffix + ".tmp")
    with temporary_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=EPOCH_COLUMNS,
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)
    temporary_path.replace(csv_path)

    output_sha256 = sha256_file(csv_path)
    epoch_metadata["sha256"] = output_sha256
    epoch_metadata["columns"] = list(EPOCH_COLUMNS)
    manifest["epoch_output_normalization"] = {
        "method": "csv_field_reordering_without_value_transformation",
        "source_columns": source_columns,
        "canonical_columns": list(EPOCH_COLUMNS),
        "row_count": len(rows),
        "source_sha256": source_sha256,
        "normalized_sha256": output_sha256,
        "values_transformed": False,
        "reason": (
            "Checkpoint JSON sorts object keys. DataFrame construction from "
            "reloaded dictionaries can otherwise inherit alphabetical key order."
        ),
    }
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )

    return {
        "source_columns": source_columns,
        "canonical_columns": list(EPOCH_COLUMNS),
        "row_count": len(rows),
        "sha256": output_sha256,
        "values_transformed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--expected-rows", type=int, required=True)
    args = parser.parse_args()
    result = normalize_epoch_csv(
        args.csv,
        args.manifest,
        expected_rows=args.expected_rows,
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
