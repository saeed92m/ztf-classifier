"""Build one canonical production artifact and verify it across platforms."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import xgboost as xgb

from ztf_classifier.models.inference import XGBoostInferenceEngine
from ztf_classifier.models.production_inference import ProductionInferenceService
from ztf_classifier.pipeline.model import ModelPipeline

DEFAULT_DATASET = Path("data/processed/features_v0.2.parquet")
DEFAULT_FOLDS = Path("reports/tables/stratified_cv_fold_assignments_v0.1.parquet")
DEFAULT_FEATURE_SCHEMA = Path("reports/tables/final_feature_set_v0.2.parquet")
DEFAULT_MODEL_CONFIG = Path("reports/tables/final_model_config_v0.2.json")

NUMERIC_TOLERANCE = 1e-6
NUMERIC_FIELDS = {
    "raw_probabilities",
    "calibrated_probabilities",
    "ood_anomaly_score",
    "ood_normality_score",
    "ood_anomaly_percentile",
}


def sha256_file(path: Path) -> str:
    """Return a streaming SHA-256 digest for one file."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_array(values: np.ndarray) -> str:
    """Hash a normalized, contiguous numerical array."""
    array = np.asarray(values)
    if array.dtype.kind == "f":
        array = array.astype("<f8", copy=False)
    elif array.dtype.kind in {"i", "u"}:
        array = array.astype("<i8" if array.dtype.kind == "i" else "<u8", copy=False)
    elif array.dtype.kind == "b":
        array = array.astype("?", copy=False)
    array = np.ascontiguousarray(array)
    return hashlib.sha256(array.tobytes()).hexdigest()


def package_version(distribution: str) -> str:
    """Return an installed distribution version."""
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        return "NOT_INSTALLED"


def write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write deterministic, readable JSON."""
    Path(path).write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def artifact_file_hashes(artifact_dir: Path) -> dict[str, str]:
    """Hash every file in an artifact directory."""
    root = Path(artifact_dir).resolve()
    files = sorted(path for path in root.rglob("*") if path.is_file())
    if not files:
        raise RuntimeError(f"Production artifact is empty: {root}")
    return {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in files
    }


def prepared_feature_values(
    artifact_dir: Path,
    dataset: pd.DataFrame,
) -> np.ndarray:
    """Create the exact feature matrix consumed by production inference."""
    service = ProductionInferenceService(artifact_dir)
    engine = XGBoostInferenceEngine(
        model=service.loaded_artifact.model_artifact.model,
        feature_schema_path=Path(artifact_dir) / "feature_schema.parquet",
    )
    features = engine.prepare_features(dataset)
    values = np.asarray(features.to_numpy(dtype=np.float64), dtype=np.float64)
    if values.shape != (150, 42):
        raise RuntimeError(
            f"Prepared production features have unexpected shape: {values.shape}"
        )
    if not np.isfinite(values[~np.isnan(values)]).all():
        raise RuntimeError("Prepared production features contain invalid values.")
    return np.ascontiguousarray(values, dtype="<f8")


def prediction_arrays(result: Any) -> dict[str, np.ndarray]:
    """Extract every persisted production output used by Preview 6."""
    arrays: dict[str, np.ndarray] = {
        "raw_probabilities": np.asarray(result.raw_probabilities, dtype=np.float64),
        "raw_predicted_class_indices": np.asarray(
            result.raw_predicted_class_indices,
            dtype=np.int64,
        ),
        "raw_predicted_labels": np.asarray(result.raw_predicted_labels, dtype="U"),
    }

    if (
        result.calibrated_probabilities is None
        or result.calibrated_predicted_class_indices is None
        or result.calibrated_predicted_labels is None
    ):
        raise RuntimeError("Production artifact does not provide calibrated predictions.")
    arrays.update(
        {
            "calibrated_probabilities": np.asarray(
                result.calibrated_probabilities,
                dtype=np.float64,
            ),
            "calibrated_predicted_class_indices": np.asarray(
                result.calibrated_predicted_class_indices,
                dtype=np.int64,
            ),
            "calibrated_predicted_labels": np.asarray(
                result.calibrated_predicted_labels,
                dtype="U",
            ),
        }
    )

    if result.conformal is None:
        raise RuntimeError("Production artifact does not provide conformal diagnostics.")
    arrays.update(
        {
            "conformal_alphas": np.asarray(
                [item.alpha for item in result.conformal.results],
                dtype=np.float64,
            ),
            "conformal_thresholds": np.asarray(
                [item.threshold for item in result.conformal.results],
                dtype=np.float64,
            ),
            "conformal_prediction_sets": np.stack(
                [item.prediction_sets for item in result.conformal.results],
                axis=0,
            ).astype(bool, copy=False),
        }
    )

    if result.ood is None:
        raise RuntimeError("Production artifact does not provide OOD diagnostics.")
    arrays.update(
        {
            "ood_anomaly_score": np.asarray(result.ood.anomaly_score, dtype=np.float64),
            "ood_normality_score": np.asarray(
                result.ood.normality_score,
                dtype=np.float64,
            ),
            "ood_anomaly_percentile": np.asarray(
                result.ood.anomaly_percentile,
                dtype=np.float64,
            ),
            "ood_isolation_forest_label": np.asarray(
                result.ood.isolation_forest_label,
                dtype=np.int64,
            ),
            "ood_anomaly_rank": np.asarray(result.ood.anomaly_rank, dtype=np.int64),
            "ood_top_1pct": np.asarray(result.ood.is_top_1pct_anomaly, dtype=bool),
            "ood_top_5pct": np.asarray(result.ood.is_top_5pct_anomaly, dtype=bool),
            "ood_top_10pct": np.asarray(result.ood.is_top_10pct_anomaly, dtype=bool),
        }
    )
    return arrays


def build_bundle(args: argparse.Namespace) -> int:
    """Train once in the canonical environment and package reference evidence."""
    output_dir = Path(args.output_dir).resolve()
    run_dir = output_dir / "model-run"
    artifact_dir = run_dir / "artifact"

    if output_dir.exists():
        raise FileExistsError(f"Output directory already exists: {output_dir}")
    output_dir.mkdir(parents=True)

    for path in (
        args.dataset,
        args.folds,
        args.feature_schema,
        args.model_config,
    ):
        if not Path(path).is_file():
            raise FileNotFoundError(f"Required model input is missing: {path}")

    result = ModelPipeline(
        project_root=Path.cwd(),
        dataset_path=args.dataset,
        fold_assignments_path=args.folds,
        feature_schema_path=args.feature_schema,
        model_config_path=args.model_config,
        output_dir=run_dir,
    ).run()

    if result.artifact_dir.resolve() != artifact_dir:
        raise RuntimeError("ModelPipeline returned an unexpected artifact directory.")

    service = ProductionInferenceService(artifact_dir)
    loaded = service.loaded_artifact
    if loaded.artifact_schema_version != "1.1":
        raise RuntimeError(
            "The Preview 6 diagnostic bundle must use artifact schema 1.1."
        )
    if loaded.calibration is None or loaded.conformal is None:
        raise RuntimeError("Production artifact is missing calibration or conformal data.")
    if loaded.ood is None or loaded.ood_model is None:
        raise RuntimeError("Production artifact is missing persisted OOD components.")

    dataset = pd.read_parquet(args.dataset)
    features = prepared_feature_values(artifact_dir, dataset)
    predictions = service.predict(dataset)
    arrays = prediction_arrays(predictions)

    reference_path = output_dir / "reference_predictions.npz"
    np.savez_compressed(reference_path, **arrays)

    provenance = json.loads((artifact_dir / "provenance.json").read_text(encoding="utf-8"))
    manifest = {
        "schema_version": 1,
        "purpose": "canonical_full_production_artifact_cross_platform_inference",
        "artifact_dir": "model-run/artifact",
        "artifact_schema_version": loaded.artifact_schema_version,
        "model_version": loaded.model_artifact.model_version,
        "model_family": loaded.model_artifact.model_family,
        "class_order": list(loaded.model_artifact.classes),
        "feature_count": len(loaded.model_artifact.feature_names),
        "dataset_sha256": sha256_file(args.dataset),
        "feature_schema_sha256": sha256_file(args.feature_schema),
        "prepared_feature_values_sha256": sha256_array(features),
        "artifact_files": artifact_file_hashes(artifact_dir),
        "artifact_manifest_sha256": sha256_file(artifact_dir / "artifact_manifest.json"),
        "reference_predictions_file": "reference_predictions.npz",
        "reference_predictions_sha256": sha256_file(reference_path),
        "reference_array_hashes": {
            name: {
                "shape": list(values.shape),
                "dtype": str(values.dtype),
                "sha256": sha256_array(values),
            }
            for name, values in sorted(arrays.items())
        },
        "training_environment": {
            "python": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "numpy": package_version("numpy"),
            "pandas": package_version("pandas"),
            "pyarrow": package_version("pyarrow"),
            "scikit_learn": package_version("scikit-learn"),
            "xgboost": xgb.__version__,
            "xgboost_build_info": xgb.build_info(),
            "provenance_runtime": provenance.get("runtime", {}),
            "provenance_dependencies": provenance.get("dependencies", {}),
        },
        "acceptance": {
            "sample_count": int(predictions.sample_count),
            "raw_probability_shape": list(predictions.raw_probabilities.shape),
            "calibrated_probability_shape": list(
                predictions.calibrated_probabilities.shape
            ),
            "calibration_status": predictions.calibration_status,
            "conformal_status": predictions.conformal_status,
            "ood_status": predictions.ood_status,
        },
        "numeric_tolerance": {
            "rtol": 0.0,
            "atol": NUMERIC_TOLERANCE,
            "source": "Existing frozen v0.2 OOF probability comparison tolerance.",
        },
    }
    write_json(output_dir / "bundle_manifest.json", manifest)

    print(
        json.dumps(
            {
                "status": "PASS",
                "artifact_dir": str(artifact_dir),
                "artifact_schema_version": loaded.artifact_schema_version,
                "model_version": loaded.model_artifact.model_version,
                "artifact_file_count": len(manifest["artifact_files"]),
                "artifact_manifest_sha256": manifest["artifact_manifest_sha256"],
                "reference_predictions_sha256": manifest[
                    "reference_predictions_sha256"
                ],
                "prepared_feature_values_sha256": manifest[
                    "prepared_feature_values_sha256"
                ],
                "sample_count": predictions.sample_count,
                "class_count": len(loaded.model_artifact.classes),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


def verify_bundle(args: argparse.Namespace) -> int:
    """Load the exact canonical artifact and compare all production outputs."""
    bundle_dir = Path(args.bundle_dir).resolve()
    manifest_path = bundle_dir / "bundle_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    artifact_dir = (bundle_dir / manifest["artifact_dir"]).resolve()

    if not artifact_dir.is_dir() or bundle_dir not in artifact_dir.parents:
        raise RuntimeError("Artifact directory is missing or escapes the bundle root.")

    if sha256_file(args.dataset) != manifest["dataset_sha256"]:
        raise RuntimeError("Verifier dataset SHA-256 differs from the canonical dataset.")
    if sha256_file(args.feature_schema) != manifest["feature_schema_sha256"]:
        raise RuntimeError("Verifier feature-schema SHA-256 differs from the canonical schema.")

    actual_file_hashes = artifact_file_hashes(artifact_dir)
    if actual_file_hashes != manifest["artifact_files"]:
        missing = sorted(set(manifest["artifact_files"]) - set(actual_file_hashes))
        extra = sorted(set(actual_file_hashes) - set(manifest["artifact_files"]))
        changed = sorted(
            name
            for name in set(actual_file_hashes) & set(manifest["artifact_files"])
            if actual_file_hashes[name] != manifest["artifact_files"][name]
        )
        raise RuntimeError(
            "Transferred artifact file manifest mismatch: "
            f"missing={missing}, extra={extra}, changed={changed}"
        )

    reference_path = bundle_dir / manifest["reference_predictions_file"]
    if sha256_file(reference_path) != manifest["reference_predictions_sha256"]:
        raise RuntimeError("Canonical reference-prediction file digest mismatch.")

    dataset = pd.read_parquet(args.dataset)
    features = prepared_feature_values(artifact_dir, dataset)
    feature_hash = sha256_array(features)
    if feature_hash != manifest["prepared_feature_values_sha256"]:
        raise RuntimeError(
            "Prepared feature values differ from the canonical training host."
        )

    service = ProductionInferenceService(artifact_dir)
    loaded = service.loaded_artifact
    if loaded.artifact_schema_version != manifest["artifact_schema_version"]:
        raise RuntimeError("Loaded artifact schema differs from the bundle manifest.")
    if loaded.model_artifact.model_version != manifest["model_version"]:
        raise RuntimeError("Loaded model version differs from the bundle manifest.")
    if list(loaded.model_artifact.classes) != manifest["class_order"]:
        raise RuntimeError("Loaded class order differs from the canonical artifact.")

    recorded_dependencies = loaded.provenance.dependencies
    for dependency in ("numpy", "xgboost", "scikit-learn"):
        recorded = recorded_dependencies.get(dependency)
        current = package_version(dependency)
        if recorded != current:
            raise RuntimeError(
                f"Required inference dependency differs for {dependency}: "
                f"artifact={recorded}, verifier={current}"
            )

    result = service.predict(dataset)
    actual_arrays = prediction_arrays(result)

    checks: dict[str, Any] = {}
    all_passed = True
    with np.load(reference_path, allow_pickle=False) as archive:
        expected_names = set(archive.files)
        actual_names = set(actual_arrays)
        if expected_names != actual_names:
            raise RuntimeError(
                "Prediction result fields differ: "
                f"missing={sorted(expected_names - actual_names)}, "
                f"extra={sorted(actual_names - expected_names)}"
            )

        for name in sorted(expected_names):
            expected = np.asarray(archive[name])
            actual = np.asarray(actual_arrays[name])
            if expected.shape != actual.shape:
                passed = False
                max_delta = None
                method = "shape_equal"
            elif name in NUMERIC_FIELDS:
                expected_float = expected.astype(np.float64)
                actual_float = actual.astype(np.float64)
                difference = np.abs(actual_float - expected_float)
                max_delta = float(difference.max()) if difference.size else 0.0
                passed = bool(
                    np.isfinite(actual_float).all()
                    and np.allclose(
                        actual_float,
                        expected_float,
                        rtol=0.0,
                        atol=NUMERIC_TOLERANCE,
                    )
                )
                method = f"allclose_atol_{NUMERIC_TOLERANCE:g}"
            else:
                passed = bool(np.array_equal(actual, expected))
                max_delta = None
                method = "array_equal"

            checks[name] = {
                "passed": passed,
                "method": method,
                "shape": list(actual.shape),
                "max_absolute_delta": max_delta,
                "actual_sha256": sha256_array(actual),
                "reference_sha256": sha256_array(expected),
            }
            all_passed = all_passed and passed

    report = {
        "schema_version": 1,
        "purpose": "cross_platform_full_production_artifact_inference_verification",
        "status": "PASS" if all_passed else "FAIL",
        "verifier": {
            "python": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "numpy": package_version("numpy"),
            "pandas": package_version("pandas"),
            "scikit_learn": package_version("scikit-learn"),
            "xgboost": xgb.__version__,
            "xgboost_build_info": xgb.build_info(),
        },
        "artifact": {
            "schema_version": loaded.artifact_schema_version,
            "model_version": loaded.model_artifact.model_version,
            "artifact_manifest_sha256": sha256_file(
                artifact_dir / "artifact_manifest.json"
            ),
            "file_count": len(actual_file_hashes),
            "prepared_feature_values_sha256": feature_hash,
        },
        "checks": checks,
        "failed_checks": [name for name, item in checks.items() if not item["passed"]],
    }
    write_json(args.report, report)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if all_passed else 1


def main() -> int:
    """Run one artifact build or verifier operation."""
    parser = argparse.ArgumentParser(
        description="Build and verify a canonical full production artifact."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("--output-dir", type=Path, default=Path("production-output"))
    build_parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    build_parser.add_argument("--folds", type=Path, default=DEFAULT_FOLDS)
    build_parser.add_argument("--feature-schema", type=Path, default=DEFAULT_FEATURE_SCHEMA)
    build_parser.add_argument("--model-config", type=Path, default=DEFAULT_MODEL_CONFIG)

    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("--bundle-dir", type=Path, required=True)
    verify_parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    verify_parser.add_argument("--feature-schema", type=Path, default=DEFAULT_FEATURE_SCHEMA)
    verify_parser.add_argument("--report", type=Path, default=Path("production-inference-report.json"))

    args = parser.parse_args()
    if args.command == "build":
        return build_bundle(args)
    return verify_bundle(args)


if __name__ == "__main__":
    raise SystemExit(main())
