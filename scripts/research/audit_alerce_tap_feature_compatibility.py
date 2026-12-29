from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import random
import sys
import time
from collections import defaultdict
from datetime import UTC, datetime
from importlib.metadata import version as package_version
from pathlib import Path
from typing import Any

TAP_URL = "https://tap.alerce.online/tap"
EXPECTED_TRAINING_APPROVAL = (
    "EXPERIMENTAL_WEAK_LABEL_TRAINING_ONLY_OWNER_AUTHORIZED_2026-12-21"
)
FEATURE_COUNT = 142
SAMPLE_SIZE = 100
SAMPLE_SEED = 20261229
BATCH_SIZE = 10
RTOL = 1e-8
ATOL = 1e-10


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _float_or_none(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.upper() in {"NULL", "NAN", "INF", "+INF", "-INF"}:
        return None
    try:
        number = float(text)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def canonical_feature_name(name: str, fid: Any, expected: set[str]) -> str | None:
    name = str(name).strip()
    if name in expected:
        return name
    filter_id = str(fid).strip().lower()
    if filter_id in {"1", "g"} and f"{name}_1" in expected:
        return f"{name}_1"
    if filter_id in {"2", "r"} and f"{name}_2" in expected:
        return f"{name}_2"
    if filter_id in {"0", "none", ""} and name in expected:
        return name
    return None


def _feature_query(oids: list[str]) -> str:
    if not oids or any(not oid.startswith("ZTF") or "'" in oid for oid in oids):
        raise ValueError("Invalid or empty ZTF OID batch")
    values = ", ".join(f"'{oid}'" for oid in oids)
    return (
        'SELECT TOP 100000 oid, name, "value" AS feature_value, fid, '
        '"version" AS feature_version '
        f"FROM ztf.feature WHERE oid IN ({values})"
    )


def _tap_csv(query: str, *, maxrec: int = 100000) -> list[dict[str, str]]:
    import pyvo

    service = pyvo.dal.TAPService(TAP_URL)
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            results = service.search(query, maxrec=maxrec)
            table = results.to_table()
            if not table.colnames:
                raise RuntimeError("ALeRCE TAP returned an empty table")
            columns = [str(name).strip().lower() for name in table.colnames]
            return [
                {
                    column: str(row[original]).strip()
                    for column, original in zip(columns, table.colnames, strict=True)
                }
                for row in table
            ]
        except Exception as exc:  # noqa: BLE001 - preserve bounded TAP retry diagnostics
            last_error = exc
            if attempt < 2:
                time.sleep(2**attempt)
    query_hash = hashlib.sha256(query.encode("utf-8")).hexdigest()
    raise RuntimeError(
        f"ALeRCE TAP query failed after 3 attempts: {last_error}; "
        f"query_sha256={query_hash}"
    )


def select_fixed_sample(
    cohort_dir: Path,
) -> tuple[list[str], list[str], dict[str, Any], list[str]]:
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError("pyarrow is required by the diagnostic lock") from exc

    root = cohort_dir / "output"
    manifest_path = root / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("training_approval") != EXPECTED_TRAINING_APPROVAL:
        raise ValueError(
            "The pinned cohort does not have the expected experimental approval"
        )
    if manifest.get("independent_evaluation_approval") != "NOT_GRANTED":
        raise ValueError("Unexpected independent-evaluation approval state")
    if (
        manifest.get("identity_and_split", {}).get("cross_split_group_overlap_count")
        != 0
    ):
        raise ValueError("The pinned cohort reports source-group leakage")

    feature_names = (
        manifest.get("features", {})
        .get("142_ztf_candidate", {})
        .get("feature_names", [])
    )
    if len(feature_names) != FEATURE_COUNT or len(set(feature_names)) != FEATURE_COUNT:
        raise ValueError(
            "The pinned model feature schema is not exactly 142 unique names"
        )

    parquet_path = root / "train_142_ztf_candidate.parquet"
    artifact_record = manifest.get("artifacts", {}).get(
        "train_142_ztf_candidate.parquet"
    )
    if not isinstance(artifact_record, dict):
        raise TypeError("Training Parquet hash record is missing")
    actual_hash = sha256_file(parquet_path)
    if actual_hash != artifact_record.get("sha256"):
        raise ValueError("Training Parquet SHA-256 does not match cohort manifest")

    metadata = pq.read_table(
        parquet_path, columns=["oid", "classALeRCE", "group_sha256"]
    ).to_pylist()
    by_class: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    group_labels: dict[str, str] = {}
    for row in metadata:
        label = str(row["classALeRCE"])
        oid = str(row["oid"])
        group = str(row["group_sha256"])
        if label == "SLSN" or not oid.startswith("ZTF"):
            continue
        previous_label = group_labels.setdefault(group, label)
        if previous_label != label:
            raise ValueError(f"Conflicting labels inside source group {group}")
        by_class[label][group].append(oid)
    classes = sorted(label for label, groups in by_class.items() if groups)
    if len(classes) != 14:
        raise ValueError(
            f"Expected 14 trainable weak-label classes; found {len(classes)}"
        )

    rng = random.Random(SAMPLE_SEED)
    sample: list[str] = []
    selected_groups: list[str] = []
    remaining: dict[str, dict[str, list[str]]] = {}
    for label in classes:
        groups = sorted(by_class[label])
        if len(groups) < 7:
            raise ValueError(
                f"Insufficient independent source groups for class {label}"
            )
        selected = rng.sample(groups, 7)
        for group in selected:
            sample.append(rng.choice(sorted(by_class[label][group])))
            selected_groups.append(group)
        remaining[label] = {
            group: by_class[label][group]
            for group in groups
            if group not in set(selected)
        }

    while len(sample) < SAMPLE_SIZE:
        available = [(label, group) for label in classes for group in remaining[label]]
        if not available:
            raise ValueError("The cohort cannot supply the fixed 100-group sample")
        label, group = rng.choice(available)
        sample.append(rng.choice(sorted(by_class[label][group])))
        selected_groups.append(group)
        del remaining[label][group]

    if (
        len(sample) != SAMPLE_SIZE
        or len(set(sample)) != SAMPLE_SIZE
        or len(set(selected_groups)) != SAMPLE_SIZE
    ):
        raise ValueError(
            "Fixed sample is not exactly 100 unique OIDs and source groups"
        )
    return sample, selected_groups, manifest, feature_names


def load_archived_feature_rows(
    cohort_dir: Path, oids: list[str], feature_names: list[str]
) -> dict[str, dict[str, Any]]:
    import pyarrow.parquet as pq

    path = cohort_dir / "output" / "train_142_ztf_candidate.parquet"
    table = pq.read_table(
        path,
        columns=["oid", *feature_names],
        filters=[("oid", "in", oids)],
    )
    rows = table.to_pylist()
    result: dict[str, dict[str, Any]] = {}
    for row in rows:
        oid = str(row["oid"])
        if oid in result:
            raise ValueError(f"Duplicate OID in archived training table: {oid}")
        result[oid] = row
    if set(result) != set(oids):
        missing = sorted(set(oids) - set(result))
        raise ValueError(f"Archived feature rows are missing for {len(missing)} OIDs")
    return result


def summarize_feature_version(
    version: str,
    sample_oids: list[str],
    feature_names: list[str],
    archived_rows: dict[str, dict[str, Any]],
    live_rows: dict[str, dict[str, list[float | None]]],
) -> dict[str, Any]:
    total_cells = len(sample_oids) * len(feature_names)
    covered_cells = 0
    duplicate_cells = 0
    finite_pairs = 0
    numeric_matches = 0
    both_nonfinite = 0
    finite_status_mismatches = 0
    missing_cells = 0
    max_absolute_error = 0.0
    max_relative_error = 0.0
    full_coverage_objects = 0
    full_parity_objects = 0

    for oid in sample_oids:
        archived = archived_rows[oid]
        live = live_rows.get(oid, {})
        object_full_coverage = True
        object_full_parity = True
        for feature in feature_names:
            values = live.get(feature, [])
            if not values:
                missing_cells += 1
                object_full_coverage = False
                object_full_parity = False
                continue
            covered_cells += 1
            if len(values) != 1:
                duplicate_cells += 1
                object_full_coverage = False
                object_full_parity = False
                continue

            expected = _float_or_none(archived.get(feature))
            actual = values[0]
            if expected is None and actual is None:
                both_nonfinite += 1
                continue
            if expected is None or actual is None:
                finite_status_mismatches += 1
                object_full_parity = False
                continue

            finite_pairs += 1
            difference = abs(expected - actual)
            relative = difference / max(abs(expected), 1.0)
            max_absolute_error = max(max_absolute_error, difference)
            max_relative_error = max(max_relative_error, relative)
            if math.isclose(expected, actual, rel_tol=RTOL, abs_tol=ATOL):
                numeric_matches += 1
            else:
                object_full_parity = False

        if object_full_coverage:
            full_coverage_objects += 1
        if object_full_parity:
            full_parity_objects += 1

    return {
        "version": version,
        "sample_objects": len(sample_oids),
        "expected_feature_count": len(feature_names),
        "total_feature_cells": total_cells,
        "covered_feature_cells": covered_cells,
        "coverage_fraction": covered_cells / total_cells if total_cells else 0.0,
        "missing_feature_cells": missing_cells,
        "duplicate_feature_cells": duplicate_cells,
        "finite_comparison_pairs": finite_pairs,
        "numeric_matches_within_tolerance": numeric_matches,
        "numeric_match_fraction": (
            numeric_matches / finite_pairs if finite_pairs else None
        ),
        "both_nonfinite_cells": both_nonfinite,
        "finite_status_mismatches": finite_status_mismatches,
        "objects_with_full_feature_coverage": full_coverage_objects,
        "objects_with_full_numeric_parity": full_parity_objects,
        "max_absolute_error": max_absolute_error,
        "max_relative_error": max_relative_error,
        "tolerances": {"rtol": RTOL, "atol": ATOL},
    }


def audit(
    cohort_dir: Path,
    output_path: Path,
    model_dir: Path,
    cohort_run_id: str,
    artifact_id: str,
    artifact_sha256: str,
    model_run_id: str,
    model_artifact_id: str,
    model_artifact_sha256: str,
) -> dict:
    sample_oids, sample_groups, cohort_manifest, feature_names = select_fixed_sample(
        cohort_dir
    )
    cohort_manifest_sha256 = sha256_file(cohort_dir / "output" / "manifest.json")
    model_manifest_path = model_dir / "training_manifest.json"
    model_manifest = json.loads(model_manifest_path.read_text(encoding="utf-8"))
    expected_feature_hash = hashlib.sha256(
        "\n".join(feature_names).encode("utf-8")
    ).hexdigest()
    if model_manifest.get("dataset_artifact_id") != int(artifact_id):
        raise ValueError(
            "Model training manifest references a different cohort artifact"
        )
    if model_manifest.get("dataset_artifact_run_id") != int(cohort_run_id):
        raise ValueError("Model training manifest references a different cohort run")
    if model_manifest.get("dataset_manifest_sha256") != cohort_manifest_sha256:
        raise ValueError("Model training manifest cohort hash does not match")
    if model_manifest.get("feature_count") != FEATURE_COUNT:
        raise ValueError("Model training manifest feature count is not 142")
    if model_manifest.get("feature_names_sha256") != expected_feature_hash:
        raise ValueError(
            "Model training feature-name hash does not match cohort schema"
        )

    model_hashes = model_manifest.get("artifact_hashes", {})
    if not isinstance(model_hashes, dict) or len(model_hashes) != 13:
        raise ValueError("Model artifact hash manifest is incomplete")
    for filename, expected_hash in model_hashes.items():
        artifact_path = (model_dir / filename).resolve()
        if (
            model_dir.resolve() not in artifact_path.parents
            or not artifact_path.is_file()
        ):
            raise ValueError(f"Invalid or missing model artifact file: {filename}")
        if sha256_file(artifact_path) != expected_hash:
            raise ValueError(f"Model artifact SHA-256 mismatch: {filename}")

    archived_rows = load_archived_feature_rows(cohort_dir, sample_oids, feature_names)

    versions = _tap_csv(
        'SELECT TOP 1000 "version" AS feature_version, '
        "step_id_feature, step_id_preprocess FROM ztf.feature_version",
        maxrec=1000,
    )
    feature_rows: list[dict[str, str]] = []
    query_hashes: list[str] = []
    for offset in range(0, len(sample_oids), BATCH_SIZE):
        batch = sample_oids[offset : offset + BATCH_SIZE]
        query = _feature_query(batch)
        query_hashes.append(hashlib.sha256(query.encode("utf-8")).hexdigest())
        feature_rows.extend(_tap_csv(query))

    expected = set(feature_names)
    grouped: dict[str, dict[str, dict[str, list[float | None]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(list))
    )
    extras: set[str] = set()
    for row in feature_rows:
        oid = row.get("oid", "")
        if oid not in set(sample_oids):
            continue
        version = row.get("feature_version", "") or "UNKNOWN"
        canonical = canonical_feature_name(
            row.get("name", ""), row.get("fid", ""), expected
        )
        if canonical is None:
            extras.add(row.get("name", ""))
            continue
        grouped[version][oid][canonical].append(
            _float_or_none(row.get("feature_value"))
        )

    summaries = [
        summarize_feature_version(
            version,
            sample_oids,
            feature_names,
            archived_rows,
            grouped[version],
        )
        for version in sorted(grouped)
    ]
    compatible = [
        item
        for item in summaries
        if item["coverage_fraction"] == 1.0
        and item["missing_feature_cells"] == 0
        and item["duplicate_feature_cells"] == 0
        and item["finite_status_mismatches"] == 0
        and item["finite_comparison_pairs"] > 0
        and item["numeric_match_fraction"] == 1.0
        and item["objects_with_full_numeric_parity"] == SAMPLE_SIZE
    ]
    if compatible:
        status = "COMPATIBLE"
    elif feature_rows:
        status = "INCOMPATIBLE"
    else:
        status = "INCOMPATIBLE_NO_LIVE_FEATURE_ROWS"

    report = {
        "schema_version": "1.0",
        "audit": "ALeRCE live TAP feature compatibility against frozen cohort features",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "pyvo": package_version("pyvo"),
            "astropy": package_version("astropy"),
            "pyarrow": package_version("pyarrow"),
        },
        "status": status,
        "decision": (
            "No feature version is approved automatically. Compatibility is a diagnostic "
            "only and does not approve training, calibration, or independent evaluation."
        ),
        "source_cohort": {
            "workflow_run_id": str(cohort_run_id),
            "artifact_id": str(artifact_id),
            "artifact_zip_sha256": artifact_sha256,
            "artifact_manifest_training_approval": cohort_manifest.get(
                "training_approval"
            ),
            "independent_evaluation_approval": cohort_manifest.get(
                "independent_evaluation_approval"
            ),
            "training_parquet_sha256": sha256_file(
                cohort_dir / "output" / "train_142_ztf_candidate.parquet"
            ),
            "feature_schema_sha256": expected_feature_hash,
        },
        "source_model_artifact": {
            "workflow_run_id": str(model_run_id),
            "artifact_id": str(model_artifact_id),
            "artifact_zip_sha256": model_artifact_sha256,
            "training_status": model_manifest.get("status"),
            "feature_count": model_manifest.get("feature_count"),
            "dataset_manifest_sha256": model_manifest.get("dataset_manifest_sha256"),
            "artifact_files_verified": len(model_hashes),
            "model_types": sorted(model_manifest.get("models", {}).keys()),
        },
        "tap": {
            "service": TAP_URL,
            "feature_table": "ztf.feature",
            "feature_version_table": "ztf.feature_version",
            "query_batch_size": BATCH_SIZE,
            "query_sha256": query_hashes,
            "feature_version_rows": versions,
            "returned_feature_rows": len(feature_rows),
        },
        "sample": {
            "count": len(sample_oids),
            "seed": SAMPLE_SEED,
            "class_count": 14,
            "unique_source_groups": len(set(sample_groups)),
            "oids": sorted(sample_oids),
            "oids_sha256": hashlib.sha256(
                "\n".join(sorted(sample_oids)).encode("utf-8")
            ).hexdigest(),
            "source_group_hashes_sha256": hashlib.sha256(
                "\n".join(sorted(sample_groups)).encode("utf-8")
            ).hexdigest(),
        },
        "expected_features": {
            "count": len(feature_names),
            "names": feature_names,
        },
        "live_feature_versions": summaries,
        "unmapped_live_feature_names": sorted(name for name in extras if name),
        "limitations": [
            "The cohort uses catalogue-derived ALeRCE weak labels, not independent astrophysical ground truth.",
            "The source cohort has experimental training approval only; independent evaluation approval is not granted.",
            "A successful feature match does not establish physical-source identity or scientific model validity.",
            "The audit does not change the DR24 native feature schema or the frozen v0.2.0 baseline.",
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit current ALeRCE TAP feature parity against a frozen cohort."
    )
    parser.add_argument("--cohort-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cohort-run-id", required=True)
    parser.add_argument("--artifact-id", required=True)
    parser.add_argument("--artifact-sha256", required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--model-run-id", required=True)
    parser.add_argument("--model-artifact-id", required=True)
    parser.add_argument("--model-artifact-sha256", required=True)
    args = parser.parse_args()
    report = audit(
        args.cohort_dir,
        args.output,
        args.model_dir,
        args.cohort_run_id,
        args.artifact_id,
        args.artifact_sha256,
        args.model_run_id,
        args.model_artifact_id,
        args.model_artifact_sha256,
    )
    print(
        json.dumps({"status": report["status"], "report": str(args.output)}, indent=2)
    )


if __name__ == "__main__":
    main()
