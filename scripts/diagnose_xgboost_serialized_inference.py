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


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def tree_dump_signatures(booster: xgb.Booster) -> list[str]:
    """Return canonical JSON signatures for every tree in a booster."""
    return [
        json.dumps(json.loads(tree), sort_keys=True, separators=(",", ":"))
        for tree in booster.get_dump(dump_format="json")
    ]


def build_diagnostic_model(
    engine: XGBoostTrainingEngine,
    tree_method: str,
    diagnostic_overrides: dict[str, float | int] | None = None,
) -> xgb.XGBClassifier:
    """Build a diagnostic model without mutating the frozen production config.

    Overrides are restricted to sampling parameters. They exist only to isolate
    cross-platform RNG and sampling behavior; they do not change ModelConfig.
    """
    if tree_method not in {"hist", "exact"}:
        raise ValueError("Diagnostic tree_method must be hist or exact.")

    allowed_sampling_overrides = {"subsample", "colsample_bytree"}
    allowed_execution_overrides = {"n_jobs"}
    overrides = diagnostic_overrides or {}
    unknown = set(overrides) - (
        allowed_sampling_overrides | allowed_execution_overrides
    )
    if unknown:
        raise ValueError(
            "Unsupported diagnostic override(s): "
            + ", ".join(sorted(unknown))
        )
    for name, value in overrides.items():
        if name == "n_jobs":
            if isinstance(value, bool) or int(value) != value or int(value) < 1:
                raise ValueError("n_jobs must be a positive integer.")
        elif not 0.0 < float(value) <= 1.0:
            raise ValueError(f"{name} must be in the interval (0, 1].")

    model = engine._build_model()
    params = model.get_params()
    params["tree_method"] = tree_method
    params.update({
        name: int(value) if name == "n_jobs" else float(value)
        for name, value in overrides.items()
    })
    if params == model.get_params():
        return model
    return xgb.XGBClassifier(**params)


def export(
    output: Path,
    tree_method: str = "hist",
    repeat_training: bool = False,
    input_adapter: str = "dataframe",
    diagnostic_overrides: dict[str, float] | None = None,
) -> None:
    if tree_method not in {"hist", "exact"}:
        raise ValueError("Diagnostic tree_method must be hist or exact.")
    if input_adapter not in {"dataframe", "numpy"}:
        raise ValueError("Diagnostic input_adapter must be dataframe or numpy.")
    overrides = {
        name: int(value) if name == "n_jobs" else float(value)
        for name, value in (diagnostic_overrides or {}).items()
    }
    output.mkdir(parents=True, exist_ok=True)
    dataset = pd.read_parquet(DATASET)
    fold_frame = pd.read_parquet(FOLDS).sort_values("row_index")
    folds = fold_frame["fold"].to_numpy(dtype=int)
    engine = XGBoostTrainingEngine(feature_schema_path=SCHEMA)
    features = engine.prepare_features(dataset)
    feature_values = features.to_numpy(dtype=np.float64)
    targets, classes = engine.prepare_target(dataset)
    if input_adapter == "numpy":
        training_values: pd.DataFrame | np.ndarray = feature_values
    else:
        training_values = features

    if tuple(classes) != tuple(MODEL_CLASSES):
        raise RuntimeError("The loaded class order differs from the frozen class order.")
    if len(features) != len(folds) or len(targets) != len(folds):
        raise RuntimeError("Dataset, target, and fold row counts do not match.")

    probe_model = build_diagnostic_model(engine, tree_method, overrides)
    effective_params = probe_model.get_params()
    sampling_parameter_names = (
        "subsample",
        "colsample_bytree",
        "colsample_bylevel",
        "colsample_bynode",
    )

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "purpose": "diagnostic_only_cross_platform_training",
        "diagnostic_tree_method": tree_method,
        "diagnostic_overrides": overrides,
        "effective_xgboost_sampling_parameters": {
            name: effective_params.get(name)
            for name in sampling_parameter_names
        },
        "effective_xgboost_execution_parameters": {
            "n_jobs": effective_params.get("n_jobs")
        },
        "input_adapter": input_adapter,
        "repeat_training": repeat_training,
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
        model = build_diagnostic_model(engine, tree_method, overrides)
        train_features = (
            training_values.iloc[train_idx]
            if isinstance(training_values, pd.DataFrame)
            else training_values[train_idx]
        )
        model.fit(train_features, targets[train_idx])

        booster_path = output / f"fold-{fold}.json"
        matrix_path = output / f"fold-{fold}-validation.npz"
        model.get_booster().save_model(booster_path)

        validation = (
            training_values.iloc[valid_idx]
            if isinstance(training_values, pd.DataFrame)
            else training_values[valid_idx]
        )
        matrix = xgb.DMatrix(
            validation,
            feature_names=(
                list(features.columns)
                if input_adapter == "dataframe"
                else None
            ),
        )
        booster_probabilities = model.get_booster().predict(matrix)
        sklearn_probabilities = model.predict_proba(validation)
        tree_signatures = tree_dump_signatures(model.get_booster())
        repeat_evidence: dict[str, Any] | None = None

        if repeat_training:
            repeated_model = build_diagnostic_model(engine, tree_method, overrides)
            repeated_model.fit(train_features, targets[train_idx])
            repeated_path = output / f"fold-{fold}-repeat.json"
            repeated_model.get_booster().save_model(repeated_path)
            repeated_probabilities = repeated_model.get_booster().predict(
                matrix
            ).astype(np.float64)
            repeated_tree_signatures = tree_dump_signatures(
                repeated_model.get_booster()
            )
            repeat_delta = np.abs(
                repeated_probabilities
                - booster_probabilities.astype(np.float64)
            )
            repeat_evidence = {
                "model_file": repeated_path.name,
                "model_sha256": sha256(repeated_path),
                "model_hash_identical": (
                    sha256(repeated_path) == sha256(booster_path)
                ),
                "tree_dump_sha256": sha256_bytes(
                    json.dumps(
                        tree_signatures,
                        separators=(",", ":"),
                    ).encode("utf-8")
                ),
                "repeat_tree_dump_sha256": sha256_bytes(
                    json.dumps(
                        repeated_tree_signatures,
                        separators=(",", ":"),
                    ).encode("utf-8")
                ),
                "different_tree_count": sum(
                    left != right
                    for left, right in zip(
                        tree_signatures,
                        repeated_tree_signatures,
                    )
                ) + abs(
                    len(tree_signatures) - len(repeated_tree_signatures)
                ),
                "max_absolute_probability_delta": float(
                    repeat_delta.max()
                ),
                "label_mismatch_rows": (
                    valid_idx[
                        np.argmax(repeated_probabilities, axis=1)
                        != np.argmax(booster_probabilities, axis=1)
                    ].astype(int).tolist()
                ),
            }

        np.savez_compressed(
            matrix_path,
            features=(
                validation.to_numpy(dtype=np.float64)
                if isinstance(validation, pd.DataFrame)
                else validation.astype(np.float64, copy=False)
            ),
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
            "tree_count": len(tree_signatures),
            "tree_dump_sha256": sha256_bytes(
                json.dumps(
                    tree_signatures,
                    separators=(",", ":"),
                ).encode("utf-8")
            ),
            "repeat_training": repeat_evidence,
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
            feature_names=(
                manifest["feature_names"]
                if manifest.get("input_adapter", "dataframe") == "dataframe"
                else None
            ),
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


def compare_training(
    reference_artifact: Path,
    candidate_artifact: Path,
    report_path: Path,
) -> None:
    """Compare independently trained models on identical validation values.

    Both boosters are scored inside the same process. This removes inference
    platform differences from the model-to-model comparison.
    """
    reference_manifest = json.loads(
        (reference_artifact / "manifest.json").read_text()
    )
    candidate_manifest = json.loads(
        (candidate_artifact / "manifest.json").read_text()
    )
    invariant_keys = (
        "schema_version",
        "xgboost_version",
        "dataset_sha256",
        "feature_schema_sha256",
        "fold_assignments_sha256",
        "fold_vector_sha256",
        "prepared_feature_frame_sha256",
        "prepared_feature_values_sha256",
        "target_vector_sha256",
        "model_config",
        "diagnostic_overrides",
        "effective_xgboost_sampling_parameters",
        "effective_xgboost_execution_parameters",
        "input_adapter",
        "feature_names",
        "class_order",
        "diagnostic_tree_method",
    )
    for key in invariant_keys:
        if reference_manifest.get(key) != candidate_manifest.get(key):
            raise RuntimeError(
                f"Training artifacts are not comparable: {key} differs."
            )
    if set(reference_manifest["folds"]) != set(candidate_manifest["folds"]):
        raise RuntimeError("Training artifacts contain different fold IDs.")

    results: dict[str, Any] = {
        "schema_version": 1,
        "purpose": "same_runtime_comparison_of_independently_trained_models",
        "comparison_runtime": platform.platform(),
        "python": sys.version,
        "xgboost_version": xgb.__version__,
        "xgboost_build_info": xgb.build_info(),
        "reference_training_platform": reference_manifest["platform"],
        "candidate_training_platform": candidate_manifest["platform"],
        "tree_method": reference_manifest["diagnostic_tree_method"],
        "invariant_inputs": {
            key: reference_manifest[key]
            for key in invariant_keys
        },
        "folds": {},
    }
    total_different_trees = 0
    total_trees = 0
    total_label_mismatches = 0
    overall_max_delta = 0.0

    for fold in sorted(reference_manifest["folds"], key=int):
        ref_entry = reference_manifest["folds"][fold]
        cand_entry = candidate_manifest["folds"][fold]
        ref_model_path = reference_artifact / ref_entry["model_file"]
        cand_model_path = candidate_artifact / cand_entry["model_file"]
        ref_matrix_path = reference_artifact / ref_entry["validation_file"]
        cand_matrix_path = candidate_artifact / cand_entry["validation_file"]

        if sha256(ref_model_path) != ref_entry["model_sha256"]:
            raise RuntimeError(f"Reference model digest mismatch in fold {fold}.")
        if sha256(cand_model_path) != cand_entry["model_sha256"]:
            raise RuntimeError(f"Candidate model digest mismatch in fold {fold}.")
        if sha256(ref_matrix_path) != ref_entry["validation_sha256"]:
            raise RuntimeError(
                f"Reference validation digest mismatch in fold {fold}."
            )
        if sha256(cand_matrix_path) != cand_entry["validation_sha256"]:
            raise RuntimeError(
                f"Candidate validation digest mismatch in fold {fold}."
            )

        with np.load(ref_matrix_path) as data:
            ref_features = data["features"]
            ref_rows = data["row_indices"]
        with np.load(cand_matrix_path) as data:
            cand_features = data["features"]
            cand_rows = data["row_indices"]

        if not np.array_equal(ref_rows, cand_rows):
            raise RuntimeError(f"Validation row indices differ in fold {fold}.")
        if not np.array_equal(ref_features, cand_features, equal_nan=True):
            raise RuntimeError(
                f"Validation feature values differ in fold {fold}."
            )
        if ref_features.shape != (
            ref_entry["validation_rows"],
            ref_entry["feature_count"],
        ):
            raise RuntimeError(f"Reference validation shape mismatch in fold {fold}.")
        if ref_features.shape != cand_features.shape:
            raise RuntimeError(f"Validation matrix shapes differ in fold {fold}.")

        matrix = xgb.DMatrix(
            ref_features,
            feature_names=(
                reference_manifest["feature_names"]
                if reference_manifest["input_adapter"] == "dataframe"
                else None
            ),
        )
        ref_booster = xgb.Booster()
        ref_booster.load_model(ref_model_path)
        cand_booster = xgb.Booster()
        cand_booster.load_model(cand_model_path)
        ref_probabilities = ref_booster.predict(matrix).astype(np.float64)
        cand_probabilities = cand_booster.predict(matrix).astype(np.float64)

        if (
            ref_probabilities.shape != cand_probabilities.shape
            or not np.isfinite(ref_probabilities).all()
            or not np.isfinite(cand_probabilities).all()
        ):
            raise RuntimeError(
                f"Invalid or incompatible predictions in fold {fold}."
            )

        delta = np.abs(ref_probabilities - cand_probabilities)
        label_mismatch_rows = ref_rows[
            np.argmax(ref_probabilities, axis=1)
            != np.argmax(cand_probabilities, axis=1)
        ].astype(int).tolist()

        ref_trees = tree_dump_signatures(ref_booster)
        cand_trees = tree_dump_signatures(cand_booster)
        different_tree_count = sum(
            left != right
            for left, right in zip(ref_trees, cand_trees)
        ) + abs(len(ref_trees) - len(cand_trees))
        total_different_trees += different_tree_count
        total_trees += max(len(ref_trees), len(cand_trees))
        total_label_mismatches += len(label_mismatch_rows)
        overall_max_delta = max(overall_max_delta, float(delta.max()))

        results["folds"][fold] = {
            "validation_rows": int(len(ref_rows)),
            "validation_feature_sha256": sha256_bytes(
                np.ascontiguousarray(ref_features).tobytes()
            ),
            "same_validation_values": True,
            "reference_model_sha256": ref_entry["model_sha256"],
            "candidate_model_sha256": cand_entry["model_sha256"],
            "model_file_hash_identical": (
                ref_entry["model_sha256"] == cand_entry["model_sha256"]
            ),
            "reference_tree_count": len(ref_trees),
            "candidate_tree_count": len(cand_trees),
            "reference_tree_dump_sha256": sha256_bytes(
                json.dumps(ref_trees, separators=(",", ":")).encode("utf-8")
            ),
            "candidate_tree_dump_sha256": sha256_bytes(
                json.dumps(cand_trees, separators=(",", ":")).encode("utf-8")
            ),
            "different_tree_count": different_tree_count,
            "max_absolute_probability_delta": float(delta.max()),
            "mean_absolute_probability_delta": float(delta.mean()),
            "label_mismatch_rows": label_mismatch_rows,
        }

    results["summary"] = {
        "fold_count": len(results["folds"]),
        "total_trees_compared": total_trees,
        "total_different_trees": total_different_trees,
        "tree_difference_fraction": (
            total_different_trees / total_trees if total_trees else 0.0
        ),
        "total_label_mismatch_rows": total_label_mismatches,
        "max_absolute_probability_delta": overall_max_delta,
    }
    write_json(report_path, results)
    print(json.dumps(results, indent=2, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode",
        choices=("export", "verify", "compare"),
    )
    parser.add_argument(
        "--tree-method",
        choices=("hist", "exact"),
        default="hist",
        help="Diagnostic training method; production baseline remains hist.",
    )
    parser.add_argument("--output", type=Path, default=Path("xgb-transfer"))
    parser.add_argument("--artifact", type=Path, default=Path("xgb-transfer"))
    parser.add_argument(
        "--reference-artifact",
        type=Path,
        default=Path("xgb-reference"),
    )
    parser.add_argument(
        "--candidate-artifact",
        type=Path,
        default=Path("xgb-candidate"),
    )
    parser.add_argument(
        "--input-adapter",
        choices=("dataframe", "numpy"),
        default="dataframe",
        help="Input type passed to XGBoost.fit; used to isolate the pandas adapter.",
    )
    parser.add_argument(
        "--repeat-training",
        action="store_true",
        help="Repeat every fold fit on the same host to measure within-host determinism.",
    )
    parser.add_argument(
        "--override-subsample",
        type=float,
        help="Diagnostic-only override for row sampling; does not change ModelConfig.",
    )
    parser.add_argument(
        "--override-colsample-bytree",
        type=float,
        help="Diagnostic-only override for tree-level feature sampling.",
    )
    parser.add_argument(
        "--override-n-jobs",
        type=int,
        help="Diagnostic-only positive thread-count override; does not change ModelConfig.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("xgb-inference-report.json"),
    )
    args = parser.parse_args()

    if args.mode == "export":
        export(
            args.output,
            tree_method=args.tree_method,
            repeat_training=args.repeat_training,
            input_adapter=args.input_adapter,
            diagnostic_overrides={
                name: value
                for name, value in {
                    "subsample": args.override_subsample,
                    "colsample_bytree": args.override_colsample_bytree,
                    "n_jobs": args.override_n_jobs,
                }.items()
                if value is not None
            },
        )
    elif args.mode == "verify":
        verify(args.artifact, args.report)
    else:
        compare_training(
            args.reference_artifact,
            args.candidate_artifact,
            args.report,
        )


if __name__ == "__main__":
    main()
