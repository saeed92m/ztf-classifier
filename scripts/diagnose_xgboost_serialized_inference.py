"""Cross-platform diagnostic for inference from one serialized XGBoost model.

This diagnostic does not retrain models on the verification platforms and does not
change the frozen v0.2.0 training configuration or acceptance criteria.
"""

from __future__ import annotations

import argparse
import hashlib
from dataclasses import asdict
import json
import platform
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import xgboost as xgb

from ztf_classifier.models.classes import MODEL_CLASSES
from ztf_classifier.models.config import ModelConfig
from ztf_classifier.models.xgboost import XGBoostTrainingEngine

DATASET = Path("data/processed/features_v0.2.parquet")
SCHEMA = Path("reports/tables/final_feature_set_v0.2.parquet")
FOLDS = Path("reports/tables/stratified_cv_fold_assignments_v0.1.parquet")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def export(output: Path, tree_method: str = "hist") -> None:
    if tree_method not in {"hist", "exact"}:
        raise ValueError("Diagnostic tree_method must be hist or exact.")
    output.mkdir(parents=True, exist_ok=True)
    dataset = pd.read_parquet(DATASET)
    fold_frame = pd.read_parquet(FOLDS).sort_values("row_index")
    folds = fold_frame["fold"].to_numpy(dtype=int)
    engine = XGBoostTrainingEngine(feature_schema_path=SCHEMA)
    features = engine.prepare_features(dataset)
    targets, classes = engine.prepare_target(dataset)

    if tuple(classes) != tuple(MODEL_CLASSES):
        raise RuntimeError("The loaded class order differs from the frozen class order.")
    if len(features) != len(folds) or len(targets) != len(folds):
        raise RuntimeError("Dataset, target, and fold row counts do not match.")

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "purpose": "diagnostic_only_serialized_model_inference",
        "diagnostic_tree_method": tree_method,
        "python": sys.version,
        "platform": platform.platform(),
        "xgboost_version": xgb.__version__,
        "xgboost_build_info": xgb.build_info(),
        "dataset_sha256": sha256(DATASET),
        "feature_schema_sha256": sha256(SCHEMA),
        "fold_assignments_sha256": sha256(FOLDS),
        "fold_vector_sha256": hashlib.sha256(
            folds.astype(np.int64).tobytes()
        ).hexdigest(),
        "prepared_feature_frame_sha256": hashlib.sha256(
            pd.util.hash_pandas_object(features, index=True).to_numpy().tobytes()
        ).hexdigest(),
        "prepared_feature_values_sha256": hashlib.sha256(
            features.to_numpy(dtype=np.float64).tobytes()
        ).hexdigest(),
        "target_vector_sha256": hashlib.sha256(
            targets.astype(np.int64).tobytes()
        ).hexdigest(),
        "model_config": asdict(ModelConfig()),
        "feature_names": list(features.columns),
        "class_order": list(classes),
        "folds": {},
    }

    for fold in sorted(np.unique(folds)):
        train_idx = np.flatnonzero(folds != fold)
        valid_idx = np.flatnonzero(folds == fold)
        model = engine._build_model()
        if tree_method != "hist":
            diagnostic_params = model.get_params()
            diagnostic_params["tree_method"] = tree_method
            model = xgb.XGBClassifier(**diagnostic_params)
        model.fit(features.iloc[train_idx], targets[train_idx])

        booster_path = output / f"fold-{fold}.json"
        matrix_path = output / f"fold-{fold}-validation.npz"
        model.get_booster().save_model(booster_path)

        validation = features.iloc[valid_idx]
        matrix = xgb.DMatrix(
            validation,
            feature_names=list(features.columns),
        )
        booster_probabilities = model.get_booster().predict(matrix)
        sklearn_probabilities = model.predict_proba(validation)

        np.savez_compressed(
            matrix_path,
            features=validation.to_numpy(dtype=np.float64),
            row_indices=valid_idx.astype(np.int64),
            booster_probabilities=booster_probabilities.astype(np.float64),
            sklearn_probabilities=sklearn_probabilities.astype(np.float64),
        )

        if not np.allclose(
            booster_probabilities,
            sklearn_probabilities,
            rtol=0.0,
            atol=1e-7,
        ):
            raise RuntimeError(
                f"Linux Booster and sklearn predictions differ in fold {fold}."
            )

        manifest["folds"][str(int(fold))] = {
            "model_file": booster_path.name,
            "model_sha256": sha256(booster_path),
            "validation_file": matrix_path.name,
            "validation_sha256": sha256(matrix_path),
            "validation_rows": int(len(valid_idx)),
            "feature_count": int(features.shape[1]),
        }

    write_json(output / "manifest.json", manifest)
    print(json.dumps(manifest, indent=2, sort_keys=True))


def verify(artifact: Path, report_path: Path) -> None:
    manifest_path = artifact / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if manifest["schema_version"] != 1:
        raise RuntimeError("Unsupported diagnostic manifest version.")
    if manifest["xgboost_version"] != xgb.__version__:
        raise RuntimeError(
            "XGBoost version mismatch: "
            f"export={manifest['xgboost_version']} verify={xgb.__version__}"
        )

    results: dict[str, Any] = {
        "schema_version": 1,
        "verification_platform": platform.platform(),
        "python": sys.version,
        "xgboost_version": xgb.__version__,
        "xgboost_build_info": xgb.build_info(),
        "export_platform": manifest["platform"],
        "folds": {},
    }

    for fold, entry in manifest["folds"].items():
        model_path = artifact / entry["model_file"]
        matrix_path = artifact / entry["validation_file"]
        if sha256(model_path) != entry["model_sha256"]:
            raise RuntimeError(f"Model digest mismatch for fold {fold}.")
        if sha256(matrix_path) != entry["validation_sha256"]:
            raise RuntimeError(f"Validation matrix digest mismatch for fold {fold}.")

        with np.load(matrix_path) as data:
            features = data["features"]
            expected = data["booster_probabilities"].astype(np.float64)
            row_indices = data["row_indices"]

        if features.shape != (
            entry["validation_rows"],
            entry["feature_count"],
        ):
            raise RuntimeError(f"Feature matrix shape mismatch for fold {fold}.")

        booster = xgb.Booster()
        booster.load_model(model_path)
        matrix = xgb.DMatrix(
            features,
            feature_names=manifest["feature_names"],
        )
        actual = booster.predict(matrix).astype(np.float64)
        delta = np.abs(actual - expected)

        if not np.isfinite(actual).all():
            raise RuntimeError(f"Non-finite predictions for fold {fold}.")
        if actual.ndim != 2 or actual.shape != expected.shape:
            raise RuntimeError(f"Prediction shape mismatch for fold {fold}.")

        results["folds"][fold] = {
            "rows": int(len(row_indices)),
            "model_sha256": entry["model_sha256"],
            "validation_sha256": entry["validation_sha256"],
            "expected_probability_sha256": hashlib.sha256(
                expected.tobytes()
            ).hexdigest(),
            "actual_probability_sha256": hashlib.sha256(
                actual.tobytes()
            ).hexdigest(),
            "max_absolute_probability_delta": float(delta.max()),
            "mean_absolute_probability_delta": float(delta.mean()),
            "cells_over_1e-7": int((delta > 1e-7).sum()),
            "label_mismatch_rows": (
                row_indices[
                    np.argmax(actual, axis=1) != np.argmax(expected, axis=1)
                ].astype(int).tolist()
            ),
        }

    write_json(report_path, results)
    print(json.dumps(results, indent=2, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("export", "verify"))
    parser.add_argument(
        "--tree-method",
        choices=("hist", "exact"),
        default="hist",
        help="Diagnostic training method; production baseline remains hist.",
    )
    parser.add_argument("--output", type=Path, default=Path("xgb-transfer"))
    parser.add_argument("--artifact", type=Path, default=Path("xgb-transfer"))
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("xgb-inference-report.json"),
    )
    args = parser.parse_args()

    if args.mode == "export":
        export(args.output, tree_method=args.tree_method)
    else:
        verify(args.artifact, args.report)


if __name__ == "__main__":
    main()
