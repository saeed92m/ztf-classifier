"""Acquire a deterministic, spatially stratified ZTF DR24 Objects sample.

The legacy OID-index probe selects the first lexicographic IDs and can collapse
onto one HEALPix partition. This diagnostic samples distinct HATS sky partitions
instead. It is not a training or benchmark dataset.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
import pyarrow.fs as pafs
import pyarrow.parquet as pq

from ztf_classifier.validation.evidence import EvidenceArtifact, write_evidence_manifest

BUCKET = "ipac-irsa-ztf"
OBJECTS_PREFIX = "ztf/enhanced/dr24/objects/hats/ztf_dr24_objects-hats"
EXPECTED_COLUMNS = ["oid", "ra", "dec", "ngoodobsrel"]


class SpatialSampleError(RuntimeError):
    """Raised when a reproducible spatial DR24 sample cannot be acquired."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _partition_rows(filesystem: pafs.FileSystem, objects_root: str) -> pd.DataFrame:
    info_path = f"{objects_root}/partition_info.csv"
    file_info = filesystem.get_file_info(info_path)
    if file_info.type == pafs.FileType.File:
        with filesystem.open_input_file(info_path) as stream:
            frame = pd.read_csv(stream)
    else:
        selector = pafs.FileSelector(f"{objects_root}/dataset", recursive=True)
        paths = filesystem.get_file_info(selector)
        rows = []
        pattern = re.compile(r"/Norder=(\d+)/Dir=(\d+)/Npix=(\d+)(?:/|$)")
        for item in paths:
            if item.type != pafs.FileType.File or not item.path.endswith(".parquet"):
                continue
            match = pattern.search("/" + item.path.lstrip("/"))
            if match:
                rows.append(
                    {"Norder": int(match.group(1)), "Dir": int(match.group(2)), "Npix": int(match.group(3))}
                )
        frame = pd.DataFrame(rows)
    required = {"Norder", "Npix"}
    if frame.empty or not required.issubset(frame.columns):
        raise SpatialSampleError("DR24 HATS partition metadata is missing or invalid")
    frame = frame[["Norder", "Npix"]].copy()
    frame["Norder"] = pd.to_numeric(frame.Norder, errors="raise").astype(int)
    frame["Npix"] = pd.to_numeric(frame.Npix, errors="raise").astype(int)
    frame = frame.drop_duplicates().sort_values(["Norder", "Npix"], kind="mergesort")
    if len(frame) < 20:
        raise SpatialSampleError(f"DR24 HATS exposes only {len(frame)} spatial partitions")
    return frame.reset_index(drop=True)


def select_spatial_partitions(partitions: pd.DataFrame, limit: int) -> pd.DataFrame:
    """Select evenly spaced entries from the ordered HEALPix partition list."""
    if limit < 20:
        raise SpatialSampleError("Spatial sample limit must be at least 20")
    if partitions.empty or partitions.duplicated(["Norder", "Npix"]).any():
        raise SpatialSampleError("Spatial partition table is empty or contains duplicates")
    count = min(limit, len(partitions))
    positions = np.linspace(0, len(partitions) - 1, num=count, dtype=int)
    selected = partitions.iloc[positions].drop_duplicates(["Norder", "Npix"])
    if len(selected) < 20:
        raise SpatialSampleError("Spatial selection did not cover at least 20 distinct HEALPix partitions")
    return selected.reset_index(drop=True)


def normalize_source_oid(value: object) -> str:
    """Preserve an integer source identifier without silently rounding floats."""
    if pd.isna(value):
        raise SpatialSampleError("DR24 source identifier is null")
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    if isinstance(value, (float, np.floating)):
        numeric = float(value)
        if not np.isfinite(numeric) or not numeric.is_integer() or abs(numeric) > 2**53:
            raise SpatialSampleError(
                "DR24 source identifier cannot be represented as an exact integer"
            )
        return str(int(numeric))
    identifier = str(value).strip()
    if not identifier:
        raise SpatialSampleError("DR24 source identifier is empty")
    return identifier


def _first_valid_object(
    filesystem: pafs.FileSystem,
    partition_path: str,
) -> dict[str, object]:
    info = filesystem.get_file_info(pafs.FileSelector(partition_path, recursive=True))
    files = sorted(
        item.path for item in info
        if item.type == pafs.FileType.File and item.path.endswith(".parquet")
    )
    if not files:
        raise SpatialSampleError(f"No Parquet object file found for partition {partition_path}")
    for file_path in files:
        parquet = pq.ParquetFile(file_path, filesystem=filesystem)
        for batch in parquet.iter_batches(batch_size=1024, columns=EXPECTED_COLUMNS):
            frame = batch.to_pandas()
            frame["ra"] = pd.to_numeric(frame.ra, errors="coerce")
            frame["dec"] = pd.to_numeric(frame.dec, errors="coerce")
            valid = frame[
                frame.oid.notna()
                & frame.ra.between(0.0, 360.0)
                & frame.dec.between(-90.0, 90.0)
            ]
            if not valid.empty:
                row = valid.iloc[0]
                return {
                    "oid": normalize_source_oid(row.oid),
                    "ra": float(row.ra),
                    "dec": float(row.dec),
                    "ngoodobsrel": int(row.ngoodobsrel) if pd.notna(row.ngoodobsrel) else 0,
                    "source_file": file_path,
                }
    raise SpatialSampleError(f"No valid object row found in partition {partition_path}")


def acquire(output_root: Path, limit: int = 150, code_version: str = "working-tree") -> dict:
    filesystem = pafs.S3FileSystem(anonymous=True, region="us-east-1")
    objects_root = f"{BUCKET}/{OBJECTS_PREFIX}"
    partitions = _partition_rows(filesystem, objects_root)
    selected = select_spatial_partitions(partitions, limit)

    records = []
    for row in selected.itertuples(index=False):
        norder, npix = int(row.Norder), int(row.Npix)
        directory = (npix // 10_000) * 10_000
        partition_path = (
            f"{objects_root}/dataset/Norder={norder}/Dir={directory}/Npix={npix}"
        )
        record = _first_valid_object(filesystem, partition_path)
        record.update({"Norder": norder, "Npix": npix, "partition": partition_path})
        records.append(record)

    frame = pd.DataFrame(records)
    frame = frame.drop_duplicates(subset=["oid"], keep="first")
    frame = frame.sort_values(["Norder", "Npix", "oid"], kind="mergesort").reset_index(drop=True)
    if len(frame) < 20 or frame[["Norder", "Npix"]].drop_duplicates().shape[0] != len(frame):
        raise SpatialSampleError("Spatial sample failed unique-object / unique-partition validation")

    root = output_root / "ztf_dr24_spatial_sample"
    root.mkdir(parents=True, exist_ok=True)
    response = root / "response.tsv"
    frame[EXPECTED_COLUMNS].to_csv(response, sep="\t", index=False, lineterminator="\n")

    partition_manifest = root / "spatial_partition_manifest.json"
    manifest_data = {
        "schema_version": "dr24-spatial-sample-v1",
        "source": "IRSA ZTF DR24 Objects Table HATS",
        "bucket": BUCKET,
        "objects_prefix": OBJECTS_PREFIX,
        "selection_method": "systematic sample across ordered HATS HEALPix partitions",
        "selection_limit": limit,
        "available_partition_count": int(len(partitions)),
        "selected_partition_count": int(len(frame)),
        "unique_healpix_partition_count": int(frame[["Norder", "Npix"]].drop_duplicates().shape[0]),
        "coordinate_bounds_deg": {
            "ra_min": float(frame.ra.min()),
            "ra_max": float(frame.ra.max()),
            "dec_min": float(frame.dec.min()),
            "dec_max": float(frame.dec.max()),
        },
        "partitions": [
            {
                "norder": int(row.Norder),
                "npix": int(row.Npix),
                "oid": str(row.oid),
                "source_file": str(row.source_file),
            }
            for row in frame.itertuples(index=False)
        ],
    }
    partition_manifest.write_text(
        json.dumps(manifest_data, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    query_manifest = root / "query.json"
    query_manifest.write_text(
        json.dumps(
            {
                "provider": "IRSA ZTF DR24 HATS Objects Table",
                "release": "DR24",
                "source_id_column": "oid",
                "expected_columns": EXPECTED_COLUMNS,
                "selection_method": manifest_data["selection_method"],
                "selection_limit": limit,
                "row_count": len(frame),
                "response_sha256": sha256_file(response),
                "partition_manifest_sha256": sha256_file(partition_manifest),
                "retrieval_timestamp": datetime.now(UTC).isoformat(),
                "code_version": code_version,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    artifacts = (
        EvidenceArtifact.from_path(response, "normalized_response"),
        EvidenceArtifact.from_path(partition_manifest, "spatial_partition_manifest"),
        EvidenceArtifact.from_path(query_manifest, "query_manifest"),
    )
    write_evidence_manifest(
        root / "response.tsv.evidence.json",
        benchmark_id="ztf_dr24_spatial_sample",
        source_id="ztf_dr24_source_subset",
        acquisition_timestamp=datetime.now(UTC).isoformat(),
        code_version=code_version,
        artifacts=artifacts,
        query_manifest_sha256=sha256_file(query_manifest),
        row_count=len(frame),
    )
    return {
        "sample_rows": len(frame),
        "available_partitions": len(partitions),
        "unique_healpix_partitions": int(frame[["Norder", "Npix"]].drop_duplicates().shape[0]),
        "coordinate_bounds_deg": manifest_data["coordinate_bounds_deg"],
        "response_sha256": sha256_file(response),
        "output": str(response),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-root", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=150)
    parser.add_argument("--code-version", default="working-tree")
    args = parser.parse_args()
    print(json.dumps(acquire(args.output_root, args.limit, args.code_version), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
