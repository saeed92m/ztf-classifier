"""Streaming source audit for the public StarEmbed ZTF_40k benchmark."""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter
from itertools import pairwise
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

EXPECTED_FILES = {
    "train": ("train-00000-of-00002.parquet", "train-00001-of-00002.parquet"),
    "validation": ("validation-00000-of-00001.parquet",),
    "test": ("test-00000-of-00001.parquet",),
    "anom": ("anom-00000-of-00001.parquet",),
}
ID_CLASSES = {"EW", "EA", "RRab", "RRc", "RRd", "RS CVn", "LPV"}
OOD_CLASSES = {
    "Beta_Lyrae", "Blazhko", "ACEP", "Cep-II", "HADS",
    "LADS", "ELL", "Hump", "PCEB", "EA_UP",
}
EXPECTED_TOTAL_ROWS = 42585
DR14_PUBLIC_MAX_MJD = 59830.0
DR23_PUBLIC_MAX_MJD = 60614.0
DELTA_T_MJD_TOLERANCE_DAYS = 1e-6
# Published StarEmbed selection uses at least 32 raw observations across g and r.
MIN_TOTAL_VALID_OBSERVATIONS = 32
PAPER_TABLE_COUNTS = {
    "train": {
        "EW": 18998, "EA": 2889, "RRab": 1386, "RRc": 3233,
        "RRd": 298, "RS CVn": 942, "LPV": 255,
    },
    "validation": {
        "EW": 2690, "EA": 410, "RRab": 194, "RRc": 463,
        "RRd": 42, "RS CVn": 134, "LPV": 35,
    },
    "test": {
        "EW": 5387, "EA": 818, "RRab": 397, "RRc": 926,
        "RRd": 83, "RS CVn": 276, "LPV": 70,
    },
}
REQUIRED_COLUMNS = {"sourceid", "bands_data", "period", "class_str", "ra", "dec"}
BANDS = ("g", "r", "i")
BAND_ARRAYS = ("target", "past_feat_dynamic_real", "feat_dynamic_real", "mjd")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _finite(value: Any) -> bool:
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _record_delta_t_alignment(
    counters: Counter[str],
    band_name: str,
    alignment_name: str,
    delta_values: list[Any],
    expected_values: list[float | None],
) -> None:
    compared = 0
    mismatches = 0
    max_residual = 0.0
    for delta_t, expected in zip(delta_values, expected_values):
        if not _finite(delta_t) or expected is None:
            continue
        residual = abs(float(delta_t) - float(expected))
        compared += 1
        if residual > DELTA_T_MJD_TOLERANCE_DAYS:
            mismatches += 1
        max_residual = max(max_residual, residual)
    counters[f"{band_name}_delta_t_{alignment_name}_compared_pairs"] += compared
    counters[f"{band_name}_delta_t_{alignment_name}_mismatch_pairs"] += mismatches
    max_key = f"{band_name}_delta_t_{alignment_name}_max_abs_residual_days"
    current_max = counters.get(max_key)
    counters[max_key] = (
        max(float(current_max), max_residual)
        if current_max is not None
        else max_residual
    )


def _audit_band(
    band_data: Any,
    *,
    source_id: str,
    band_name: str,
    counters: Counter[str],
    errors: list[str],
) -> None:
    if band_data is None:
        return
    if not isinstance(band_data, dict):
        errors.append(f"{source_id}: {band_name} band is not a struct")
        return

    counters[f"{band_name}_present"] += 1
    length = band_data.get("length")
    if isinstance(length, bool) or not isinstance(length, int) or length < 0:
        errors.append(f"{source_id}: {band_name} has invalid length")
        return

    arrays: dict[str, list[Any]] = {}
    for field in BAND_ARRAYS:
        value = band_data.get(field)
        if not isinstance(value, list):
            errors.append(f"{source_id}: {band_name}.{field} is not a list")
            continue
        arrays[field] = value

    for field in ("target", "past_feat_dynamic_real", "mjd"):
        if field in arrays and len(arrays[field]) != length:
            errors.append(
                f"{source_id}: {band_name}.{field} length "
                f"{len(arrays[field])} != {length}"
            )

    if "feat_dynamic_real" in arrays and len(arrays["feat_dynamic_real"]) not in {
        length,
        max(0, length - 1),
    }:
        errors.append(
            f"{source_id}: {band_name}.feat_dynamic_real length "
            f"{len(arrays['feat_dynamic_real'])} is inconsistent with {length}"
        )

    for field in ("target", "past_feat_dynamic_real", "mjd"):
        values = arrays.get(field, [])
        counters[f"{band_name}_{field}_values"] += len(values)
        counters[f"{band_name}_{field}_nonfinite"] += sum(
            not _finite(value) for value in values
        )

    counters[f"{band_name}_nonpositive_magerr"] += sum(
        _finite(value) and float(value) <= 0
        for value in arrays.get("past_feat_dynamic_real", [])
    )

    mjd_raw = arrays.get("mjd", [])
    times = [float(value) for value in mjd_raw if _finite(value)]
    if any(right < left for left, right in pairwise(times)):
        counters[f"{band_name}_nonmonotonic_mjd_sources"] += 1
    if times:
        mjd_min_key = f"{band_name}_mjd_min"
        mjd_max_key = f"{band_name}_mjd_max"
        current_min = counters.get(mjd_min_key)
        current_max = counters.get(mjd_max_key)
        counters[mjd_min_key] = min(float(current_min), min(times)) if current_min is not None else min(times)
        counters[mjd_max_key] = max(float(current_max), max(times)) if current_max is not None else max(times)
        counters[f"{band_name}_epochs_after_dr14_public_cutoff"] += sum(
            value > DR14_PUBLIC_MAX_MJD for value in times
        )
        counters[f"{band_name}_epochs_after_dr23_public_cutoff"] += sum(
            value > DR23_PUBLIC_MAX_MJD for value in times
        )

    delta_values = arrays.get("feat_dynamic_real", [])
    finite_delta_values = [float(value) for value in delta_values if _finite(value)]
    if finite_delta_values:
        delta_min_key = f"{band_name}_delta_t_min"
        delta_max_key = f"{band_name}_delta_t_max"
        current_min = counters.get(delta_min_key)
        current_max = counters.get(delta_max_key)
        counters[delta_min_key] = (
            min(float(current_min), min(finite_delta_values))
            if current_min is not None
            else min(finite_delta_values)
        )
        counters[delta_max_key] = (
            max(float(current_max), max(finite_delta_values))
            if current_max is not None
            else max(finite_delta_values)
        )
    counters[f"{band_name}_delta_t_negative_values"] += sum(
        _finite(value) and float(value) < 0 for value in delta_values
    )
    counters[f"{band_name}_delta_t_zero_values"] += sum(
        _finite(value) and float(value) == 0 for value in delta_values
    )
    counters[f"{band_name}_delta_t_positive_values"] += sum(
        _finite(value) and float(value) > 0 for value in delta_values
    )
    counters[f"{band_name}_delta_t_nonfinite_values"] += sum(
        not _finite(value) for value in delta_values
    )

    if len(mjd_raw) > 1:
        mjd_diffs = [
            float(right) - float(left)
            if _finite(left) and _finite(right)
            else None
            for left, right in zip(mjd_raw[:-1], mjd_raw[1:])
        ]
        finite_diffs = [value for value in mjd_diffs if value is not None]
        if finite_diffs and all(value > 0 for value in finite_diffs):
            counters[f"{band_name}_mjd_ascending_sources"] += 1
        elif finite_diffs and all(value < 0 for value in finite_diffs):
            counters[f"{band_name}_mjd_descending_sources"] += 1
        elif finite_diffs:
            counters[f"{band_name}_mjd_mixed_order_sources"] += 1

        if len(delta_values) == len(mjd_raw):
            counters[f"{band_name}_delta_t_length_n_rows"] += 1
            offsets = {
                "offset0": delta_values[:-1],
                "offset1": delta_values[1:],
            }
        elif len(delta_values) == len(mjd_raw) - 1:
            counters[f"{band_name}_delta_t_length_n_minus_1_rows"] += 1
            offsets = {"offset0": delta_values}
        else:
            counters[f"{band_name}_delta_t_unaligned_rows"] += 1
            offsets = {}

        elapsed_from_first = [
            float(value) - float(mjd_raw[0])
            if _finite(value) and _finite(mjd_raw[0])
            else None
            for value in mjd_raw
        ]
        elapsed_offsets = {
            "offset0_elapsed": elapsed_from_first[:-1],
            "offset1_elapsed": elapsed_from_first[1:],
        }

        # The dataset card describes feat_dynamic_real as delta_t in days,
        # but does not state its index alignment. Test preceding/following
        # offsets, signed/absolute gaps, and elapsed-time-from-first variants.
        for offset_name, offset_values in offsets.items():
            for sign_name in ("signed", "absolute"):
                alignment_name = f"{offset_name}_{sign_name}"
                expected_values = [
                    None if value is None
                    else value if sign_name == "signed"
                    else abs(value)
                    for value in mjd_diffs
                ]
                _record_delta_t_alignment(
                    counters,
                    band_name,
                    alignment_name,
                    offset_values,
                    expected_values,
                )
        for offset_name, offset_values in elapsed_offsets.items():
            for sign_name in ("signed", "absolute"):
                alignment_name = f"{offset_name}_{sign_name}"
                expected_values = [
                    None if value is None
                    else value if sign_name == "signed"
                    else abs(value)
                    for value in elapsed_from_first[:-1]
                ]
                if offset_name == "offset1_elapsed":
                    expected_values = [
                        None if value is None
                        else value if sign_name == "signed"
                        else abs(value)
                        for value in elapsed_from_first[1:]
                    ]
                _record_delta_t_alignment(
                    counters,
                    band_name,
                    alignment_name,
                    offset_values,
                    expected_values,
                )
    else:
        counters[f"{band_name}_delta_t_unaligned_rows"] += 1



def audit_parquet_files(
    data_dir: Path,
    *,
    expected_total_rows: int | None = EXPECTED_TOTAL_ROWS,
) -> dict[str, Any]:
    errors: list[str] = []
    split_rows: dict[str, int] = {}
    split_class_counts: dict[str, dict[str, int]] = {}
    split_band_counts: dict[str, dict[str, Any]] = {}
    global_ids: dict[str, str] = {}
    all_id_classes: set[str] = set()
    all_ood_classes: set[str] = set()
    reference_schema = None
    schema_text: str | None = None
    schema_hash: str | None = None
    file_records: list[dict[str, Any]] = []
    total_rows = 0
    cross_split_duplicates = 0

    for split, names in EXPECTED_FILES.items():
        class_counts: Counter[str] = Counter()
        band_counts: Counter[str] = Counter()
        counters: Counter[str] = Counter()
        seen_in_split: set[str] = set()
        split_rows[split] = 0
        found_files = 0

        for name in names:
            path = data_dir / name
            if not path.is_file():
                errors.append(f"missing source artifact: {name}")
                continue
            found_files += 1

            parquet = pq.ParquetFile(path)
            schema = parquet.schema_arrow
            missing_columns = sorted(REQUIRED_COLUMNS - set(schema.names))
            if missing_columns:
                errors.append(f"{name}: missing columns {missing_columns}")

            current_schema = str(schema)
            current_schema_hash = hashlib.sha256(
                current_schema.encode("utf-8")
            ).hexdigest()
            if reference_schema is None:
                reference_schema = schema
                schema_text = current_schema
                schema_hash = current_schema_hash
            elif not reference_schema.equals(schema, check_metadata=False):
                errors.append(f"{name}: schema differs from the first Parquet file")

            file_rows = 0
            for batch in parquet.iter_batches(batch_size=512):
                for row in batch.to_pylist():
                    file_rows += 1
                    split_rows[split] += 1
                    total_rows += 1

                    source_id = row.get("sourceid")
                    if not isinstance(source_id, str) or not source_id.strip():
                        errors.append(f"{name}: row has empty or invalid sourceid")
                        continue
                    source_id = source_id.strip()

                    if source_id in seen_in_split:
                        errors.append(
                            f"{name}: duplicate sourceid within split: {source_id}"
                        )
                    seen_in_split.add(source_id)
                    previous_split = global_ids.get(source_id)
                    if previous_split is not None and previous_split != split:
                        cross_split_duplicates += 1
                        errors.append(
                            f"sourceid leakage across splits: {source_id} "
                            f"({previous_split}, {split})"
                        )
                    global_ids[source_id] = split

                    label = row.get("class_str")
                    if not isinstance(label, str) or not label.strip():
                        errors.append(f"{source_id}: missing class_str")
                    else:
                        label = label.strip()
                        class_counts[label] += 1
                        if split == "anom":
                            all_ood_classes.add(label)
                            if label not in OOD_CLASSES:
                                errors.append(
                                    f"{source_id}: unexpected anomaly label {label!r}"
                                )
                        else:
                            all_id_classes.add(label)
                            if label not in ID_CLASSES:
                                errors.append(
                                    f"{source_id}: unexpected in-distribution "
                                    f"label {label!r}"
                                )

                    period = row.get("period")
                    if not _finite(period) or float(period) <= 0:
                        counters["invalid_period_rows"] += 1

                    ra, dec = row.get("ra"), row.get("dec")
                    if (
                        not _finite(ra)
                        or not _finite(dec)
                        or not 0 <= float(ra) < 360
                        or not -90 <= float(dec) <= 90
                    ):
                        counters["invalid_coordinate_rows"] += 1

                    bands = row.get("bands_data")
                    if not isinstance(bands, dict):
                        errors.append(f"{source_id}: bands_data is not a struct")
                        continue
                    for band_name in BANDS:
                        band_data = bands.get(band_name)
                        if band_data is not None:
                            band_counts[band_name] += 1
                        _audit_band(
                            band_data,
                            source_id=source_id,
                            band_name=band_name,
                            counters=counters,
                            errors=errors,
                        )
                    if bands.get("g") is not None and bands.get("r") is not None:
                        counters["g_and_r_present"] += 1
                    else:
                        counters["missing_g_or_r_rows"] += 1

            file_records.append(
                {
                    "name": name,
                    "rows": file_rows,
                    "size_bytes": path.stat().st_size,
                    "sha256": sha256_file(path),
                    "schema_sha256": current_schema_hash,
                }
            )

        if found_files != len(names):
            errors.append(
                f"{split}: expected {len(names)} Parquet files, found {found_files}"
            )
        split_class_counts[split] = dict(sorted(class_counts.items()))
        split_band_counts[split] = {
            "band_rows": dict(sorted(band_counts.items())),
            "qc": dict(sorted(counters.items())),
        }

    if expected_total_rows is not None and total_rows != expected_total_rows:
        errors.append(
            f"dataset row count changed: expected {expected_total_rows}, "
            f"got {total_rows}"
        )
    if all_id_classes != ID_CLASSES:
        errors.append(
            f"in-distribution taxonomy mismatch: expected {sorted(ID_CLASSES)}, "
            f"got {sorted(all_id_classes)}"
        )
    if all_ood_classes != OOD_CLASSES:
        errors.append(
            f"anomaly taxonomy mismatch: expected {sorted(OOD_CLASSES)}, "
            f"got {sorted(all_ood_classes)}"
        )
    if all_id_classes & all_ood_classes:
        errors.append(
            f"ID/OOD class leakage: {sorted(all_id_classes & all_ood_classes)}"
        )

    time_range_by_split_band: dict[str, dict[str, Any]] = {}
    for split in EXPECTED_FILES:
        time_range_by_split_band[split] = {}
        qc = split_band_counts[split]["qc"]
        for band_name in BANDS:
            time_range_by_split_band[split][band_name] = {
                "mjd_min": qc.get(f"{band_name}_mjd_min"),
                "mjd_max": qc.get(f"{band_name}_mjd_max"),
                "epochs_after_dr14_public_cutoff": int(
                    qc.get(f"{band_name}_epochs_after_dr14_public_cutoff", 0)
                ),
                "epochs_after_dr23_public_cutoff": int(
                    qc.get(f"{band_name}_epochs_after_dr23_public_cutoff", 0)
                ),
                "mjd_order": {
                    "ascending_rows": int(
                        qc.get(f"{band_name}_mjd_ascending_sources", 0)
                    ),
                    "descending_rows": int(
                        qc.get(f"{band_name}_mjd_descending_sources", 0)
                    ),
                    "mixed_order_rows": int(
                        qc.get(f"{band_name}_mjd_mixed_order_sources", 0)
                    ),
                },
                "delta_t_values": {
                    "min": qc.get(f"{band_name}_delta_t_min"),
                    "max": qc.get(f"{band_name}_delta_t_max"),
                    "negative_values": int(
                        qc.get(f"{band_name}_delta_t_negative_values", 0)
                    ),
                    "zero_values": int(
                        qc.get(f"{band_name}_delta_t_zero_values", 0)
                    ),
                    "positive_values": int(
                        qc.get(f"{band_name}_delta_t_positive_values", 0)
                    ),
                    "nonfinite_values": int(
                        qc.get(f"{band_name}_delta_t_nonfinite_values", 0)
                    ),
                },
                "delta_t_alignment_candidates": {
                    alignment: {
                        "compared_pairs": int(
                            qc.get(f"{band_name}_delta_t_{alignment}_compared_pairs", 0)
                        ),
                        "mismatch_pairs": int(
                            qc.get(f"{band_name}_delta_t_{alignment}_mismatch_pairs", 0)
                        ),
                        "max_abs_residual_days": qc.get(
                            f"{band_name}_delta_t_{alignment}_max_abs_residual_days"
                        ),
                        "tolerance_days": DELTA_T_MJD_TOLERANCE_DAYS,
                    }
                    for alignment in (
                        "offset0_signed",
                        "offset1_signed",
                        "offset0_absolute",
                        "offset1_absolute",
                        "offset0_elapsed_signed",
                        "offset1_elapsed_signed",
                        "offset0_elapsed_absolute",
                        "offset1_elapsed_absolute",
                    )
                },
            }

    dr14_cutoff_exceeded = any(
        item["epochs_after_dr14_public_cutoff"] > 0
        for split in time_range_by_split_band.values()
        for item in split.values()
    )

    curated_candidate = audit_group_safe_candidate(data_dir)
    paper_counts_by_split = {
        split: dict(counts) for split, counts in PAPER_TABLE_COUNTS.items()
    }
    source_g_r_presence_by_split = {
        split: int(split_band_counts[split]["qc"].get("g_and_r_present", 0))
        for split in ("train", "validation", "test")
    }
    paper_rows_by_split = {
        split: int(sum(counts.values()))
        for split, counts in PAPER_TABLE_COUNTS.items()
    }
    candidate_rows_by_split = {
        split: int(curated_candidate["eligible_rows_by_split"][split])
        for split in ("train", "validation", "test")
    }
    valid_two_band_rows_by_split = {
        split: int(
            sum(
                counts["both_valid_rows"]
                for counts in curated_candidate["class_band_coverage_by_split"][split].values()
            )
        )
        for split in ("train", "validation", "test")
    }
    paper_count_comparison = {
        "reference": "arXiv:2510.06200, Table 1",
        "paper_class_counts_by_split": paper_counts_by_split,
        "paper_rows_by_split": paper_rows_by_split,
        "source_g_and_r_presence_rows_by_split": source_g_r_presence_by_split,
        "source_presence_delta_from_paper_by_split": {
            split: source_g_r_presence_by_split[split] - paper_rows_by_split[split]
            for split in paper_rows_by_split
        },
        "source_presence_matches_paper_totals": (
            source_g_r_presence_by_split == paper_rows_by_split
        ),
        "two_band_valid_rows_before_group_dedup_by_split": valid_two_band_rows_by_split,
        "quality_exclusions_after_paper_band_presence_by_split": {
            split: source_g_r_presence_by_split[split] - valid_two_band_rows_by_split[split]
            for split in paper_rows_by_split
        },
        "duplicate_rows_excluded_after_quality_by_split": {
            split: valid_two_band_rows_by_split[split] - candidate_rows_by_split[split]
            for split in paper_rows_by_split
        },
        "group_safe_candidate_rows_by_split": candidate_rows_by_split,
        "group_safe_candidate_delta_from_paper_by_split": {
            split: candidate_rows_by_split[split] - paper_rows_by_split[split]
            for split in paper_rows_by_split
        },
        "group_safe_candidate_class_delta_by_split": {
            split: {
                label: curated_candidate["eligible_class_counts_by_split"][split].get(
                    label, 0
                )
                - PAPER_TABLE_COUNTS[split][label]
                for label in PAPER_TABLE_COUNTS[split]
            }
            for split in PAPER_TABLE_COUNTS
        },
        "group_safe_excluded_rows_after_band_presence_by_split": {
            split: source_g_r_presence_by_split[split] - candidate_rows_by_split[split]
            for split in paper_rows_by_split
        },
    }

    return {
        "status": "PASS" if not errors else "FAIL",
        "time_semantics": {
            "source_release_status": "CONFLICTING_PUBLIC_EVIDENCE",
            "paper_source_release_claim": "ZTF DR23",
            "public_builder_script_source": "ZTF DR14 HATS ztf_source",
            "source_release_reconciliation": "NOT_VERIFIED",
            "dr14_public_max_mjd": DR14_PUBLIC_MAX_MJD,
            "dr23_public_max_mjd": DR23_PUBLIC_MAX_MJD,
            "dr14_public_cutoff_exceeded_by_any_source_epoch": dr14_cutoff_exceeded,
            "source_time_column": "mjd",
            "source_time_reference": (
                "NOT_VERIFIED; if the released data came from the DR23 GUI lightcurve query, "
                "IRSA documents mjd as exposure-start. The exact source lineage is unresolved."
            ),
            "source_time_scale": "NOT_SPECIFIED_IN_STAR_EMBED_DATASET_CARD_OR_PAPER",
            "delta_t_semantics": "DOCUMENTED_AS_TIME_GAP_DAYS; ARRAY_ALIGNMENT_AND_SIGN_CONVENTION_NOT_SPECIFIED",
            "dr24_time_column": "hmjd",
            "dr24_time_reference": (
                "Heliocentric-based MJD at exposure midpoint, derived from HJD - 2400000.5"
            ),
            "conversion_applied": False,
            "compatibility": "NOT_EQUIVALENT",
            "model_transfer_to_dr24": "NOT_VERIFIED",
        },
        "time_range_by_split_band": time_range_by_split_band,
        "total_rows": total_rows,
        "unique_source_ids": len(global_ids),
        "cross_split_duplicate_source_ids": cross_split_duplicates,
        "split_rows": split_rows,
        "split_class_counts": split_class_counts,
        "split_band_counts_and_qc": split_band_counts,
        "in_distribution_classes": sorted(all_id_classes),
        "anomaly_classes": sorted(all_ood_classes),
        "schema_sha256": schema_hash,
        "schema": schema_text,
        "files": file_records,
        "errors": errors,
        "curated_candidate": curated_candidate,
        "paper_count_comparison": paper_count_comparison,
        "interpretation_limits": [
            "The paper claims ZTF DR23, while the public dataset-build query script points to ZTF DR14; the released Parquet source-release lineage is not reconciled.",
            "A timestamp later than the DR14 public cutoff would exclude a DR14-only origin for that epoch, but an earlier timestamp does not distinguish DR14 from DR23.",
            "sourceid is a Catalina Surveys DR1 identifier, not a DR24 OID.",
            "The source-provided train/validation/test/anom splits are audited, not regenerated.",
            "A passing source audit does not establish DR24 transfer performance or model accuracy.",
            "The anomaly split is an OOD-labelled holdout; it is not by itself a general scientific anomaly ground truth.",
        ],
    }




def _candidate_band_stats(band: Any) -> dict[str, Any]:
    """Count usable observations; reject points, not whole light curves, for bad errors."""
    if not isinstance(band, dict):
        return {
            "present": False,
            "structurally_valid": False,
            "valid_points": 0,
            "raw_observations": 0,
            "invalid_error_points": 0,
        }
    length = band.get("length")
    if isinstance(length, bool) or not isinstance(length, int) or length <= 0:
        return {
            "present": True,
            "structurally_valid": False,
            "valid_points": 0,
            "raw_observations": 0,
            "invalid_error_points": 0,
        }

    arrays: dict[str, list[Any]] = {}
    for field in ("target", "past_feat_dynamic_real", "mjd"):
        values = band.get(field)
        if not isinstance(values, list) or len(values) != length:
            return {
                "present": True,
                "structurally_valid": False,
                "valid_points": 0,
                "raw_observations": 0,
                "invalid_error_points": 0,
            }
        arrays[field] = values

    valid_points = 0
    invalid_error_points = 0
    for target, error, mjd in zip(
        arrays["target"],
        arrays["past_feat_dynamic_real"],
        arrays["mjd"],
    ):
        error_valid = _finite(error) and float(error) > 0
        if not error_valid:
            invalid_error_points += 1
        if _finite(target) and error_valid and _finite(mjd):
            valid_points += 1

    return {
        "present": True,
        "structurally_valid": True,
        "valid_points": valid_points,
        "raw_observations": length,
        "invalid_error_points": invalid_error_points,
    }


def audit_group_safe_candidate(data_dir: Path) -> dict[str, Any]:
    """Build a group-safe g/r cohort; filter invalid photometry points, not whole sources."""
    occurrences: dict[str, list[dict[str, Any]]] = {}
    original_class_counts: dict[str, Counter[str]] = {
        split: Counter() for split in EXPECTED_FILES
    }
    band_coverage: dict[str, dict[str, Counter[str]]] = {
        split: {} for split in EXPECTED_FILES
    }

    for split, names in EXPECTED_FILES.items():
        for name in names:
            path = data_dir / name
            if not path.is_file():
                continue
            parquet = pq.ParquetFile(path)
            for batch in parquet.iter_batches(batch_size=512):
                for row in batch.to_pylist():
                    source_id = row.get("sourceid")
                    if not isinstance(source_id, str) or not source_id.strip():
                        continue
                    source_id = source_id.strip()
                    label = row.get("class_str")
                    label = label.strip() if isinstance(label, str) else ""
                    bands = row.get("bands_data")
                    g_stats = _candidate_band_stats(
                        bands.get("g") if isinstance(bands, dict) else None
                    )
                    r_stats = _candidate_band_stats(
                        bands.get("r") if isinstance(bands, dict) else None
                    )
                    g_valid = (
                        g_stats["structurally_valid"] and g_stats["valid_points"] > 0
                    )
                    r_valid = (
                        r_stats["structurally_valid"] and r_stats["valid_points"] > 0
                    )
                    total_valid_observations = (
                        g_stats["valid_points"] + r_stats["valid_points"]
                    )
                    total_raw_observations = (
                        g_stats["raw_observations"] + r_stats["raw_observations"]
                    )
                    g_r_valid = (
                        g_valid
                        and r_valid
                        and total_valid_observations >= MIN_TOTAL_VALID_OBSERVATIONS
                    )
                    if label:
                        original_class_counts[split][label] += 1
                        coverage = band_coverage[split].setdefault(label, Counter())
                        coverage["source_rows"] += 1
                        coverage["g_present_rows"] += int(g_stats["present"])
                        coverage["r_present_rows"] += int(r_stats["present"])
                        coverage["g_valid_rows"] += int(g_valid)
                        coverage["r_valid_rows"] += int(r_valid)
                        coverage["both_bands_valid_rows"] += int(g_valid and r_valid)
                        coverage["both_valid_rows"] += int(g_r_valid)
                        coverage["g_valid_points"] += g_stats["valid_points"]
                        coverage["r_valid_points"] += r_stats["valid_points"]
                        coverage["raw_observations"] += total_raw_observations
                        coverage["valid_observations"] += total_valid_observations
                        coverage["invalid_g_error_points"] += g_stats[
                            "invalid_error_points"
                        ]
                        coverage["invalid_r_error_points"] += r_stats[
                            "invalid_error_points"
                        ]
                    period = row.get("period")
                    period_valid = _finite(period) and float(period) > 0
                    ra, dec = row.get("ra"), row.get("dec")
                    coordinates_valid = (
                        _finite(ra)
                        and _finite(dec)
                        and 0 <= float(ra) < 360
                        and -90 <= float(dec) <= 90
                    )
                    allowed_label = (
                        label in OOD_CLASSES if split == "anom" else label in ID_CLASSES
                    )
                    occurrences.setdefault(source_id, []).append(
                        {
                            "split": split,
                            "label": label,
                            "g_valid": g_valid,
                            "r_valid": r_valid,
                            "g_r_valid": g_r_valid,
                            "total_valid_observations": total_valid_observations,
                            "total_raw_observations": total_raw_observations,
                            "period_valid": period_valid,
                            "coordinates_valid": coordinates_valid,
                            "allowed_label": allowed_label,
                        }
                    )

    eligible: dict[str, Counter[str]] = {
        split: Counter() for split in EXPECTED_FILES
    }
    eligible_ids: dict[str, list[str]] = {split: [] for split in EXPECTED_FILES}
    exclusions: list[dict[str, Any]] = []
    duplicate_ids = 0
    cross_split_ids = 0
    missing_band_ids = 0
    invalid_curve_ids = 0
    invalid_label_ids = 0

    for source_id, records in sorted(occurrences.items()):
        reasons: list[str] = []
        splits = {record["split"] for record in records}
        if len(records) > 1:
            duplicate_ids += 1
            reasons.append("duplicate_sourceid")
        if len(splits) > 1:
            cross_split_ids += 1
            reasons.append("sourceid_cross_split_leakage")
        missing_g = any(not record["g_valid"] for record in records)
        missing_r = any(not record["r_valid"] for record in records)
        if missing_g or missing_r:
            missing_band_ids += 1
        if missing_g:
            reasons.append("missing_or_invalid_g_band")
        if missing_r:
            reasons.append("missing_or_invalid_r_band")
        if any(
            record["g_valid"]
            and record["r_valid"]
            and not record["g_r_valid"]
            for record in records
        ):
            reasons.append("fewer_than_32_valid_observations")
        if any(
            not record["period_valid"] or not record["coordinates_valid"]
            for record in records
        ):
            invalid_curve_ids += 1
            reasons.append("invalid_period_or_coordinates")
        if any(not record["allowed_label"] for record in records):
            invalid_label_ids += 1
            reasons.append("label_outside_declared_taxonomy")

        if reasons:
            exclusions.append(
                {
                    "sourceid": source_id,
                    "splits": sorted(splits),
                    "labels": sorted({record["label"] for record in records}),
                    "reasons": sorted(set(reasons)),
                }
            )
            continue

        record = records[0]
        split = record["split"]
        eligible[split][record["label"]] += 1
        eligible_ids[split].append(source_id)

    missing_id_classes = {
        split: sorted(ID_CLASSES - set(eligible[split]))
        for split in ("train", "validation", "test")
    }
    missing_ood_classes = sorted(OOD_CLASSES - set(eligible["anom"]))
    class_coverage_complete = all(not values for values in missing_id_classes.values())
    if not class_coverage_complete:
        candidate_status = "PARTIAL_CLASS_COVERAGE"
    else:
        candidate_status = "READY_FOR_FEATURE_ADAPTER"
    class_band_coverage = {
        split: {
            label: {
                "source_rows": int(counts["source_rows"]),
                "g_present_rows": int(counts["g_present_rows"]),
                "r_present_rows": int(counts["r_present_rows"]),
                "g_valid_rows": int(counts["g_valid_rows"]),
                "r_valid_rows": int(counts["r_valid_rows"]),
                "both_bands_valid_rows": int(counts["both_bands_valid_rows"]),
                "both_valid_rows": int(counts["both_valid_rows"]),
                "g_valid_points": int(counts["g_valid_points"]),
                "r_valid_points": int(counts["r_valid_points"]),
                "raw_observations": int(counts["raw_observations"]),
                "valid_observations": int(counts["valid_observations"]),
                "invalid_g_error_points": int(counts["invalid_g_error_points"]),
                "invalid_r_error_points": int(counts["invalid_r_error_points"]),
                "excluded_rows": int(
                    original_class_counts[split][label] - eligible[split][label]
                ),
                "retained_fraction": (
                    round(
                        eligible[split][label] / original_class_counts[split][label],
                        6,
                    )
                    if original_class_counts[split][label]
                    else 0.0
                ),
            }
            for label, counts in sorted(split_counts.items())
        }
        for split, split_counts in band_coverage.items()
    }
    split_hashes = {
        split: hashlib.sha256(
            ("\n".join(sorted(ids)) + ("\n" if ids else "")).encode("utf-8")
        ).hexdigest()
        for split, ids in eligible_ids.items()
    }

    return {
        "status": candidate_status,
        "minimum_total_valid_observations": MIN_TOTAL_VALID_OBSERVATIONS,
        "cohort_definition": (
            "Preserve the publisher's train/validation/test/anom split. Retain one "
            "record per sourceid only when both g and r bands are present, at least "
            "32 valid observations remain across both bands after dropping individual "
            "points with non-finite magnitude, non-finite MJD or non-positive uncertainty. "
            "A source is not rejected because of one bad point if at least 32 valid points remain. "
            "and period, coordinates and taxonomy are valid. Exclude every occurrence "
            "of duplicate or cross-split source IDs. Do not transform timestamps "
            "or feature values."
        ),
        "eligible_rows_by_split": {
            split: int(sum(counts.values())) for split, counts in eligible.items()
        },
        "eligible_class_counts_by_split": {
            split: dict(sorted(counts.items())) for split, counts in eligible.items()
        },
        "class_band_coverage_by_split": class_band_coverage,
        "eligible_source_id_sha256_by_split": split_hashes,
        "excluded_unique_source_ids": len(exclusions),
        "exclusion_counts": {
            "duplicate_source_ids": duplicate_ids,
            "cross_split_source_ids": cross_split_ids,
            "missing_or_invalid_g_r_source_ids": missing_band_ids,
            "invalid_period_or_coordinate_source_ids": invalid_curve_ids,
            "invalid_taxonomy_source_ids": invalid_label_ids,
        },
        "excluded_source_ids": exclusions,
        "missing_in_distribution_classes_by_split": missing_id_classes,
        "missing_ood_classes_in_anom": missing_ood_classes,
        "limitations": [
            "This is a candidate cohort manifest, not an accepted training dataset.",
            "The original Parquet files and publisher splits remain unchanged.",
            "Source-ID isolation does not prove astrophysical identity across external catalogues.",
            "The MJD time scale and heliocentric correction remain unverified.",
            "No feature extraction, model training, calibration or evaluation is performed.",
            "Third-party rights review is still required before model training or redistribution.",
        ],
    }


def audit_acquisition_evidence(data_dir: Path) -> dict[str, Any]:
    evidence_path = data_dir / f"{data_dir.name}.evidence.json"
    query_path = data_dir / f"{data_dir.name}.evidence.query.json"
    errors: list[str] = []
    if not evidence_path.is_file():
        errors.append(f"missing acquisition evidence manifest: {evidence_path.name}")
        evidence: dict[str, Any] = {}
    else:
        evidence = json.loads(evidence_path.read_text(encoding="utf-8"))

    if evidence.get("benchmark_id") != "star_embed_ztf_40k":
        errors.append("evidence manifest benchmark_id mismatch")
    if evidence.get("source_id") != "star_embed_ztf_40k":
        errors.append("evidence manifest source_id mismatch")
    if evidence.get("immutable") is not True:
        errors.append("evidence manifest is not immutable")

    artifacts = evidence.get("artifacts", [])
    artifact_by_name = {
        Path(str(item.get("path", ""))).name: item
        for item in artifacts
        if isinstance(item, dict)
    }
    expected_names = {name for names in EXPECTED_FILES.values() for name in names}
    if set(artifact_by_name) != expected_names:
        errors.append(
            "evidence artifact names mismatch: "
            f"expected {sorted(expected_names)}, got {sorted(artifact_by_name)}"
        )

    for name, item in artifact_by_name.items():
        path = data_dir / name
        if not path.is_file():
            errors.append(f"evidence artifact missing on disk: {name}")
            continue
        if sha256_file(path) != item.get("sha256"):
            errors.append(f"evidence SHA-256 mismatch: {name}")
        if path.stat().st_size != item.get("size_bytes"):
            errors.append(f"evidence size mismatch: {name}")

    if not query_path.is_file():
        errors.append(f"missing resolved query manifest: {query_path.name}")
        query: dict[str, Any] = {}
    else:
        query = json.loads(query_path.read_text(encoding="utf-8"))

    revision = query.get("revision")
    canonical_query = json.dumps(
        query, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    expected_query_hash = evidence.get("query_manifest_sha256")
    actual_query_hash = hashlib.sha256(canonical_query).hexdigest() if query else None
    if expected_query_hash != actual_query_hash:
        errors.append("resolved query manifest SHA-256 mismatch")
    if (
        not isinstance(revision, str)
        or len(revision) != 40
        or any(character not in "0123456789abcdef" for character in revision.lower())
    ):
        errors.append("resolved Hugging Face revision is not a 40-character commit SHA")

    return {
        "status": "PASS" if not errors else "FAIL",
        "evidence_manifest": evidence_path.name,
        "query_manifest": query_path.name,
        "source_version": evidence.get("source_version"),
        "code_version": evidence.get("code_version"),
        "acquisition_timestamp": evidence.get("acquisition_timestamp"),
        "dataset_revision": revision,
        "artifact_hashes_verified": len(artifact_by_name) if not errors else 0,
        "errors": errors,
    }


def audit_star_embed_dataset(
    data_dir: Path,
    *,
    expected_total_rows: int | None = EXPECTED_TOTAL_ROWS,
) -> dict[str, Any]:
    evidence = audit_acquisition_evidence(data_dir)
    data = audit_parquet_files(data_dir, expected_total_rows=expected_total_rows)
    errors = evidence["errors"] + data["errors"]
    candidate_status = data["curated_candidate"]["status"]
    if not evidence["errors"] and candidate_status == "READY_FOR_FEATURE_ADAPTER":
        status = "CANDIDATE_WITH_EXCLUSIONS" if data["errors"] else "PASS"
    else:
        status = "FAIL"
    return {
        "schema_version": "star-embed-source-audit-v1",
        "benchmark_id": "star_embed_ztf_40k",
        "source_url": "https://huggingface.co/datasets/StarEmbed/ZTF_40k",
        "doi": "10.48550/arXiv.2510.06200",
        "declared_license": "MIT",
        "source_data_release": "Paper claims ZTF DR23; public build script points to ZTF DR14; exact release lineage NOT_VERIFIED",
        "source_identifier": "Catalina Surveys DR1 sourceid",
        "label_provenance": {
            "catalog": "Catalina Surveys Periodic Variable Star Catalog (CSDR1)",
            "label_status": "expert-vetted source catalogue labels",
            "ground_truth_limit": (
                "These are catalogue labels, not per-object spectroscopic confirmations."
            ),
        },
        "photometry": "AB magnitudes",
        "time_basis": {
            "column": "mjd",
            "time_scale": "not established by this source audit",
            "release_lineage": "paper claims DR23; public build script points to DR14; unresolved",
            "heliocentric_correction": "not established by this source audit",
            "compatibility_limit": (
                "Do not map MJD directly to DR24 HMJD or the frozen v0.2 feature contract "
                "without an explicit, validated time conversion."
            ),
        },
        "evidence": evidence,
        "data_audit": data,
        "source_snapshot_status": data["status"],
        "curated_candidate": data["curated_candidate"],
        "status": status,
        "errors": errors,
    }
