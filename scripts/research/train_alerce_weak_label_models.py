"""Train the experimental XGBoost model on the ALeRCE weak-label cohort."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    log_loss,
    precision_recall_fscore_support,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

SEED = 20261221
UNSUPPORTED_CLASSES = {"SLSN"}
EXTERNAL_FEATURES = {
    "gal_b",
    "gal_l",
    "rb",
    "sgscore1",
    "W1-W2",
    "W2-W3",
    "r-W3",
    "r-W2",
    "g-W3",
    "g-W2",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def temperature_scale(probabilities: np.ndarray, temperature: float) -> np.ndarray:
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    return softmax(np.log(np.clip(probabilities, 1e-12, 1.0)) / temperature)


def fit_temperature(probabilities: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    best_t, best_loss = 1.0, float("inf")
    for t in np.linspace(0.5, 3.0, 101):
        p = temperature_scale(probabilities, float(t))
        loss = log_loss(y, p, labels=list(range(p.shape[1])))
        if loss < best_loss:
            best_t, best_loss = float(t), float(loss)
    return best_t, float(best_loss)


def ece(probabilities: np.ndarray, y: np.ndarray, bins: int = 15) -> float:
    confidence = probabilities.max(axis=1)
    correct = probabilities.argmax(axis=1) == y
    edges = np.linspace(0, 1, bins + 1)
    total = 0.0
    for i in range(bins):
        mask = (confidence >= edges[i] if i == 0 else confidence > edges[i]) & (
            confidence <= edges[i + 1]
        )
        if mask.any():
            total += mask.mean() * abs(correct[mask].mean() - confidence[mask].mean())
    return float(total)


def split_calibration_groups(
    groups: np.ndarray,
    y: np.ndarray,
    n_classes: int,
    seed: int = SEED,
    attempts: int = 256,
) -> tuple[np.ndarray, np.ndarray]:
    """Return disjoint temperature-fit and conformal-calibration row indices.

    Splitting is performed by source group. A split is accepted only when every
    model class is represented on both sides; otherwise the function fails closed.
    """
    groups = np.asarray(groups).astype(str)
    y = np.asarray(y, dtype=int)
    if len(groups) != len(y) or len(np.unique(groups)) < 2:
        raise ValueError(
            "Calibration split requires aligned rows and at least two groups"
        )
    expected = set(range(n_classes))
    splitter = GroupShuffleSplit(n_splits=attempts, test_size=0.5, random_state=seed)
    dummy = np.zeros((len(y), 1))
    for fit_idx, conformal_idx in splitter.split(dummy, y, groups):
        if set(y[fit_idx]) == expected and set(y[conformal_idx]) == expected:
            fit_groups = set(groups[fit_idx])
            conformal_groups = set(groups[conformal_idx])
            if fit_groups.isdisjoint(conformal_groups):
                return fit_idx, conformal_idx
    raise ValueError(
        "No group-disjoint calibration split retained all classes on both sides"
    )


def shap_additivity_report(model, sample: pd.DataFrame, explainer, values) -> dict:
    """Check SHAP local accuracy against model raw margins on the exact sample."""
    raw = np.asarray(
        model.predict(sample, output_margin=True)
        if hasattr(model, "get_booster")
        else model.predict(sample, raw_score=True)
    )
    if raw.ndim == 1:
        raw = raw[:, None]
    expected = np.asarray(explainer.expected_value)
    arr = np.asarray(np.stack(values, axis=-1) if isinstance(values, list) else values)
    if arr.ndim == 2:
        arr = arr[:, :, None]
    if arr.ndim != 3:
        raise ValueError(f"Unsupported SHAP array shape: {arr.shape}")
    # Normalize to (samples, features, outputs).
    if arr.shape[0] != len(sample):
        raise ValueError(f"SHAP sample dimension mismatch: {arr.shape}")
    if arr.shape[1] != sample.shape[1] and arr.shape[2] == sample.shape[1]:
        arr = np.transpose(arr, (0, 2, 1))
    if arr.shape[1] != sample.shape[1] or arr.shape[2] != raw.shape[1]:
        raise ValueError(
            f"SHAP/model output shape mismatch: shap={arr.shape}, raw={raw.shape}"
        )
    expected = np.broadcast_to(expected.reshape(1, -1), (1, raw.shape[1]))
    reconstructed = arr.sum(axis=1) + expected
    residual = np.abs(reconstructed - raw)
    max_abs = float(np.max(residual))
    scale = np.maximum(np.abs(raw), 1.0)
    max_rel = float(np.max(residual / scale))
    tolerance = 1e-4
    if not np.isfinite(max_abs) or max_abs > tolerance:
        raise ValueError(f"SHAP additivity residual {max_abs:.6g} exceeds {tolerance}")
    return {
        "status": "PASSED",
        "space": "raw_model_margin",
        "sample_count": len(sample),
        "sample_sha256": hashlib.sha256(
            pd.util.hash_pandas_object(sample, index=True).values.tobytes()
        ).hexdigest(),
        "max_absolute_residual": max_abs,
        "max_relative_residual": max_rel,
        "absolute_tolerance": tolerance,
    }


def conformal(
    prob_val: np.ndarray, y_val: np.ndarray, prob_test: np.ndarray, y_test: np.ndarray
) -> dict:
    scores = 1.0 - prob_val[np.arange(len(y_val)), y_val]
    rank = min(len(scores), math.ceil((len(scores) + 1) * 0.90))
    q = float(np.sort(scores)[rank - 1])
    sets = (1.0 - prob_test) <= q
    set_sizes = sets.sum(axis=1)
    empty_set_count = int(np.count_nonzero(set_sizes == 0))
    return {
        "method": "global_split_conformal",
        "alpha": 0.10,
        "quantile": q,
        "test_marginal_coverage": float(sets[np.arange(len(y_test)), y_test].mean()),
        "test_mean_set_size": float(set_sizes.mean()),
        "test_empty_set_count": empty_set_count,
        "test_empty_set_fraction": float(empty_set_count / len(set_sizes)),
        "test_nonempty_set_count": int(np.count_nonzero(set_sizes > 0)),
        "test_set_size_min": int(set_sizes.min()),
        "test_set_size_max": int(set_sizes.max()),
        "class_conditional_coverage_claim": False,
    }


def evaluate(prob: np.ndarray, y: np.ndarray, classes: list[str]) -> dict:
    pred = prob.argmax(axis=1)
    p, r, f, support = precision_recall_fscore_support(
        y, pred, labels=list(range(len(classes))), zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(y, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
        "macro_f1": float(f1_score(y, pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y, pred, average="weighted", zero_division=0)),
        "log_loss": float(log_loss(y, prob, labels=list(range(len(classes))))),
        "multiclass_brier": float(
            np.mean(np.sum((prob - np.eye(len(classes))[y]) ** 2, axis=1))
        ),
        "ece_15_bins": ece(prob, y),
        "per_class": {
            name: {
                "precision": float(p[i]),
                "recall": float(r[i]),
                "f1": float(f[i]),
                "support": int(support[i]),
            }
            for i, name in enumerate(classes)
        },
    }


def abstention(prob_val: np.ndarray, prob_test: np.ndarray, y_test: np.ndarray) -> dict:
    threshold = float(np.quantile(prob_val.max(axis=1), 0.20, method="higher"))
    confidence = prob_test.max(axis=1)
    accepted = confidence >= threshold
    if accepted.any():
        pred = prob_test[accepted].argmax(axis=1)
        acc = float(accuracy_score(y_test[accepted], pred))
        macro = float(
            f1_score(y_test[accepted], pred, average="macro", zero_division=0)
        )
    else:
        acc = macro = None
    return {
        "target_validation_coverage": 0.80,
        "threshold": threshold,
        "test_coverage": float(accepted.mean()),
        "accepted_count": int(accepted.sum()),
        "rejected_count": int((~accepted).sum()),
        "accepted_accuracy": acc,
        "accepted_macro_f1": macro,
        "accepted_risk": 1.0 - acc if acc is not None else None,
    }


def shap_report(model, X: pd.DataFrame, output_path: Path, seed: int) -> dict:
    try:
        sample = X.sample(n=min(192, len(X)), random_state=seed)
        explainer = shap.TreeExplainer(model, model_output="raw")
        values = explainer.shap_values(sample)
        additivity = shap_additivity_report(model, sample, explainer, values)
        if isinstance(values, list):
            arr = np.stack(values, axis=0)
            importance = np.mean(np.abs(arr), axis=(0, 1))
        else:
            arr = np.asarray(values)
            if arr.ndim == 3 and arr.shape[1] == X.shape[1]:
                importance = np.mean(np.abs(arr), axis=(0, 2))
            elif arr.ndim == 3 and arr.shape[2] == X.shape[1]:
                importance = np.mean(np.abs(arr), axis=(0, 1))
            else:
                importance = np.mean(np.abs(arr), axis=0)
        order = np.argsort(importance)[::-1]
        top = [
            {"feature": str(X.columns[i]), "mean_abs_shap": float(importance[i])}
            for i in order[:30]
        ]
        result = {
            "status": "COMPUTED",
            "sample_count": len(sample),
            "additivity_validation": additivity,
            "top_features": top,
        }
    except Exception as exc:  # noqa: BLE001 - persist SHAP diagnostic failures without aborting model training
        result = {"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def load_splits(dataset_dir: Path):
    root = dataset_dir / "output"
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if (
        manifest.get("training_approval")
        != "EXPERIMENTAL_WEAK_LABEL_TRAINING_ONLY_OWNER_AUTHORIZED_2026-12-21"
    ):
        raise ValueError("Experimental training approval is absent")
    if manifest.get("independent_evaluation_approval") != "NOT_GRANTED":
        raise ValueError("Unexpected independent evaluation approval state")
    if manifest["identity_and_split"]["cross_split_group_overlap_count"] != 0:
        raise ValueError("Manifest reports group leakage")
    features = manifest["features"]["142_ztf_candidate"]["feature_names"]
    if len(features) != 142 or EXTERNAL_FEATURES.intersection(features):
        raise ValueError("142-feature schema failed provenance checks")
    classes = sorted(
        c
        for c, info in manifest["class_support"].items()
        if info["status"] == "WEAK_LABEL_TRAINABLE_EXPERIMENTAL"
    )
    if "SLSN" in classes or len(classes) != 14:
        raise ValueError("Expected 14 trainable classes with SLSN unsupported")
    frames = {
        split: pd.read_parquet(root / f"{split}_142_ztf_candidate.parquet")
        for split in ("train", "validation", "test")
    }
    # Keep the frozen cohort intact. Quarantine SLSN rows only in this model run:
    # its 20/2/2 group support is below the declared training gate.
    excluded_rows = {}
    for split, frame in list(frames.items()):
        labels = frame["classALeRCE"].astype(str)
        excluded_rows[split] = {
            label: int(labels.eq(label).sum()) for label in sorted(UNSUPPORTED_CLASSES)
        }
        expected = manifest["class_counts_by_split"][split]
        for label, count in excluded_rows[split].items():
            if count != int(expected.get(label, 0)):
                raise ValueError(
                    f"Unsupported-class quarantine count mismatch: {split}/{label}"
                )
        frames[split] = frame.loc[~labels.isin(UNSUPPORTED_CLASSES)].copy()
    groups = {k: set(v["group_sha256"].astype(str)) for k, v in frames.items()}
    if (
        groups["train"] & groups["validation"]
        or groups["train"] & groups["test"]
        or groups["validation"] & groups["test"]
    ):
        raise ValueError("Group leakage detected")
    benchmark = json.loads((root / "benchmark_overlap_audit.json").read_text())
    excluded = set(benchmark["present_oids"])
    for split, frame in frames.items():
        if excluded.intersection(frame["oid"].astype(str)):
            raise ValueError(f"Benchmark leakage in {split}")
        if set(frame["classALeRCE"].astype(str)) != set(classes):
            raise ValueError(f"Class coverage mismatch in {split}")
    return frames, manifest, features, classes, excluded_rows


def train(dataset_dir: Path, output_dir: Path, seed: int = SEED) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    frames, dataset_manifest, features, classes, excluded_rows = load_splits(
        dataset_dir
    )
    mapping = {name: i for i, name in enumerate(classes)}
    X = {k: v[features].replace([np.inf, -np.inf], np.nan) for k, v in frames.items()}
    y = {
        k: v["classALeRCE"].astype(str).map(mapping).to_numpy(dtype=int)
        for k, v in frames.items()
    }
    if X["train"].isna().all(axis=0).any():
        raise ValueError("All-missing training feature detected")
    weights = compute_sample_weight("balanced", y=y["train"])

    models = {
        "xgboost": XGBClassifier(
            objective="multi:softprob",
            num_class=len(classes),
            eval_metric="mlogloss",
            tree_method="hist",
            n_estimators=600,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            min_child_weight=5,
            reg_lambda=5.0,
            random_state=seed,
            n_jobs=2,
            verbosity=0,
        )
    }
    results = {}
    for name, model in models.items():
        model.fit(X["train"], y["train"], sample_weight=weights)
        calibration_fit_idx, conformal_idx = split_calibration_groups(
            frames["validation"]["group_sha256"].astype(str).to_numpy(),
            y["validation"],
            len(classes),
            seed=seed,
        )
        p_fit = model.predict_proba(X["validation"].iloc[calibration_fit_idx])
        y_fit = y["validation"][calibration_fit_idx]
        p_cal = model.predict_proba(X["validation"].iloc[conformal_idx])
        y_cal = y["validation"][conformal_idx]
        p_test = model.predict_proba(X["test"])
        temperature, val_loss = fit_temperature(p_fit, y_fit)
        calibrated_cal = temperature_scale(p_cal, temperature)
        calibrated_test = temperature_scale(p_test, temperature)
        metrics = {
            "raw_test": evaluate(p_test, y["test"], classes),
            "temperature_scaled_test": evaluate(calibrated_test, y["test"], classes),
            "temperature": temperature,
            "validation_calibrated_log_loss": val_loss,
            "abstention": abstention(calibrated_cal, calibrated_test, y["test"]),
            "conformal": conformal(calibrated_cal, y_cal, calibrated_test, y["test"]),
            "calibration_partition": {
                "temperature_fit_rows": len(calibration_fit_idx),
                "conformal_calibration_rows": len(conformal_idx),
                "temperature_fit_groups": int(
                    frames["validation"]
                    .iloc[calibration_fit_idx]["group_sha256"]
                    .nunique()
                ),
                "conformal_calibration_groups": int(
                    frames["validation"].iloc[conformal_idx]["group_sha256"].nunique()
                ),
                "group_overlap_count": len(
                    set(
                        frames["validation"]
                        .iloc[calibration_fit_idx]["group_sha256"]
                        .astype(str)
                    )
                    & set(
                        frames["validation"]
                        .iloc[conformal_idx]["group_sha256"]
                        .astype(str)
                    )
                ),
                "all_classes_in_both_partitions": bool(
                    set(y_fit) == set(range(len(classes)))
                    and set(y_cal) == set(range(len(classes)))
                ),
            },
        }
        model_path = output_dir / f"{name}_model.joblib"
        joblib.dump(model, model_path)
        calibration_path = output_dir / f"{name}_calibration.json"
        calibration_path.write_text(
            json.dumps(
                {
                    "method": "temperature_scaling",
                    "temperature": temperature,
                    "class_order": classes,
                },
                indent=2,
            )
            + "\n"
        )
        metrics_path = output_dir / f"{name}_metrics.json"
        metrics_path.write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n")
        importance = getattr(model, "feature_importances_", np.zeros(len(features)))
        order = np.argsort(importance)[::-1]
        pd.DataFrame(
            {
                "feature": [features[i] for i in order],
                "importance": [float(importance[i]) for i in order],
            }
        ).to_csv(output_dir / f"{name}_feature_importance.csv", index=False)
        shap_result = shap_report(
            model, X["test"], output_dir / f"{name}_shap_summary.json", seed
        )
        results[name] = {
            "test_macro_f1": metrics["temperature_scaled_test"]["macro_f1"],
            "model_sha256": sha256_file(model_path),
            "metrics_sha256": sha256_file(metrics_path),
            "calibration_sha256": sha256_file(calibration_path),
            "shap": shap_result,
        }

    sample = X["train"].sample(n=min(20000, len(X["train"])), random_state=seed)
    ood = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median", keep_empty_features=True)),
            (
                "isolation_forest",
                IsolationForest(
                    n_estimators=200, contamination=0.02, random_state=seed, n_jobs=2
                ),
            ),
        ]
    )
    ood.fit(sample)
    scores = ood.decision_function(X["test"])
    labels = ood.predict(X["test"])
    joblib.dump(ood, output_dir / "exploratory_ood_isolation_forest.joblib")
    ood_summary = {
        "status": "EXPLORATORY_NO_LABELLED_ANOMALY_GROUND_TRUTH",
        "flagged_fraction": float(np.mean(labels == -1)),
        "score_quantiles": {
            str(q): float(np.quantile(scores, q)) for q in (0.01, 0.05, 0.5, 0.95, 0.99)
        },
    }
    (output_dir / "ood_summary.json").write_text(
        json.dumps(ood_summary, indent=2) + "\n"
    )

    card = {
        "status": "EXPERIMENTAL_WEAK_LABEL_MODELS_NOT_PRODUCTION",
        "source": dataset_manifest["source"],
        "label_semantics": "catalogue-derived weak labels; not independent astrophysical ground truth",
        "features": "142 ZTF-derived features; 10 inferred external/metadata features excluded",
        "classes": classes,
        "model_families": {
            "xgboost": "TRAINED_EXPERIMENTAL",
            "lightgbm": {
                "status": "QUARANTINED_SECURITY_CVE_2026_92786",
                "reason": "No patched upstream release is available; LightGBM is excluded from all project install and training environments.",
                "re_enable_gate": "Require a verified patched source release, malformed-model regression tests, Linux and Windows build checks, and clean dependency audit.",
            },
        },
        "unsupported_class": {
            "SLSN": {
                "reason": "insufficient group support (20 train, 2 validation, 2 test groups)",
                "rows_quarantined_from_this_model_run": excluded_rows["train"]["SLSN"]
                + excluded_rows["validation"]["SLSN"]
                + excluded_rows["test"]["SLSN"],
                "rows_by_split": excluded_rows,
            }
        },
        "group_split": "80/10/10; no group overlap",
        "source_id_fidelity": "NOT_VERIFIED; eight unresolved Gaia DR2 rows excluded",
        "benchmark": "frozen v0.2 unchanged; exact overlaps and source groups excluded",
        "baseline_compatibility": "No mapping to v0.2 42-feature schema; do not integrate into production app",
        "independent_evaluation": "NOT_GRANTED; test metrics are weak-label holdout metrics only",
    }
    card_path = output_dir / "model_card.json"
    card_path.write_text(json.dumps(card, indent=2, sort_keys=True) + "\n")
    manifest = {
        "schema_version": "alerce-weak-label-model-training-v1",
        "status": "EXPERIMENTAL_XGBOOST_ONLY_LIGHTGBM_SECURITY_QUARANTINED",
        "seed": seed,
        "dataset_artifact_run_id": 50696463551,
        "dataset_artifact_id": 17394762538,
        "dataset_manifest_sha256": sha256_file(
            dataset_dir / "output" / "manifest.json"
        ),
        "feature_schema": "142_ztf_candidate",
        "feature_count": len(features),
        "feature_names_sha256": hashlib.sha256(
            "\n".join(features).encode()
        ).hexdigest(),
        "class_order": classes,
        "rows": {k: len(v) for k, v in frames.items()},
        "unsupported_class_rows_quarantined": excluded_rows,
        "models": results,
        "model_families": {
            "xgboost": "TRAINED_EXPERIMENTAL",
            "lightgbm": {
                "status": "QUARANTINED_SECURITY_CVE_2026_92786",
                "affected_upstream_range": "<=4.7.0",
                "direct_fix_pr": "https://github.com/lightgbm-org/LightGBM/pull/7366",
                "parser_hardening_pr": "https://github.com/lightgbm-org/LightGBM/pull/7587",
                "re_enable_gate": "Verified patched source release, malformed-model regression tests, Linux and Windows builds, and clean dependency audit.",
            },
        },
        "ood": ood_summary,
        "model_card_sha256": sha256_file(card_path),
        "limitations": [
            "Metrics quantify agreement with weak catalogue labels, not astrophysical truth.",
            "SLSN is unsupported; 14 classes are trained.",
            "No independent evaluation approval exists.",
            "No feature mapping to the v0.2 42-feature schema exists.",
            "Temperature fitting and conformal calibration use disjoint source-group partitions of validation data.",
            "SHAP additivity is checked on the exact reported sample in raw-margin space.",
            "OOD detector is exploratory and has no labelled anomaly truth.",
            "LightGBM is quarantined due to CVE-2026-92786; this XGBoost-only experiment is not a model-family comparison and does not satisfy WKS-05.",
        ],
    }
    path = output_dir / "training_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    manifest["artifact_hashes"] = {
        p.name: sha256_file(p)
        for p in sorted(output_dir.iterdir())
        if p.is_file() and p.name != path.name
    }
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {"status": manifest["status"], "models": results, "ood": ood_summary},
            indent=2,
        )
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    train(args.dataset_dir, args.output_dir, args.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
