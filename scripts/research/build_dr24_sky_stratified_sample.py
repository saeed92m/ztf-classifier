"""Create a deterministic spatially balanced sample from the public ZTF DR24 Objects Table.

The output is an OID-level diagnostic sample. It is not a probability-weighted
population sample and it does not identify unique astrophysical sources. The v4
sampler canonicalizes HATS partition order, ranks exact integer OIDs by a stable
SHA-256 key, and records selected-partition content fingerprints.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import numbers
import operator
import os
import random
import sys
import time
from collections.abc import Iterable
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from importlib.metadata import PackageNotFoundError, version
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ztf_classifier.reproducibility.checksums import sha256_json_payload

OBJECTS_HATS = "s3://ipac-irsa-ztf/ztf/enhanced/dr24/objects/hats"
OBJECT_COLUMNS = ("oid", "ra", "dec", "filtercode", "ngoodobsrel")
SAMPLE_SCHEMA = "dr24-sky-stratified-200-lightcurve-sample-v6"
# Independent version namespaces: manifest structure, sample recipe, and OID hash domain.
SAMPLE_ID_RECIPE = "canonical-arrow-ipc-hash-rank-v5"
OID_RANKING_KEY_PREFIX = "ztf-dr24-sample-v4"
TARGET_ORDER = 3
DEFAULT_SEED = 20261205


def _version(name: str) -> str:
    try:
        return version(name)
    except PackageNotFoundError:
        return "not-installed"


def parent_cells(
    order: int,
    pixel: int,
    target_order: int = TARGET_ORDER,
) -> set[int]:
    """Return all fixed-order NESTED HEALPix cells overlapped by a HATS pixel."""
    order, pixel = int(order), int(pixel)
    if order < target_order:
        shift = 2 * (target_order - order)
        start = pixel << shift
        return set(range(start, start + (1 << shift)))
    return {pixel >> (2 * (order - target_order))}


def available_strata(pixels: Iterable[Any]) -> list[int]:
    cells: set[int] = set()
    for pixel in pixels:
        cells.update(parent_cells(pixel.order, pixel.pixel))
    return sorted(cells)


def exact_positive_integer(value: Any, field: str) -> int:
    """Parse an identifier/count without routing integer values through float."""
    if isinstance(value, bool):
        raise TypeError(f"Invalid {field}: boolean values are not integers.")

    try:
        integer = operator.index(value)
    except TypeError:
        if isinstance(value, numbers.Real):
            numeric_value = float(value)
            if not math.isfinite(numeric_value):
                raise ValueError(f"Invalid {field}: value is not finite.")
            if abs(numeric_value) > 2**53:
                raise ValueError(
                    f"Invalid {field}: floating-point value exceeds exact integer range."
                )
        try:
            decimal_value = Decimal(str(value).strip())
        except (InvalidOperation, ValueError):
            raise ValueError(f"Invalid {field}: {value!r} is not an integer.") from None
        if (
            not decimal_value.is_finite()
            or decimal_value != decimal_value.to_integral_value()
        ):
            raise ValueError(f"Invalid {field}: {value!r} is not an integer.")
        integer = int(decimal_value)

    integer = int(integer)
    if integer <= 0:
        raise ValueError(f"Invalid {field}: value must be positive.")
    return integer


def sample_frame(value: Any) -> pd.DataFrame:
    frame = value.copy() if isinstance(value, pd.DataFrame) else pd.DataFrame(value)
    if "_healpix_29" not in frame.columns and frame.index.name == "_healpix_29":
        frame = frame.reset_index()
    return frame


def _validate_positive_integer_column(series: pd.Series, field: str) -> list[int]:
    """Validate an integer column without a float round trip."""
    if pd.api.types.is_integer_dtype(series.dtype):
        if series.isna().any() or (series <= 0).any():
            raise ValueError(f"Invalid {field}: values must be positive integers.")
        return [int(value) for value in series.to_numpy(copy=False)]
    return [exact_positive_integer(value, field) for value in series.array]


def _assert_positive_integer_column(series: pd.Series, field: str) -> None:
    """Validate a positive integer column without allocating Python integers."""
    if pd.api.types.is_integer_dtype(series.dtype):
        if series.isna().any() or (series <= 0).any():
            raise ValueError(f"Invalid {field}: values must be positive integers.")
        return
    for value in series.array:
        exact_positive_integer(value, field)


def deterministic_partition_sample(
    value: Any,
    seed: int,
) -> tuple[pd.DataFrame, int, str]:
    """Select one row by stable OID hash and fingerprint partition content.

    OID validation and ranking operate on the identifier column only. The
    partition fingerprint uses a stable, OID-sorted Arrow IPC representation.
    This avoids pandas row-Series construction and per-row JSON serialization
    for every record in a remote HATS partition.
    """
    frame = sample_frame(value)
    if frame.empty:
        return frame, 0, hashlib.sha256(b"").hexdigest()

    required = {"oid", "ra", "dec", "filtercode", "ngoodobsrel", "_healpix_29"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(
            "DR24 partition missing required columns: " + ", ".join(missing)
        )

    oids = _validate_positive_integer_column(frame["oid"], "OID")
    if len(set(oids)) != len(oids):
        raise ValueError("Duplicate OID in one HATS partition.")

    _assert_positive_integer_column(frame["ngoodobsrel"], "ngoodobsrel")
    _assert_positive_integer_column(frame["_healpix_29"], "_healpix_29")

    import pyarrow as pa
    import pyarrow.compute as pc

    canonical_columns = (
        "oid",
        "ra",
        "dec",
        "filtercode",
        "ngoodobsrel",
        "_healpix_29",
    )
    canonical = frame.loc[:, list(canonical_columns)].copy()
    canonical["ra"] = pd.to_numeric(canonical["ra"], errors="raise").astype("float64")
    canonical["dec"] = pd.to_numeric(canonical["dec"], errors="raise").astype("float64")
    canonical["filtercode"] = canonical["filtercode"].astype("string").str.strip()
    table = pa.Table.from_pandas(canonical, preserve_index=False)
    sort_indices = pc.sort_indices(table, sort_keys=[("oid", "ascending")])
    sorted_table = pc.take(table, sort_indices)
    sink = pa.BufferOutputStream()
    with pa.ipc.new_stream(sink, sorted_table.schema) as writer:
        writer.write_table(sorted_table)
    content_sha256 = hashlib.sha256(sink.getvalue().to_pybytes()).hexdigest()

    prefix = f"{OID_RANKING_KEY_PREFIX}|{seed}|".encode("ascii")
    selected_position = min(
        range(len(oids)),
        key=lambda position: (
            hashlib.sha256(prefix + str(oids[position]).encode("ascii")).digest(),
            oids[position],
        ),
    )
    return frame.iloc[[selected_position]].copy(), len(oids), content_sha256


def partition_frames_by_pixel(
    value: Any,
    partitions: Iterable[tuple[int, int]],
) -> dict[tuple[int, int], pd.DataFrame]:
    """Split one batched pixel_search result back into its exact HATS partitions.

    HATS stores the NESTED HEALPix order-29 index. Each requested partition maps
    to a half-open interval in that index. Intervals must not overlap. Rows that
    do not map to one requested partition cause a fail-closed error.
    """
    frame = sample_frame(value)
    if frame.empty:
        return {}
    if "_healpix_29" not in frame.columns:
        raise ValueError("Batched DR24 result has no _healpix_29 index.")

    keys = sorted({(int(order), int(pixel)) for order, pixel in partitions})
    intervals = []
    for order, pixel in keys:
        if not TARGET_ORDER <= order <= 29 or pixel < 0:
            raise ValueError(f"Invalid HATS partition ({order}, {pixel}).")
        shift = 2 * (29 - order)
        start = pixel << shift
        end = (pixel + 1) << shift
        intervals.append((start, end, (order, pixel)))
    intervals.sort(key=lambda item: item[0])
    for previous, current in pairwise(intervals):
        if current[0] < previous[1]:
            raise ValueError("Requested HATS partition intervals overlap.")

    if not intervals:
        raise ValueError("At least one HATS partition is required.")
    starts = np.asarray([item[0] for item in intervals], dtype=np.int64)
    ends = np.asarray([item[1] for item in intervals], dtype=np.int64)
    interval_keys = [item[2] for item in intervals]

    raw_indices = frame["_healpix_29"]
    if pd.api.types.is_integer_dtype(raw_indices.dtype):
        if raw_indices.isna().any() or (raw_indices <= 0).any():
            raise ValueError("Invalid _healpix_29: values must be positive integers.")
        healpix_values = raw_indices.to_numpy(dtype=np.int64, copy=False)
    else:
        healpix_values = np.asarray(
            [
                exact_positive_integer(value, "_healpix_29")
                for value in raw_indices.array
            ],
            dtype=np.int64,
        )

    interval_indices = np.searchsorted(starts, healpix_values, side="right") - 1
    valid = (interval_indices >= 0) & (interval_indices < len(ends))
    safe_indices = np.clip(interval_indices, 0, len(ends) - 1)
    valid &= healpix_values < ends[safe_indices]
    if not bool(np.all(valid)):
        bad_value = int(healpix_values[np.flatnonzero(~valid)[0]])
        raise ValueError(
            f"Returned HATS row index {bad_value} is outside requested partitions."
        )

    return {
        key: frame.iloc[np.flatnonzero(interval_indices == index)].copy()
        for index, key in enumerate(interval_keys)
        if bool(np.any(interval_indices == index))
    }


def build_sample(sample_size: int, seed: int) -> dict[str, Any]:
    import lsdb

    catalog = lsdb.open_catalog(
        OBJECTS_HATS,
        columns=list(OBJECT_COLUMNS),
        filters=[("ngoodobsrel", ">", 0)],
    )
    missing = sorted(set(OBJECT_COLUMNS) - set(catalog.all_columns))
    if missing:
        raise ValueError(
            "DR24 Objects Table schema missing columns: " + ", ".join(missing)
        )

    catalog_pixels = catalog.get_healpix_pixels()
    partition_pixels = sorted(
        [
            {"order": int(pixel.order), "pixel": int(pixel.pixel)}
            for pixel in catalog_pixels
        ],
        key=lambda item: (item["order"], item["pixel"]),
    )
    strata_partitions: dict[int, list[tuple[int, int]]] = {}
    for pixel in catalog_pixels:
        order, pixel_index = int(pixel.order), int(pixel.pixel)
        if order < TARGET_ORDER:
            raise ValueError(
                f"HATS partition order {order} is below fixed stratum order {TARGET_ORDER}."
            )
        cell = pixel_index >> (2 * (order - TARGET_ORDER))
        strata_partitions.setdefault(cell, []).append((order, pixel_index))
    for partitions in strata_partitions.values():
        partitions.sort()
    cells = sorted(strata_partitions)
    schema_columns = sorted(str(column) for column in catalog.all_columns)
    schema_sha256 = hashlib.sha256(
        json.dumps(schema_columns, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    partition_pixels_sha256 = hashlib.sha256(
        json.dumps(partition_pixels, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
    ).hexdigest()
    strata_sha256 = hashlib.sha256(
        json.dumps(cells, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if len(cells) < sample_size:
        raise RuntimeError(
            f"Only {len(cells)} populated order-{TARGET_ORDER} cells; "
            f"{sample_size} required."
        )

    rng = random.Random(seed)
    rng.shuffle(cells)
    attempt_limit = min(
        len(cells),
        sample_size + max(20, sample_size // 4),
    )
    selected: list[dict[str, Any]] = []
    selected_oids: set[int] = set()
    attempted: list[int] = []
    empty: list[int] = []
    failed: list[dict[str, str | int]] = []

    # Build the exact seeded candidate order first. Read these partitions in
    # bounded batches so S3/HATS setup latency is paid once per batch, not once
    # per partition. The first non-empty partition in each cell still wins.
    candidate_partitions: list[tuple[int, int, int]] = []
    for cell in cells[:attempt_limit]:
        attempted.append(cell)
        partitions = strata_partitions[cell].copy()
        partitions.sort()
        rng.shuffle(partitions)
        candidate_partitions.extend(
            (cell, order, pixel_index) for order, pixel_index in partitions
        )

    partition_batch_size = 16
    partition_read_batches = 0
    selected_cells: set[int] = set()
    started_at = time.monotonic()
    for batch_start in range(0, len(candidate_partitions), partition_batch_size):
        batch = candidate_partitions[batch_start : batch_start + partition_batch_size]
        batch_started_at = time.monotonic()
        batch_keys = [(order, pixel_index) for _, order, pixel_index in batch]
        batch_catalog = catalog.pixel_search(batch_keys, fine=False)

        compute_started_at = time.monotonic()
        batch_frame = batch_catalog.compute()
        compute_seconds = time.monotonic() - compute_started_at
        print(
            f"batch_compute_complete batch={partition_read_batches + 1} "
            f"rows={len(batch_frame)} seconds={compute_seconds:.1f}",
            flush=True,
        )

        mapping_started_at = time.monotonic()
        grouped_frames = partition_frames_by_pixel(batch_frame, batch_keys)
        mapping_seconds = time.monotonic() - mapping_started_at
        partition_read_batches += 1
        print(
            f"batch_partition_mapping_complete batch={partition_read_batches} "
            f"nonempty_partitions={len(grouped_frames)} seconds={mapping_seconds:.1f}",
            flush=True,
        )

        selection_started_at = time.monotonic()
        for cell, order, pixel_index in batch:
            if cell in selected_cells:
                continue
            frame = grouped_frames.get((order, pixel_index), pd.DataFrame())
            if frame.empty:
                continue

            partition_seed = int(
                hashlib.sha256(
                    f"ztf-dr24-sample-v4|{seed}|{order}|{pixel_index}".encode("ascii")
                ).hexdigest()[:8],
                16,
            )
            candidate_frame, partition_row_count, partition_content_sha256 = (
                deterministic_partition_sample(frame, partition_seed)
            )
            if candidate_frame.empty:
                continue
            if len(candidate_frame) != 1:
                raise RuntimeError(
                    f"Expected one selected row in partition ({order}, {pixel_index})."
                )

            raw = candidate_frame.iloc[0].to_dict()
            oid = exact_positive_integer(raw["oid"], "OID")
            ra, dec = float(raw["ra"]), float(raw["dec"])
            ngood = exact_positive_integer(raw["ngoodobsrel"], "ngoodobsrel")
            filtercode = str(raw["filtercode"]).strip()
            if not (0 <= ra < 360 and -90 <= dec <= 90):
                raise ValueError(f"Invalid coordinates for OID {oid}.")
            if not filtercode:
                raise ValueError(f"OID {oid} has no filtercode.")
            if oid in selected_oids:
                raise RuntimeError(
                    f"Duplicate OID {oid} selected in more than one stratum."
                )
            selected_oids.add(oid)
            healpix29_index = exact_positive_integer(
                raw.get("_healpix_29"), "_healpix_29"
            )
            if (healpix29_index >> (2 * (29 - TARGET_ORDER))) != cell:
                raise ValueError(
                    f"OID {oid} does not belong to its declared HEALPix stratum {cell}."
                )
            expected_partition_pixel = healpix29_index >> (2 * (29 - order))
            if expected_partition_pixel != pixel_index:
                raise ValueError(
                    f"OID {oid} does not belong to its selected HATS partition."
                )
            selected.append(
                {
                    "oid": oid,
                    "ra_deg": ra,
                    "dec_deg": dec,
                    "filtercode": filtercode,
                    "ngoodobsrel": int(ngood),
                    "stratum_order": TARGET_ORDER,
                    "stratum_pixel": cell,
                    "selected_partition_order": order,
                    "selected_partition_pixel": pixel_index,
                    "selected_partition_row_count": partition_row_count,
                    "selected_partition_content_sha256": partition_content_sha256,
                    "healpix29_index": healpix29_index,
                }
            )
            selected_cells.add(cell)
            if len(selected) == sample_size:
                break

        selection_seconds = time.monotonic() - selection_started_at
        print(
            f"partition_batch={partition_read_batches}/"
            f"{(len(candidate_partitions) + partition_batch_size - 1) // partition_batch_size} "
            f"partitions_read={min(batch_start + len(batch), len(candidate_partitions))}/"
            f"{len(candidate_partitions)} selected={len(selected)}/{sample_size} "
            f"selection_seconds={selection_seconds:.1f} "
            f"batch_seconds={time.monotonic() - batch_started_at:.1f} "
            f"elapsed_seconds={time.monotonic() - started_at:.1f}",
            flush=True,
        )
        if len(selected) == sample_size:
            break

    empty = [cell for cell in attempted if cell not in selected_cells]
    if len(selected) != sample_size:
        raise RuntimeError(
            f"Selected {len(selected)}/{sample_size} OIDs after "
            f"{len(attempted)} cell attempts; "
            f"empty={len(empty)} failed={len(failed)}."
        )

    selected.sort(key=lambda item: item["oid"])
    oids = [item["oid"] for item in selected]
    if len(set(oids)) != sample_size:
        raise RuntimeError("The generated sample contains duplicate OIDs.")
    selected_cells = [item["stratum_pixel"] for item in selected]
    if len(set(selected_cells)) != sample_size:
        raise RuntimeError(
            "The generated sample does not contain one OID per unique stratum."
        )

    manifest = {
        "schema_version": SAMPLE_SCHEMA,
        "sample_id": (
            f"ztf-dr24-equal-area-order{TARGET_ORDER}-{sample_size}-seed{seed}-{SAMPLE_ID_RECIPE}"
        ),
        "created_at_utc": datetime.now(UTC).isoformat(),
        "source": {
            "release": "ZTF DR24",
            "catalog": "IRSA ZTF DR24 Objects Table HATS",
            "catalog_uri": OBJECTS_HATS,
            "lightcurve_catalog_uri": ("s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats"),
            "source_url": "https://irsa.ipac.caltech.edu/cloud_access/index.html",
            "terms_url": "https://irsa.ipac.caltech.edu/data_use_terms.html",
            "object_id_column": "oid",
            "lightcurve_object_id_column": "objectid",
            "oid_semantics": (
                "ZTF OIDs are defined per filter, field and quadrant. "
                "Multiple OIDs can represent one astrophysical source. "
                "This sample is OID-level, not a unique-physical-source sample."
            ),
        },
        "sampling_frame": {
            "columns": list(OBJECT_COLUMNS),
            "row_filter": "ngoodobsrel > 0",
            "eligibility_note": (
                "Positive ngoodobsrel is the sampling-frame filter. Compare it "
                "with each Lightcurves payload nepochs; this filter alone does "
                "not certify every returned epoch."
            ),
        },
        "sampling_design": {
            "type": "spatially_balanced_equal_area_diagnostic_sample",
            "seed": seed,
            "sample_size": sample_size,
            "healpix_order": TARGET_ORDER,
            "stratum_area_deg2_approx": (41252.96124941927 / (12 * (4**TARGET_ORDER))),
            "one_oid_per_stratum": True,
            "selection_rule": (
                "Sort the HATS leaf-partition tuples within each populated "
                "order-3 HEALPix cell before the seeded shuffle. Shuffle the "
                "cells and each cell's sorted partition list with the fixed "
                "seed. For the first partition that returns rows, select the "
                "OID with the minimum SHA-256 rank of "
                f"{OID_RANKING_KEY_PREFIX}|seed|OID. This selection is independent "
                "of partition row order. Record a SHA-256 fingerprint of the "
                "OID-sorted Arrow IPC stream for all selected-partition rows."
            ),
            "available_strata_count": len(cells),
            "catalog_partition_count": len(partition_pixels),
            "partition_batch_size": partition_batch_size,
            "partition_read_batches": partition_read_batches,
            "candidate_partition_count": len(candidate_partitions),
            "catalog_schema_columns": schema_columns,
            "catalog_schema_sha256": schema_sha256,
            "partition_pixels_sha256": partition_pixels_sha256,
            "available_strata_sha256": strata_sha256,
            "attempted_strata": attempted,
            "empty_strata": empty,
            "failed_strata": failed,
            "selected_strata": sorted(selected_cells),
            "sampling_weights": None,
            "population_prevalence_estimation": False,
        },
        "code_revision": os.environ.get("GITHUB_SHA", "unknown"),
        "runtime": {
            "python": sys.version.split()[0],
            "lsdb": _version("lsdb"),
            "pandas": pd.__version__,
            "pyarrow": _version("pyarrow"),
        },
        "oid_count": len(oids),
        "oids": oids,
        "objects": selected,
        "classification_status": "NOT_EVALUATED",
        "model_inference_performed": False,
        "physical_identity_confirmed": False,
        "scientific_status": ("BOUNDED_SKY_STRATIFIED_DIAGNOSTIC_NOT_COHORT_APPROVAL"),
    }
    manifest["sample_content_sha256"] = sha256_json_payload(
        manifest,
        exclude_top_level_keys=("created_at_utc", "sample_content_sha256"),
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-size", type=int, default=200)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.sample_size <= 200:
        parser.error("--sample-size must be between 1 and 200.")

    manifest = build_sample(args.sample_size, args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"sample={manifest['sample_id']} oids={manifest['oid_count']} "
        f"strata={len(manifest['sampling_design']['selected_strata'])} "
        f"empty={len(manifest['sampling_design']['empty_strata'])} "
        f"failed={len(manifest['sampling_design']['failed_strata'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
