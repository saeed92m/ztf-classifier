#!/usr/bin/env python3
"""Exploratory XGBoost/LightGBM comparison on the frozen ALeRCE reference labels.

This is not a DR24-native model, independent ground-truth evaluation, or release
artifact. It deliberately saves no model and never changes the v0.2.0 baseline.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    log_loss,
)
from sklearn.model_selection import RepeatedStratifiedKFold
from xgboost import XGBClassifier

SEED = 20261201
N_SPLITS = 5
N_REPEATS = 5


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def package_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def current_revision() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def load_benchmark(
    project_root: Path,
) -> tuple[pd.DataFrame, list[str], list[str], dict[str, Any]]:
    dataset_path = project_root / "data/processed/benchmark_v0.2/features.parquet"
    manifest_path = project_root / "data/processed/benchmark_v0.2/dataset_manifest.json"
    config_path = project_root / "configs/datasets/benchmark_v0.2.json"
    reproduction_path = (
        project_root / "data/processed/benchmark_v0.2/reproducibility_manifest.json"
    )

    for path in (dataset_path, manifest_path, config_path, reproduction_path):
        if not path.is_file():
            raise FileNotFoundError(f"Required benchmark file is missing: {path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    config = json.loads(config_path.read_text(encoding="utf-8"))
    reproduction = json.loads(reproduction_path.read_text(encoding="utf-8"))

    actual_dataset_hash = sha256_file(dataset_path)
    expected_dataset_hash = manifest.get("artifact_sha256")
    if actual_dataset_hash != expected_dataset_hash:
        raise ValueError(
            "Benchmark feature-file SHA-256 mismatch: "
            f"expected {expected_dataset_hash}, got {actual_dataset_hash}"
        )

    frame = pd.read_parquet(dataset_path)
    feature_columns = list(manifest.get("feature_columns", []))
    class_order = list(config.get("classes", []))

    if len(frame) != int(manifest.get("object_count", -1)):
        raise ValueError("Benchmark row count does not match its manifest.")
    if len(feature_columns) != int(manifest.get("feature_count", -1)):
        raise ValueError("Feature count does not match its manifest.")
    if len(feature_columns) != 42 or len(class_order) != 15:
        raise ValueError("Frozen v0.2.0 feature/class contract has changed.")
    if frame["oid"].isna().any() or frame["oid"].duplicated().any():
        raise ValueError("Benchmark OIDs must be non-empty and unique.")
    if frame["class"].isna().any():
        raise ValueError("Benchmark labels contain missing values.")
    if set(frame["class"].astype(str)) != set(class_order):
        raise ValueError("Benchmark labels do not match the frozen class order.")

    observed_counts = {
        str(key): int(value)
        for key, value in frame["class"].value_counts().to_dict().items()
    }
    expected_counts = {
        str(key): int(value) for key, value in manifest["class_counts"].items()
    }
    if observed_counts != expected_counts:
        raise ValueError("Observed class counts do not match the dataset manifest.")

    missing_columns = [name for name in feature_columns if name not in frame.columns]
    if missing_columns:
        raise ValueError(f"Missing feature columns: {missing_columns}")

    features = frame[feature_columns].apply(pd.to_numeric, errors="raise")
    matrix = features.to_numpy(dtype=float)
    if np.isinf(matrix).any():
        raise ValueError("Infinite feature values are not allowed.")
    frame = frame.copy()
    frame.loc[:, feature_columns] = features

    label_probability = pd.to_numeric(frame["label_probability"], errors="coerce")
    label_probability_summary = None
    if label_probability.notna().any():
        label_probability_summary = {
            "min": float(label_probability.min()),
            "median": float(label_probability.median()),
            "max": float(label_probability.max()),
            "missing": int(label_probability.isna().sum()),
        }

    source_summary = {
        "label_source_counts": {
            str(key): int(value)
            for key, value in frame["label_source"].value_counts(dropna=False).items()
        },
        "label_type_counts": {
            str(key): int(value)
            for key, value in frame["label_type"].value_counts(dropna=False).items()
        },
        "classifier_version_counts": {
            str(key): int(value)
            for key, value in frame["classifier_version"]
            .value_counts(dropna=False)
            .items()
        },
        "label_probability": label_probability_summary,
        "feature_missing_values": int(features.isna().sum().sum()),
        "feature_missing_by_column": {
            str(key): int(value)
            for key, value in features.isna().sum().items()
            if int(value) > 0
        },
        "raw_cache_directory_present": (project_root / "data/raw/alerce").exists(),
        "input_manifest_file_present": (
            project_root / "data/processed/benchmark_v0.2/input_manifest.json"
        ).is_file(),
        "historical_reproduction_network_access": reproduction.get(
            "configuration", {}
        ).get("network_access"),
    }

    metadata = {
        "dataset_path": str(dataset_path.relative_to(project_root)),
        "dataset_sha256": actual_dataset_hash,
        "dataset_manifest_sha256": sha256_file(manifest_path),
        "config_sha256": sha256_file(config_path),
        "reproducibility_manifest_sha256": sha256_file(reproduction_path),
        "feature_order_sha256": sha256_text("\n".join(feature_columns)),
        "input_manifest_sha256_declared": manifest.get("input_manifest_sha256"),
        "feature_schema_version": manifest.get("feature_schema_version"),
        "dataset_version": manifest.get("dataset_version"),
        "object_count": int(len(frame)),
        "class_count": int(len(class_order)),
        "class_counts": observed_counts,
        "class_order": class_order,
        "feature_count": len(feature_columns),
        "label_semantics": (
            "ALeRCE classifier reference labels; not independent astrophysical ground truth"
        ),
        "source_summary": source_summary,
    }
    return frame, feature_columns, class_order, metadata


def build_estimators(n_classes: int, seed: int) -> dict[str, Any]:
    return {
        "uniform_chance": DummyClassifier(strategy="uniform", random_state=seed),
        "xgboost": XGBClassifier(
            objective="multi:softprob",
            num_class=n_classes,
            eval_metric="mlogloss",
            n_estimators=100,
            max_depth=2,
            learning_rate=0.03,
            min_child_weight=2,
            subsample=0.8,
            colsample_bytree=0.8,
            reg_lambda=2.0,
            tree_method="hist",
            n_jobs=1,
            random_state=seed,
            verbosity=0,
        ),
        "lightgbm": LGBMClassifier(
            objective="multiclass",
            num_class=n_classes,
            n_estimators=100,
            max_depth=3,
            num_leaves=7,
            min_child_samples=5,
            learning_rate=0.03,
            subsample=0.8,
            subsample_freq=1,
            colsample_bytree=0.8,
            reg_lambda=2.0,
            n_jobs=1,
            random_state=seed,
            verbosity=-1,
        ),
    }


def score_fold(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    n_classes: int,
    predictions: np.ndarray | None = None,
) -> dict[str, float]:
    expected_shape = (len(y_true), n_classes)
    if probabilities.shape != expected_shape:
        raise ValueError(
            f"Probability matrix shape {probabilities.shape} != {expected_shape}"
        )
    if not np.isfinite(probabilities).all():
        raise ValueError("Model returned non-finite probabilities.")
    if not np.allclose(probabilities.sum(axis=1), 1.0, atol=1e-6):
        raise ValueError("Model probabilities do not sum to one.")

    if predictions is None:
        predictions = probabilities.argmax(axis=1)
    else:
        predictions = np.asarray(predictions, dtype=int)
        if predictions.shape != y_true.shape:
            raise ValueError("Prediction vector shape does not match labels.")
        if ((predictions < 0) | (predictions >= n_classes)).any():
            raise ValueError("Predictions contain an unknown class index.")
    one_hot = np.eye(n_classes, dtype=float)[y_true]
    return {
        "accuracy": float(accuracy_score(y_true, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, predictions)),
        "macro_f1": float(
            f1_score(
                y_true,
                predictions,
                labels=np.arange(n_classes),
                average="macro",
                zero_division=0,
            )
        ),
        "weighted_f1": float(
            f1_score(y_true, predictions, average="weighted", zero_division=0)
        ),
        "log_loss": float(log_loss(y_true, probabilities, labels=np.arange(n_classes))),
        "multiclass_brier": float(
            np.mean(np.sum((probabilities - one_hot) ** 2, axis=1))
        ),
    }


def evaluate_models(
    frame: pd.DataFrame,
    feature_columns: list[str],
    class_order: list[str],
) -> tuple[dict[str, Any], pd.DataFrame]:
    class_to_index = {name: index for index, name in enumerate(class_order)}
    y = frame["class"].astype(str).map(class_to_index).to_numpy(dtype=int)
    X = frame[feature_columns].astype(float)
    splitter = RepeatedStratifiedKFold(
        n_splits=N_SPLITS,
        n_repeats=N_REPEATS,
        random_state=SEED,
    )

    results: dict[str, Any] = {}
    fold_rows: list[dict[str, Any]] = []
    n_classes = len(class_order)

    for model_name in ("uniform_chance", "xgboost", "lightgbm"):
        confusion = np.zeros((n_classes, n_classes), dtype=int)
        for split_index, (train_index, test_index) in enumerate(splitter.split(X, y)):
            repeat_index = split_index // N_SPLITS
            fold_index = split_index % N_SPLITS
            estimator = build_estimators(n_classes, SEED + split_index)[model_name]
            estimator.fit(X.iloc[train_index], y[train_index])
            probabilities = estimator.predict_proba(X.iloc[test_index])
            predictions = estimator.predict(X.iloc[test_index]).astype(int)
            if model_name != "uniform_chance" and not np.array_equal(
                predictions, probabilities.argmax(axis=1)
            ):
                raise ValueError(
                    f"{model_name} predict and predict_proba class orders differ."
                )
            fold_scores = score_fold(
                y[test_index], probabilities, n_classes, predictions=predictions
            )
            confusion += confusion_matrix(
                y[test_index], predictions, labels=np.arange(n_classes)
            )
            fold_rows.append(
                {
                    "model": model_name,
                    "repeat": repeat_index + 1,
                    "fold": fold_index + 1,
                    "train_objects": int(len(train_index)),
                    "test_objects": int(len(test_index)),
                    **fold_scores,
                }
            )

        model_rows = [row for row in fold_rows if row["model"] == model_name]
        metric_names = (
            "accuracy",
            "balanced_accuracy",
            "macro_f1",
            "weighted_f1",
            "log_loss",
            "multiclass_brier",
        )
        metric_summary = {}
        for metric in metric_names:
            values = np.asarray([row[metric] for row in model_rows], dtype=float)
            metric_summary[metric] = {
                "mean": float(values.mean()),
                "std": float(values.std(ddof=1)),
            }

        per_class = {}
        for index, class_name in enumerate(class_order):
            true_positive = int(confusion[index, index])
            support = int(confusion[index, :].sum())
            predicted = int(confusion[:, index].sum())
            precision = true_positive / predicted if predicted else 0.0
            recall = true_positive / support if support else 0.0
            f1 = (
                2.0 * precision * recall / (precision + recall)
                if precision + recall
                else 0.0
            )
            per_class[class_name] = {
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "support_across_repeats": support,
            }

        results[model_name] = {
            "fold_count": len(model_rows),
            "predictions_per_object": N_REPEATS,
            "metrics_mean_and_std": metric_summary,
            "confusion_matrix_counts": confusion.tolist(),
            "per_class_metrics": per_class,
        }

    return results, pd.DataFrame(fold_rows)


def run(project_root: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    frame, feature_columns, class_order, dataset_metadata = load_benchmark(project_root)
    model_results, fold_metrics = evaluate_models(frame, feature_columns, class_order)
    fold_metrics.to_csv(output_dir / "fold_metrics.csv", index=False)

    report = {
        "schema_version": "1.0",
        "experiment_id": "alerce_weak_label_reference_5x5_cv_20261201",
        "status": "EXPLORATORY_ONLY",
        "source_revision": current_revision(),
        "github_sha": os.environ.get("GITHUB_SHA"),
        "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": package_version("numpy"),
            "pandas": package_version("pandas"),
            "scikit_learn": package_version("scikit-learn"),
            "xgboost": package_version("xgboost"),
            "lightgbm": package_version("lightgbm"),
        },
        "dataset": dataset_metadata,
        "evaluation_design": {
            "splitter": "RepeatedStratifiedKFold",
            "n_splits": N_SPLITS,
            "n_repeats": N_REPEATS,
            "random_state": SEED,
            "split_unit": "one row per OID",
            "physical_source_group_separation": "NOT_EVALUATED",
            "temporal_separation": "NOT_EVALUATED",
            "hyperparameter_search": False,
            "feature_scaling": False,
            "missing_value_policy": (
                "Preserve NaN; XGBoost and LightGBM native missing-value handling"
            ),
            "infinite_values": "Rejected",
            "model_artifacts_saved": False,
        },
        "models": model_results,
        "scientific_limits": {
            "label_source": "ALeRCE classifier output",
            "labels_are_independent_ground_truth": False,
            "result_interpretation": (
                "Agreement with weak/reference ALeRCE labels only; not astrophysical accuracy"
            ),
            "dr24_native_feature_compatibility": False,
            "dr24_transfer": "NOT_EVALUATED",
            "calibration": "NOT_EVALUATED",
            "uncertainty": "NOT_EVALUATED",
            "abstention": "NOT_EVALUATED",
            "anomaly_detection": "NOT_EVALUATED",
            "shap": "NOT_EVALUATED",
            "independent_evaluation": "NOT_EVALUATED",
            "production_approval": False,
            "integration_into_application": False,
            "frozen_v0_2_baseline_modified": False,
        },
    }
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, default=Path.cwd())
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    try:
        report = run(args.project_root.resolve(), args.output_dir.resolve())
    except Exception as exc:  # noqa: BLE001 - write a failure record for every run
        args.output_dir.mkdir(parents=True, exist_ok=True)
        failure = {
            "schema_version": "1.0",
            "experiment_id": "alerce_weak_label_reference_5x5_cv_20261201",
            "status": "FAILED",
            "source_revision": current_revision(),
            "error_type": type(exc).__name__,
            "error": str(exc),
        }
        (args.output_dir / "failure.json").write_text(
            json.dumps(failure, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        raise

    print(
        json.dumps(
            {
                "status": report["status"],
                "dataset_sha256": report["dataset"]["dataset_sha256"],
                "models": {
                    name: values["metrics_mean_and_std"]["macro_f1"]
                    for name, values in report["models"].items()
                },
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
