"""Exploratory StarEmbed benchmark experiment with publisher split isolation.

The source audit is authoritative for eligibility. This experiment uses a separate
47-feature time-series summary schema. It does not modify v0.2.0 or claim DR24
transfer, astrophysical ground truth, or generic anomaly discovery.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from collections import Counter
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from lightgbm import LGBMClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    log_loss,
    precision_recall_fscore_support,
    confusion_matrix,
    roc_auc_score,
)
from xgboost import XGBClassifier

from ztf_classifier.validation.star_embed_audit import (
    EXPECTED_FILES,
    ID_CLASSES,
    OOD_CLASSES,
)

SEED = 20261205
MIN_TOTAL_VALID_OBSERVATIONS = 32


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_ids(values: list[str]) -> str:
    payload = ("\n".join(sorted(values)) + ("\n" if values else "")).encode()
    return hashlib.sha256(payload).hexdigest()


def package_version(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def git_revision() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _finite(value: Any) -> bool:
    try:
        return bool(np.isfinite(float(value)))
    except (TypeError, ValueError):
        return False


def _valid_band(band: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if not isinstance(band, dict):
        raise ValueError("required g/r band is missing")
    target = band.get("target")
    error = band.get("past_feat_dynamic_real")
    mjd = band.get("mjd")
    length = band.get("length")
    if (
        isinstance(length, bool)
        or not isinstance(length, int)
        or length <= 0
        or not all(isinstance(x, list) and len(x) == length for x in (target, error, mjd))
    ):
        raise ValueError("band arrays do not satisfy the source schema")
    mag = np.asarray(target, dtype=float)
    err = np.asarray(error, dtype=float)
    time = np.asarray(mjd, dtype=float)
    mask = np.isfinite(mag) & np.isfinite(err) & (err > 0) & np.isfinite(time)
    mag, err, time = mag[mask], err[mask], time[mask]
    if len(mag) == 0:
        raise ValueError("band has no valid photometry points")
    return mag, err, time


def _band_features(prefix: str, band: Any) -> dict[str, float]:
    mag, err, time = _valid_band(band)
    q = np.quantile(mag, [0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95])
    centered = mag - mag.mean()
    sd = float(mag.std())
    skew = float(np.mean(centered**3) / sd**3) if sd > 0 else 0.0
    kurt = float(np.mean(centered**4) / sd**4 - 3.0) if sd > 0 else 0.0
    order = np.argsort(time, kind="stable")
    t = time[order]
    y = mag[order]
    dt = np.diff(t)
    t_center = t - t.mean()
    denom = float(np.dot(t_center, t_center))
    slope = float(np.dot(t_center, y - y.mean()) / denom) if denom > 0 else 0.0
    return {
        f"{prefix}_n": float(len(mag)),
        f"{prefix}_mean": float(mag.mean()),
        f"{prefix}_median": float(q[3]),
        f"{prefix}_std": sd,
        f"{prefix}_mad": float(np.median(np.abs(mag - q[3]))),
        f"{prefix}_min": float(mag.min()),
        f"{prefix}_max": float(mag.max()),
        f"{prefix}_range": float(mag.max() - mag.min()),
        f"{prefix}_q05": float(q[0]),
        f"{prefix}_q10": float(q[1]),
        f"{prefix}_q25": float(q[2]),
        f"{prefix}_q75": float(q[4]),
        f"{prefix}_q90": float(q[5]),
        f"{prefix}_q95": float(q[6]),
        f"{prefix}_iqr": float(q[4] - q[2]),
        f"{prefix}_amp90": float(q[5] - q[1]),
        f"{prefix}_skew": skew,
        f"{prefix}_kurtosis": kurt,
        f"{prefix}_slope_mag_per_day": slope,
        f"{prefix}_median_error": float(np.median(err)),
        f"{prefix}_time_span_days": float(t.max() - t.min()),
        f"{prefix}_median_cadence_days": float(np.median(dt)) if len(dt) else 0.0,
        f"{prefix}_cadence_std_days": float(dt.std()) if len(dt) else 0.0,
    }


def extract_features(row: dict[str, Any]) -> dict[str, float]:
    bands = row.get("bands_data")
    if not isinstance(bands, dict):
        raise ValueError("bands_data is missing")
    features = {}
    features.update(_band_features("g", bands.get("g")))
    features.update(_band_features("r", bands.get("r")))
    period = float(row["period"])
    if not np.isfinite(period) or period <= 0:
        raise ValueError("period must be finite and positive")
    features["period_days"] = period
    if not all(np.isfinite(value) for value in features.values()):
        raise ValueError("feature vector contains non-finite values")
    return features


def _eligible_rows(data_dir: Path, audit: dict[str, Any]) -> dict[str, pd.DataFrame]:
    candidate = audit.get("curated_candidate", {})
    if candidate.get("status") != "READY_FOR_FEATURE_ADAPTER":
        raise ValueError("StarEmbed source audit did not produce a complete group-safe candidate")
    excluded = {
        item["sourceid"] for item in candidate.get("excluded_source_ids", [])
    }
    expected_counts = candidate["eligible_rows_by_split"]
    expected_hashes = candidate["eligible_source_id_sha256_by_split"]
    output: dict[str, pd.DataFrame] = {}

    for split, filenames in EXPECTED_FILES.items():
        records: list[dict[str, Any]] = []
        for filename in filenames:
            path = data_dir / filename
            if not path.is_file():
                raise FileNotFoundError(path)
            parquet = pq.ParquetFile(path)
            for batch in parquet.iter_batches(batch_size=256):
                for row in batch.to_pylist():
                    source_id = row.get("sourceid")
                    if not isinstance(source_id, str) or not source_id.strip():
                        continue
                    source_id = source_id.strip()
                    if source_id in excluded:
                        continue
                    label = row.get("class_str")
                    allowed = OOD_CLASSES if split == "anom" else ID_CLASSES
                    if not isinstance(label, str) or label not in allowed:
                        raise ValueError(f"Unexpected class in {split}: {label!r}")
                    feature = extract_features(row)
                    records.append({"sourceid": source_id, "label": label, **feature})
        ids = [item["sourceid"] for item in records]
        if len(ids) != int(expected_counts[split]):
            raise ValueError(
                f"{split} eligible count mismatch: {len(ids)} != {expected_counts[split]}"
            )
        if sha256_ids(ids) != expected_hashes[split]:
            raise ValueError(f"{split} eligible source-ID hash mismatch")
        if len(ids) != len(set(ids)):
            raise ValueError(f"{split} contains duplicate source IDs after filtering")
        output[split] = pd.DataFrame.from_records(records)
    return output


def _metrics(y_true: np.ndarray, pred: np.ndarray, proba: np.ndarray, classes: list[str]) -> dict:
    labels = np.arange(len(classes))
    precision, recall, class_f1, support = precision_recall_fscore_support(
        y_true, pred, labels=labels, zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y_true, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, pred)),
        "macro_f1": float(f1_score(y_true, pred, labels=labels, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, pred, labels=labels, average="weighted", zero_division=0)),
        "log_loss": float(log_loss(y_true, proba, labels=labels)),
        "class_order": classes,
        "per_class": {
            name: {
                "precision": float(precision[index]),
                "recall": float(recall[index]),
                "f1": float(class_f1[index]),
                "support": int(support[index]),
            }
            for index, name in enumerate(classes)
        },
        "confusion_matrix_rows_true_columns_predicted": confusion_matrix(
            y_true, pred, labels=labels
        ).tolist(),
    }


def _estimators(n_classes: int) -> dict[str, Any]:
    return {
        "majority_baseline": DummyClassifier(strategy="most_frequent"),
        "xgboost": XGBClassifier(
            objective="multi:softprob",
            num_class=n_classes,
            eval_metric="mlogloss",
            n_estimators=250,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.85,
            colsample_bytree=0.85,
            reg_lambda=3.0,
            tree_method="hist",
            n_jobs=2,
            random_state=SEED,
            verbosity=0,
        ),
        "lightgbm": LGBMClassifier(
            objective="multiclass",
            num_class=n_classes,
            n_estimators=250,
            max_depth=-1,
            num_leaves=31,
            min_child_samples=30,
            learning_rate=0.05,
            subsample=0.85,
            subsample_freq=1,
            colsample_bytree=0.85,
            reg_lambda=3.0,
            n_jobs=2,
            random_state=SEED,
            verbosity=-1,
        ),
    }


def run(data_dir: Path, audit_path: Path, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    splits = _eligible_rows(data_dir, audit)
    id_classes = sorted(ID_CLASSES)
    ood_classes = sorted(OOD_CLASSES)
    feature_columns = sorted(
        column for column in splits["train"].columns if column not in {"sourceid", "label"}
    )
    if len(feature_columns) != 47:
        raise ValueError(f"Unexpected experimental feature count: {len(feature_columns)}")
    if set(splits["train"]["label"]) != set(id_classes):
        raise ValueError("Training split does not contain all seven ID classes")
    if set(splits["test"]["label"]) != set(id_classes):
        raise ValueError("Test split does not contain all seven ID classes")
    if set(splits["anom"]["label"]) != set(ood_classes):
        raise ValueError("OOD split does not contain all ten publisher OOD classes")

    class_to_index = {name: index for index, name in enumerate(id_classes)}
    matrices = {}
    labels = {}
    for split in ("train", "validation", "test"):
        matrices[split] = splits[split][feature_columns].astype(float)
        labels[split] = splits[split]["label"].map(class_to_index).to_numpy(dtype=int)
    ood_matrix = splits["anom"][feature_columns].astype(float)

    train_counts = Counter(splits["train"]["label"])
    train_n = len(splits["train"])
    n_classes = len(id_classes)
    weights = np.asarray(
        [train_n / (n_classes * train_counts[label]) for label in splits["train"]["label"]],
        dtype=float,
    )

    models = {}
    predictions_for_export = []
    for name, estimator in _estimators(n_classes).items():
        if name == "majority_baseline":
            estimator.fit(matrices["train"], labels["train"])
        else:
            estimator.fit(matrices["train"], labels["train"], sample_weight=weights)
        split_results = {}
        test_probability = None
        for split in ("validation", "test"):
            probability = estimator.predict_proba(matrices[split])
            prediction = estimator.predict(matrices[split]).astype(int)
            if probability.shape != (len(labels[split]), n_classes):
                raise ValueError(f"{name} returned an invalid {split} probability shape")
            if not np.all(np.isfinite(probability)) or not np.allclose(
                probability.sum(axis=1), 1.0, atol=1e-5
            ):
                raise ValueError(f"{name} returned invalid {split} probabilities")
            split_results[split] = _metrics(
                labels[split], prediction, probability, id_classes
            )
            if split == "test":
                test_probability = probability
                for idx, row in splits["test"].reset_index(drop=True).iterrows():
                    predictions_for_export.append(
                        {
                            "model": name,
                            "split": "test",
                            "sourceid": row["sourceid"],
                            "true_label": row["label"],
                            "predicted_label": id_classes[int(prediction[idx])],
                            "max_probability": float(probability[idx].max()),
                        }
                    )
        if name != "majority_baseline":
            ood_probability = estimator.predict_proba(ood_matrix)
            id_score = 1.0 - test_probability.max(axis=1)
            ood_score = 1.0 - ood_probability.max(axis=1)
            binary_truth = np.concatenate(
                [np.zeros(len(id_score), dtype=int), np.ones(len(ood_score), dtype=int)]
            )
            binary_score = np.concatenate([id_score, ood_score])
            split_results["known_class_ood_vs_id_test"] = {
                "auroc_using_one_minus_max_probability": float(
                    roc_auc_score(binary_truth, binary_score)
                ),
                "id_test_objects": int(len(id_score)),
                "publisher_anom_objects": int(len(ood_score)),
                "interpretation": (
                    "Separates the publisher's ten held-out known classes from seven "
                    "in-distribution classes; not generic astrophysical anomaly detection."
                ),
            }
        models[name] = {
            "training_objects": int(len(splits["train"])),
            "validation_objects": int(len(splits["validation"])),
            "test_objects": int(len(splits["test"])),
            "metrics": split_results,
        }

    predictions_path = output_dir / "test_predictions.csv"
    pd.DataFrame(predictions_for_export).to_csv(predictions_path, index=False)
    input_hashes = {
        filename: sha256_file(data_dir / filename)
        for names in EXPECTED_FILES.values()
        for filename in names
    }
    report = {
        "schema_version": "1.0",
        "experiment_id": "star_embed_group_safe_7class_xgb_lgbm_20261205",
        "status": "EXPLORATORY_ONLY",
        "source": {
            "dataset": "StarEmbed/ZTF_40k",
            "revision": audit.get("evidence", {}).get("dataset_revision"),
            "source_release_claim": "DR23 in paper; DR14 in public preparation script; unresolved",
            "license_declaration": "MIT on dataset card; upstream component chain not independently resolved",
            "source_citation": "https://arxiv.org/abs/2510.06200",
            "input_file_sha256": input_hashes,
            "audit_status": audit.get("status"),
            "group_safe_candidate": audit.get("curated_candidate", {}).get("status"),
            "excluded_unique_source_ids": audit.get("curated_candidate", {}).get("excluded_unique_source_ids"),
            "eligible_source_id_sha256_by_split": audit.get("curated_candidate", {}).get("eligible_source_id_sha256_by_split"),
        },
        "cohort": {
            "split_policy": "publisher train/validation/test/anom; all duplicate or cross-split IDs and source-audit exclusions removed",
            "counts": {name: int(len(frame)) for name, frame in splits.items()},
            "class_counts": {
                name: dict(sorted(Counter(frame["label"]).items()))
                for name, frame in splits.items()
            },
            "id_classes": id_classes,
            "publisher_ood_classes": ood_classes,
            "features": feature_columns,
            "feature_count": len(feature_columns),
            "feature_definition": (
                "Per-band g/r summary statistics from valid magnitude, positive uncertainty "
                "and finite MJD points, plus published period. No IDs, coordinates or labels "
                "are model inputs. This is a new experimental schema, not v0.2.0."
            ),
        },
        "evaluation": {
            "seed": SEED,
            "training": "train split only; fixed parameters; no hyperparameter search",
            "model_selection": "none; validation split reported but not used to select settings",
            "final_test": "publisher test split evaluated once",
            "class_weighting": "balanced sample weights computed from training split and shared by both boosted models",
            "calibration": "NOT_EVALUATED",
            "abstention": "NOT_EVALUATED",
            "shap": "NOT_EVALUATED",
            "dr24_transfer": "NOT_EVALUATED",
            "physical_identity_beyond_sourceid": "NOT_ESTABLISHED",
        },
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": package_version("numpy"),
            "pandas": package_version("pandas"),
            "pyarrow": package_version("pyarrow"),
            "scikit_learn": package_version("scikit-learn"),
            "xgboost": package_version("xgboost"),
            "lightgbm": package_version("lightgbm"),
            "git_revision": git_revision(),
            "github_sha": os.environ.get("GITHUB_SHA"),
            "github_run_id": os.environ.get("GITHUB_RUN_ID"),
        },
        "scientific_limits": [
            "ALeRCE/StarEmbed source labels are catalogue-derived benchmark labels, not independent universal ground truth.",
            "The StarEmbed paper's DR23 claim and public preparation script's DR14 query remain unreconciled.",
            "The publisher's anom split is a known-class OOD challenge, not generic astrophysical anomaly ground truth.",
            "The experiment uses a newly defined 47-feature summary schema, not the v0.2.0 42-feature schema.",
            "No model is saved or integrated into Preview 6; the v0.2.0 baseline is unchanged.",
            "No DR24 transfer or independent spectroscopic evaluation is claimed.",
        ],
        "models": models,
        "test_predictions_sha256": sha256_file(predictions_path),
    }
    report_path = output_dir / "experiment_report.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--audit-report", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.data_dir, args.audit_report, args.output_dir)
    print(json.dumps({
        "experiment_id": report["experiment_id"],
        "status": report["status"],
        "cohort_counts": report["cohort"]["counts"],
        "feature_count": report["cohort"]["feature_count"],
        "models": report["models"],
        "report_sha256": sha256_file(args.output_dir / "experiment_report.json"),
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
