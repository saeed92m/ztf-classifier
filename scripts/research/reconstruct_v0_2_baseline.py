"""Reconstruct the frozen v0.2 baseline artifact without promoting it.

This is a reproducibility audit of the already accepted v0.2 benchmark.
It does not use a new cohort, tune hyperparameters, alter the 42-feature
schema, change class order, or promote the artifact to production.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ztf_classifier.models.artifact import ModelArtifact
from ztf_classifier.models.artifact_io import ModelArtifactLoader, ModelArtifactWriter
from ztf_classifier.models.calibration import TemperatureScaler
from ztf_classifier.models.calibration_artifact import CalibrationArtifact
from ztf_classifier.models.classes import MODEL_CLASSES
from ztf_classifier.models.config import ModelConfig
from ztf_classifier.models.conformal import EmpiricalConformalPredictor
from ztf_classifier.models.conformal_artifact import ConformalArtifact
from ztf_classifier.models.ood_artifact import OODArtifact
from ztf_classifier.models.ood_production import OODProductionModel
from ztf_classifier.models.provenance import ModelProvenanceBuilder
from ztf_classifier.models.xgboost import XGBoostTrainingEngine

DATASET_PATH = Path("data/processed/benchmark_v0.2/features.parquet")
DATASET_MANIFEST_PATH = Path("data/processed/benchmark_v0.2/dataset_manifest.json")
REPRODUCIBILITY_MANIFEST_PATH = Path(
    "data/processed/benchmark_v0.2/reproducibility_manifest.json"
)
FEATURE_SCHEMA_PATH = Path("reports/tables/final_feature_set_v0.2.parquet")
MODEL_CONFIG_PATH = Path("reports/tables/final_model_config_v0.2.json")
OOF_PREDICTIONS_PATH = Path(
    "reports/tables/xgboost_baseline_v0.2_oof_predictions.parquet"
)

EXPECTED_DATASET_SHA256 = (
    "53bbe20bf18bbf955d80563200b06dcc20f9aab94edc5553259a54e1ff7e00f5"
)
EXPECTED_FEATURE_SCHEMA_SHA256 = (
    "fed07fc291070ecbdc7bbc597fad5aac6a3f4a1746feb12a9f4c2407108af329"
)
EXPECTED_MODEL_SHA256 = (
    "96bbbd4643d073be574b0bb359062a31219417b2d857ac00e64a8c3f47e21a6c"
)
EXPECTED_OBJECT_COUNT = 150
EXPECTED_FEATURE_COUNT = 42
EXPECTED_CLASS_COUNT = 15
EXPECTED_PER_CLASS_COUNT = 10
OOF_PROBABILITY_ATOL = 1e-10


class BaselineReconstructionError(RuntimeError):
    """Raised when the frozen baseline cannot be reconstructed safely."""


def sha256_file(path: Path) -> str:
    """Return a streaming SHA-256 digest."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_frozen_dataset_contract(
    dataset: pd.DataFrame,
    feature_schema: pd.DataFrame,
    dataset_manifest: dict[str, Any],
    reproducibility_manifest: dict[str, Any],
    *,
    dataset_sha256: str,
    feature_schema_sha256: str,
) -> list[str]:
    """Fail closed unless the frozen v0.2 dataset and schema match."""
    if dataset_sha256 != EXPECTED_DATASET_SHA256:
        raise BaselineReconstructionError("Frozen dataset SHA-256 mismatch.")
    if feature_schema_sha256 != EXPECTED_FEATURE_SCHEMA_SHA256:
        raise BaselineReconstructionError("Frozen feature schema SHA-256 mismatch.")

    if dataset_manifest.get("artifact_sha256") != dataset_sha256:
        raise BaselineReconstructionError(
            "Dataset manifest hash does not match the dataset file."
        )
    if dataset_manifest.get("dataset_version") != "benchmark_v0.2":
        raise BaselineReconstructionError("Unexpected frozen dataset version.")
    if dataset_manifest.get("object_count") != EXPECTED_OBJECT_COUNT:
        raise BaselineReconstructionError("Frozen dataset object count mismatch.")
    if dataset_manifest.get("feature_count") != EXPECTED_FEATURE_COUNT:
        raise BaselineReconstructionError("Frozen dataset feature count mismatch.")
    if dataset_manifest.get("class_count") != EXPECTED_CLASS_COUNT:
        raise BaselineReconstructionError("Frozen dataset class count mismatch.")

    manifest_schema = reproducibility_manifest.get("feature_schema", {})
    if manifest_schema.get("sha256") != feature_schema_sha256:
        raise BaselineReconstructionError(
            "Reproducibility manifest schema hash mismatch."
        )
    if reproducibility_manifest.get("dataset", {}).get("sha256") != dataset_sha256:
        raise BaselineReconstructionError(
            "Reproducibility manifest dataset hash mismatch."
        )

    required_schema_columns = {"feature_order", "feature"}
    if not required_schema_columns.issubset(feature_schema.columns):
        raise BaselineReconstructionError(
            "Frozen feature schema has an unexpected structure."
        )
    feature_names = (
        feature_schema.sort_values("feature_order")["feature"].astype(str).tolist()
    )
    if len(feature_names) != EXPECTED_FEATURE_COUNT:
        raise BaselineReconstructionError("Expected exactly 42 frozen features.")
    if len(set(feature_names)) != EXPECTED_FEATURE_COUNT:
        raise BaselineReconstructionError("Frozen feature schema has duplicate names.")
    if feature_names != dataset_manifest.get("feature_columns"):
        raise BaselineReconstructionError(
            "Feature order does not match the frozen dataset manifest."
        )
    missing_features = [name for name in feature_names if name not in dataset.columns]
    if missing_features:
        raise BaselineReconstructionError(
            f"Frozen dataset is missing features: {missing_features}"
        )

    if len(dataset) != EXPECTED_OBJECT_COUNT:
        raise BaselineReconstructionError("Expected exactly 150 benchmark objects.")
    if "oid" not in dataset or "class" not in dataset:
        raise BaselineReconstructionError("Frozen dataset requires oid and class columns.")
    if dataset["oid"].isna().any() or not dataset["oid"].is_unique:
        raise BaselineReconstructionError("Object IDs must be unique and non-empty.")
    if dataset["oid"].astype(str).tolist() != sorted(dataset["oid"].astype(str)):
        raise BaselineReconstructionError("Dataset is not in deterministic OID order.")

    class_counts = dataset["class"].astype(str).value_counts().to_dict()
    expected_class_counts = dataset_manifest.get("class_counts", {})
    if class_counts != expected_class_counts:
        raise BaselineReconstructionError(
            "Dataset class counts do not match the frozen manifest."
        )
    if tuple(sorted(class_counts)) != tuple(sorted(MODEL_CLASSES)):
        raise BaselineReconstructionError("Dataset taxonomy differs from MODEL_CLASSES.")
    if any(count != EXPECTED_PER_CLASS_COUNT for count in class_counts.values()):
        raise BaselineReconstructionError(
            "Frozen benchmark must contain exactly 10 objects per class."
        )

    return feature_names


def compare_oof_predictions(
    generated: pd.DataFrame,
    stored: pd.DataFrame,
    dataset: pd.DataFrame,
) -> dict[str, Any]:
    """Compare regenerated OOF predictions with the frozen reference table."""
    probability_columns = [f"proba_{name}" for name in MODEL_CLASSES]
    required = {
        "row_index",
        "true_class_index",
        "predicted_class_index",
        "fold",
        *probability_columns,
    }
    missing_generated = sorted(required.difference(generated.columns))
    missing_stored = sorted(required.difference(stored.columns))
    if missing_generated or missing_stored:
        raise BaselineReconstructionError(
            "OOF reference schema mismatch: "
            f"generated_missing={missing_generated}, stored_missing={missing_stored}"
        )

    generated = generated.copy()
    stored = stored.copy()
    alignment_key = "row_index"
    if "oid" in stored.columns:
        row_indices = generated["row_index"].to_numpy(dtype=int)
        generated["oid"] = dataset.iloc[row_indices]["oid"].astype(str).to_numpy()
        stored["oid"] = stored["oid"].astype(str)
        alignment_key = "oid"

    generated = generated.sort_values(alignment_key).reset_index(drop=True)
    stored = stored.sort_values(alignment_key).reset_index(drop=True)
    if len(generated) != EXPECTED_OBJECT_COUNT or len(stored) != EXPECTED_OBJECT_COUNT:
        raise BaselineReconstructionError("OOF reference must contain 150 predictions.")
    if alignment_key == "oid" and not np.array_equal(
        generated["oid"].to_numpy(), stored["oid"].to_numpy()
    ):
        raise BaselineReconstructionError(
            "Generated and stored OOF tables contain different object identifiers."
        )

    mismatches = {}
    for column in ("true_class_index", "predicted_class_index", "fold"):
        mismatch_mask = generated[column].to_numpy() != stored[column].to_numpy()
        mismatches[column] = int(mismatch_mask.sum())

    generated_probabilities = generated[probability_columns].to_numpy(dtype=np.float64)
    stored_probabilities = stored[probability_columns].to_numpy(dtype=np.float64)
    max_abs_difference = float(
        np.max(np.abs(generated_probabilities - stored_probabilities))
    )
    probabilities_match = bool(
        np.allclose(
            generated_probabilities,
            stored_probabilities,
            rtol=0.0,
            atol=OOF_PROBABILITY_ATOL,
        )
    )
    matches = probabilities_match and all(value == 0 for value in mismatches.values())

    mismatch_mask = np.zeros(len(generated), dtype=bool)
    for column in ("true_class_index", "predicted_class_index", "fold"):
        mismatch_mask |= generated[column].to_numpy() != stored[column].to_numpy()
    mismatch_mask |= np.any(
        np.abs(generated_probabilities - stored_probabilities) > OOF_PROBABILITY_ATOL,
        axis=1,
    )
    mismatch_samples = []
    for index in np.flatnonzero(mismatch_mask)[:10]:
        item = {
            "alignment_key": str(generated.iloc[index][alignment_key]),
            "generated_true_class_index": int(
                generated.iloc[index]["true_class_index"]
            ),
            "stored_true_class_index": int(stored.iloc[index]["true_class_index"]),
            "generated_predicted_class_index": int(
                generated.iloc[index]["predicted_class_index"]
            ),
            "stored_predicted_class_index": int(
                stored.iloc[index]["predicted_class_index"]
            ),
            "generated_fold": int(generated.iloc[index]["fold"]),
            "stored_fold": int(stored.iloc[index]["fold"]),
        }
        if alignment_key == "oid":
            item["true_class_label"] = str(
                dataset.loc[
                    dataset["oid"].astype(str) == item["alignment_key"], "class"
                ].iloc[0]
            )
        mismatch_samples.append(item)

    return {
        "matches": bool(matches),
        "sample_count": len(generated),
        "alignment_key": alignment_key,
        "probability_columns": probability_columns,
        "max_abs_probability_difference": max_abs_difference,
        "probabilities_match": probabilities_match,
        "mismatch_counts": mismatches,
        "mismatch_sample": mismatch_samples,
        "absolute_tolerance": OOF_PROBABILITY_ATOL,
        "reference_sha256": None,
    }

def reconstruct_baseline(output_root: Path, project_root: Path) -> dict[str, Any]:
    """Rebuild the frozen v0.2 model and its diagnostic artifacts."""
    dataset_path = project_root / DATASET_PATH
    dataset_manifest_path = project_root / DATASET_MANIFEST_PATH
    reproducibility_manifest_path = project_root / REPRODUCIBILITY_MANIFEST_PATH
    feature_schema_path = project_root / FEATURE_SCHEMA_PATH
    model_config_path = project_root / MODEL_CONFIG_PATH
    oof_path = project_root / OOF_PREDICTIONS_PATH

    required_paths = (
        dataset_path,
        dataset_manifest_path,
        reproducibility_manifest_path,
        feature_schema_path,
        model_config_path,
        oof_path,
    )
    missing_paths = [str(path) for path in required_paths if not path.is_file()]
    if missing_paths:
        raise FileNotFoundError(f"Frozen baseline inputs are missing: {missing_paths}")

    dataset_sha256 = sha256_file(dataset_path)
    feature_schema_sha256 = sha256_file(feature_schema_path)
    oof_sha256 = sha256_file(oof_path)

    dataset = pd.read_parquet(dataset_path)
    feature_schema = pd.read_parquet(feature_schema_path)
    dataset_manifest = json.loads(dataset_manifest_path.read_text(encoding="utf-8"))
    reproducibility_manifest = json.loads(
        reproducibility_manifest_path.read_text(encoding="utf-8")
    )
    config_payload = json.loads(model_config_path.read_text(encoding="utf-8"))

    feature_names = validate_frozen_dataset_contract(
        dataset,
        feature_schema,
        dataset_manifest,
        reproducibility_manifest,
        dataset_sha256=dataset_sha256,
        feature_schema_sha256=feature_schema_sha256,
    )

    config = ModelConfig()
    if config_payload.get("model_version") != config.version:
        raise BaselineReconstructionError("Frozen model version mismatch.")
    if config_payload.get("model_family") != config.family:
        raise BaselineReconstructionError("Frozen model family mismatch.")
    for key, value in {
        "objective": config.xgboost.objective,
        "num_classes": config.xgboost.num_class,
        "n_estimators": config.xgboost.n_estimators,
        "max_depth": config.xgboost.max_depth,
        "learning_rate": config.xgboost.learning_rate,
        "subsample": config.xgboost.subsample,
        "colsample_bytree": config.xgboost.colsample_bytree,
        "min_child_weight": config.xgboost.min_child_weight,
        "reg_alpha": config.xgboost.reg_alpha,
        "reg_lambda": config.xgboost.reg_lambda,
        "eval_metric": config.xgboost.eval_metric,
        "tree_method": config.xgboost.tree_method,
        "random_state": config.xgboost.random_state,
        "n_jobs": config.xgboost.n_jobs,
    }.items():
        if config_payload.get(key) != value:
            raise BaselineReconstructionError(
                f"Frozen model configuration mismatch for {key}."
            )

    engine = XGBoostTrainingEngine(
        config=config,
        feature_schema_path=feature_schema_path,
    )
    oof_result = engine.train_oof(dataset)
    stored_oof = pd.read_parquet(oof_path)
    oof_comparison = compare_oof_predictions(
        oof_result.predictions,
        stored_oof,
        dataset,
    )
    oof_comparison["reference_sha256"] = oof_sha256

    calibration_result = TemperatureScaler().fit(
        oof_result.probabilities,
        oof_result.true_indices,
    )
    calibration = CalibrationArtifact(
        method="temperature_scaling",
        temperature=float(calibration_result.temperature),
    )
    conformal_results = EmpiricalConformalPredictor().fit_all(
        calibration_result.calibrated_probabilities,
        oof_result.true_indices,
    )
    conformal = ConformalArtifact.from_results(conformal_results)

    features = engine.prepare_features(dataset)
    ood_model = OODProductionModel(config=config.ood).fit(
        features.to_numpy(dtype=np.float64)
    )
    if ood_model.reference_anomaly_scores is None:
        raise BaselineReconstructionError("OOD model did not retain reference scores.")
    ood = OODArtifact.from_config(
        config=config.ood,
        reference_anomaly_scores=ood_model.reference_anomaly_scores,
    )

    model = engine.fit_full(dataset)
    artifact = ModelArtifact(
        model=model,
        model_version=config.version,
        model_family=config.family,
        classes=MODEL_CLASSES,
        feature_schema_version="v0.2",
        feature_names=tuple(feature_names),
        configuration=config,
        dataset_sha256=dataset_sha256,
        feature_schema_sha256=feature_schema_sha256,
    )

    provenance = ModelProvenanceBuilder(project_root=project_root).build(
        artifact_version="1.1",
        model_version=config.version,
        model_family=config.family,
        dataset_version="benchmark_v0.2",
        dataset_path=dataset_path,
        feature_schema_version="v0.2",
        feature_schema_path=feature_schema_path,
        model_config_path=model_config_path,
        calibration_method=calibration.method,
        calibration_temperature=calibration.temperature,
        calibration_source_path=oof_path,
    )

    artifact_dir = output_root / "artifact"
    ModelArtifactWriter().write(
        artifact=artifact,
        output_dir=artifact_dir,
        feature_schema_path=feature_schema_path,
        calibration=calibration,
        provenance=provenance,
        conformal=conformal,
        ood=ood,
        ood_model=ood_model,
    )

    loaded = ModelArtifactLoader().load(artifact_dir)
    model_path = artifact_dir / "model.json"
    model_sha256 = sha256_file(model_path)
    model_hash_match = model_sha256 == EXPECTED_MODEL_SHA256

    smoke_features = engine.prepare_features(dataset).iloc[:5]
    raw_probabilities = loaded.model_artifact.model.predict_proba(smoke_features)
    calibrated_probabilities = TemperatureScaler().transform(
        raw_probabilities,
        loaded.calibration.temperature,
    )
    prediction_sets = loaded.conformal.predict_sets(
        calibrated_probabilities,
        alpha=0.10,
    )
    anomaly_scores = loaded.ood_model.anomaly_scores(
        smoke_features.to_numpy(dtype=np.float64)
    )
    anomaly_percentiles = loaded.ood.anomaly_percentile(anomaly_scores)

    inference_smoke = {
        "sample_count": len(smoke_features),
        "raw_probabilities_finite": bool(np.isfinite(raw_probabilities).all()),
        "raw_probability_sums_valid": bool(
            np.allclose(raw_probabilities.sum(axis=1), 1.0, rtol=0.0, atol=1e-6)
        ),
        "calibrated_probability_sums_valid": bool(
            np.allclose(
                calibrated_probabilities.sum(axis=1),
                1.0,
                rtol=0.0,
                atol=1e-12,
            )
        ),
        "conformal_set_sizes": prediction_sets.sum(axis=1).astype(int).tolist(),
        "ood_scores_finite": bool(np.isfinite(anomaly_scores).all()),
        "ood_percentiles_finite": bool(np.isfinite(anomaly_percentiles).all()),
    }

    manifest = json.loads(
        (artifact_dir / "artifact_manifest.json").read_text(encoding="utf-8")
    )
    report = {
        "schema_version": "baseline-v0.2-reconstruction-report-v1",
        "status": "RECONSTRUCTION_CANDIDATE",
        "production_eligible": False,
        "production_eligibility_reason": (
            "This artifact is a reconstruction candidate. It is not promoted to "
            "the canonical production path. Scientific gate and owner approval "
            "remain separate requirements."
        ),
        "baseline": {
            "model_version": config.version,
            "model_family": config.family,
            "dataset_version": "benchmark_v0.2",
            "object_count": len(dataset),
            "class_count": len(MODEL_CLASSES),
            "class_counts": dict(
                sorted(Counter(dataset["class"].astype(str)).items())
            ),
            "feature_count": len(feature_names),
            "class_order": list(MODEL_CLASSES),
        },
        "hashes": {
            "dataset_sha256": dataset_sha256,
            "dataset_expected_sha256": EXPECTED_DATASET_SHA256,
            "dataset_hash_match": dataset_sha256 == EXPECTED_DATASET_SHA256,
            "feature_schema_sha256": feature_schema_sha256,
            "feature_schema_expected_sha256": EXPECTED_FEATURE_SCHEMA_SHA256,
            "feature_schema_hash_match": (
                feature_schema_sha256 == EXPECTED_FEATURE_SCHEMA_SHA256
            ),
            "model_sha256": model_sha256,
            "model_expected_sha256": EXPECTED_MODEL_SHA256,
            "model_hash_match": model_hash_match,
            "oof_reference_sha256": oof_sha256,
        },
        "oof_reproduction": oof_comparison,
        "calibration": {
            "method": calibration.method,
            "temperature": calibration.temperature,
            "raw_log_loss": calibration_result.raw_log_loss,
            "calibrated_log_loss": calibration_result.calibrated_log_loss,
            "sample_count": calibration_result.sample_count,
            "source": "frozen v0.2 OOF predictions",
            "independent_calibration_cohort": False,
        },
        "conformal": {
            "method": conformal.method,
            "alphas": list(conformal.alphas),
            "thresholds": list(conformal.thresholds),
            "calibration_sample_count": conformal.calibration_sample_count,
            "source": "frozen v0.2 OOF predictions after temperature scaling",
            "independent_calibration_cohort": False,
        },
        "ood": {
            "method": ood.method,
            "reference_sample_count": len(ood.reference_anomaly_scores),
            "feature_count": ood.feature_count,
            "thresholds": list(ood.anomaly_thresholds),
            "independent_reference_cohort": False,
        },
        "artifact": {
            "path": str(artifact_dir.relative_to(project_root)),
            "artifact_schema_version": manifest["artifact_schema_version"],
            "artifact_hash": loaded.artifact_hash,
            "integrity_validated": True,
            "files": manifest["files"],
        },
        "inference_smoke": inference_smoke,
        "scientific_gate_status": "NOT_VERIFIED",
        "model_training_scope": "reconstruction of frozen v0.2 baseline only",
        "no_hyperparameter_tuning": True,
        "no_feature_or_class_order_changes": True,
        "no_canonical_artifact_overwrite": True,
        "limitations": [
            "The canonical production artifact path was not present in the inspected repository snapshot.",
            "The model hash must match the pinned historical model hash before this candidate can be considered an exact reconstruction.",
            "Calibration and conformal diagnostics use historical OOF predictions, not a separate calibration cohort.",
            "OOD reference scores are fitted on the frozen benchmark cohort and are not an independent anomaly validation.",
            "This artifact is not production-eligible and must not be used to claim independent scientific validation.",
        ],
    }

    output_root.mkdir(parents=True, exist_ok=True)
    report_path = output_root / "reconstruction_report.json"
    report_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("runs/model_baseline_v0.2_reconstruction_candidate"),
    )
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[2]
    output_root = (project_root / args.output_root).resolve()

    report = reconstruct_baseline(output_root, project_root)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
