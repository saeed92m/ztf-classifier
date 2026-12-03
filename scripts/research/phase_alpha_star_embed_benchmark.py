from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import sys
import warnings
from collections import Counter, defaultdict
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.signal import lombscargle
from lightgbm import LGBMClassifier
from scipy.optimize import minimize_scalar
from scipy.special import softmax
from scipy.stats import kurtosis, skew, spearmanr
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    log_loss,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import RobustScaler
from xgboost import XGBClassifier

CLASSES = ["EA", "EW", "LPV", "RRab", "RRc", "RRd", "RS CVn"]
OOD_CLASSES = {
    "ACEP", "Beta_Lyrae", "Blazhko", "Cep-II", "EA_UP",
    "ELL", "HADS", "Hump", "LADS", "PCEB",
}
EXPECTED_REVISION = "33046797fb619f93a991aa4e38a9dc36f27e2d24"
EXPECTED_HASHES = {
    "train-00000-of-00002.parquet": "6a84a4fe8706fa6cff2a908a2b3a0a89bab6e7d564fb53ebd56491757a8746bc",
    "train-00001-of-00002.parquet": "73cdd608cc3c8e102817317e51fc079fff52de6f46bdcd0ed9a3a4e708cd672d",
    "validation-00000-of-00001.parquet": "7652e00b09babff33f7a0ebcd3294e4854963b59f0c0d533115300c2aee64726",
    "test-00000-of-00001.parquet": "4ef77d676d399f8ceb2d6ab9caa652206309e590ebf7196f4477443fb8fe7d2c",
    "anom-00000-of-00001.parquet": "716f053acf17ff7697ec07fc886d75bc1440545f3c84459373541b566a0c83b1",
}
EXPECTED_ROWS = {"train": 27996, "validation": 3967, "test": 7953, "anom": 1039}
EXPECTED_ID_HASHES = {
    "train": "891a57a81902245ad14b879371448e42895953a5012fed9f7078f240f0d344d0",
    "validation": "7adbb346e8fe6d60d7c6b5b1b191719f2e16264ea0a50e217d0020e9f19163ae",
    "test": "3ed9abe1381f6c91640eefa71fac1bd77d85328e01536a6926377992050798cb",
    "anom": "23618dbbce3d516cf56c2bf7be6e74db1592aa97f3edb5351ea4776bd1959112",
}
MIN_OBSERVATIONS = 32
RANDOM_STATE = 42


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_ids(values: list[str]) -> str:
    payload = "\n".join(sorted(values)) + ("\n" if values else "")
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def to_native(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): to_native(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_native(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return None if not np.isfinite(value) else float(value)
    if isinstance(value, np.ndarray):
        return to_native(value.tolist())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def valid_band_arrays(band: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    if not isinstance(band, dict):
        return None
    try:
        t = np.asarray(band.get("mjd") or [], dtype=float)
        y = np.asarray(band.get("target") or [], dtype=float)
        e = np.asarray(band.get("past_feat_dynamic_real") or [], dtype=float)
    except (TypeError, ValueError):
        return None
    length = band.get("length")
    if not isinstance(length, int) or isinstance(length, bool):
        return None
    if len(t) != length or len(y) != length or len(e) != length:
        return None
    mask = np.isfinite(t) & np.isfinite(y) & np.isfinite(e) & (e > 0)
    t, y, e = t[mask], y[mask], e[mask]
    if len(t):
        order = np.argsort(t, kind="stable")
        t, y, e = t[order], y[order], e[order]
    return t, y, e


def read_parquet_rows(paths: list[Path]) -> pd.DataFrame:
    rows = []
    for path in paths:
        parquet = pq.ParquetFile(path)
        for batch in parquet.iter_batches(batch_size=512):
            for row in batch.to_pylist():
                bands = row.get("bands_data")
                if isinstance(bands, dict):
                    row["bands_data"] = {
                        band_name: bands.get(band_name)
                        for band_name in ("g", "r")
                    }
                rows.append(row)
    return pd.DataFrame.from_records(rows)


def quality_curate(splits: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], dict[str, Any]]:
    occurrences: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for split, frame in splits.items():
        for row in frame.to_dict("records"):
            source_id = str(row.get("sourceid") or "").strip()
            if not source_id:
                continue
            bands = row.get("bands_data")
            g = valid_band_arrays(bands.get("g") if isinstance(bands, dict) else None)
            r = valid_band_arrays(bands.get("r") if isinstance(bands, dict) else None)
            g_n = len(g[0]) if g else 0
            r_n = len(r[0]) if r else 0
            period = row.get("period")
            ra, dec = row.get("ra"), row.get("dec")
            try:
                period_ok = math.isfinite(float(period)) and float(period) > 0
                coord_ok = (
                    math.isfinite(float(ra)) and math.isfinite(float(dec))
                    and 0 <= float(ra) < 360 and -90 <= float(dec) <= 90
                )
            except (TypeError, ValueError):
                period_ok, coord_ok = False, False
            label = str(row.get("class_str") or "").strip()
            allowed = label in (OOD_CLASSES if split == "anom" else set(CLASSES))
            occurrences[source_id].append({
                "split": split, "row": row, "g": g, "r": r,
                "g_n": g_n, "r_n": r_n, "period_ok": period_ok,
                "coord_ok": coord_ok, "allowed": allowed,
            })

    eligible: dict[str, list[dict[str, Any]]] = {split: [] for split in splits}
    duplicate_ids = 0
    cross_split_ids = 0
    missing_or_invalid_gr = 0
    excluded = 0
    for source_id, records in occurrences.items():
        reasons = []
        split_names = {item["split"] for item in records}
        if len(records) > 1:
            duplicate_ids += 1
            reasons.append("duplicate")
        if len(split_names) > 1:
            cross_split_ids += 1
            reasons.append("cross_split")
        if any(item["g_n"] == 0 or item["r_n"] == 0 for item in records):
            missing_or_invalid_gr += 1
            reasons.append("missing_or_invalid_g_r")
        if any(item["g_n"] + item["r_n"] < MIN_OBSERVATIONS for item in records):
            reasons.append("fewer_than_32_valid_observations")
        if any(not item["period_ok"] or not item["coord_ok"] or not item["allowed"] for item in records):
            reasons.append("invalid_period_coordinates_or_taxonomy")
        if reasons:
            excluded += 1
            continue
        item = records[0]
        eligible[item["split"]].append(item["row"])

    curated = {
        split: pd.DataFrame(rows).reset_index(drop=True)
        for split, rows in eligible.items()
    }
    counts = {split: len(frame) for split, frame in curated.items()}
    hashes = {
        split: sha256_ids(frame["sourceid"].astype(str).tolist())
        for split, frame in curated.items()
    }
    expected_ok = counts == EXPECTED_ROWS and hashes == EXPECTED_ID_HASHES
    audit = {
        "eligible_rows_by_split": counts,
        "eligible_source_id_sha256_by_split": hashes,
        "excluded_unique_source_ids": excluded,
        "duplicate_source_ids": duplicate_ids,
        "cross_split_source_ids": cross_split_ids,
        "missing_or_invalid_g_r_source_ids": missing_or_invalid_gr,
        "matches_pinned_curated_candidate": expected_ok,
    }
    if not expected_ok:
        raise RuntimeError(
            "Curated cohort does not match the previously audited source-ID manifest. "
            f"Counts={counts}; hashes={hashes}"
        )
    return curated, audit


def band_features(t: np.ndarray, y: np.ndarray, e: np.ndarray, prefix: str) -> dict[str, float]:
    n = len(t)
    if n == 0:
        return {}
    median = float(np.median(y))
    centered = y - median
    gaps = np.diff(t)
    q05, q25, q75, q95, q01, q99 = np.percentile(y, [5, 25, 75, 95, 1, 99])
    variance = float(np.var(centered))
    weights = 1.0 / np.square(e)
    weights = np.clip(weights, 0, np.nanpercentile(weights, 99) if np.isfinite(weights).any() else 1.0)
    wsum = float(np.sum(weights))
    weighted_mean = float(np.sum(weights * y) / wsum) if wsum > 0 else median
    weighted_var = float(np.sum(weights * np.square(y - weighted_mean)) / wsum) if wsum > 0 else variance
    normalized = centered / np.sqrt(np.square(e) + variance + 1e-12)
    eta = float(np.sum(np.square(np.diff(centered))) / ((n - 1) * variance)) if n > 1 and variance > 0 else np.nan
    slope = float(np.polyfit(t - np.median(t), centered, 1)[0]) if n > 2 else np.nan
    result = {
        f"{prefix}_nobs": float(n),
        f"{prefix}_baseline_days": float(t.max() - t.min()) if n > 1 else 0.0,
        f"{prefix}_std": float(np.std(centered)),
        f"{prefix}_mad": float(np.median(np.abs(centered - np.median(centered)))),
        f"{prefix}_iqr": float(q75 - q25),
        f"{prefix}_amp_p95_p05": float(q95 - q05),
        f"{prefix}_amp_p99_p01": float(q99 - q01),
        f"{prefix}_skew": float(skew(centered, bias=False)) if n > 2 else np.nan,
        f"{prefix}_kurtosis": float(kurtosis(centered, fisher=True, bias=False)) if n > 3 else np.nan,
        f"{prefix}_median_error": float(np.median(e)),
        f"{prefix}_mean_error": float(np.mean(e)),
        f"{prefix}_weighted_std": math.sqrt(max(weighted_var, 0.0)),
        f"{prefix}_reduced_chi2": float(np.mean(np.square((y - weighted_mean) / e))),
        f"{prefix}_eta": eta,
        f"{prefix}_linear_slope": slope,
        f"{prefix}_median_abs_diff": float(np.median(np.abs(np.diff(centered)))) if n > 1 else np.nan,
        f"{prefix}_median_cadence": float(np.median(gaps)) if len(gaps) else np.nan,
        f"{prefix}_p90_gap": float(np.percentile(gaps, 90)) if len(gaps) else np.nan,
        f"{prefix}_max_gap": float(np.max(gaps)) if len(gaps) else np.nan,
        f"{prefix}_stetson_k": float(np.mean(np.abs(normalized)) / np.sqrt(np.mean(np.square(normalized)))) if np.mean(np.square(normalized)) > 0 else np.nan,
        f"{prefix}_median_mag_diagnostic": median,
    }
    return result


def estimate_period(t: np.ndarray, y: np.ndarray, e: np.ndarray) -> tuple[float, float]:
    """Estimate a coarse weighted Lomb-Scargle period on a fixed log-frequency grid."""
    if len(t) < 40 or float(t.max() - t.min()) < 10:
        return np.nan, np.nan
    try:
        order = np.argsort(t, kind="stable")
        t, y, e = t[order], y[order], e[order]
        if len(t) > 256:
            sample = np.linspace(0, len(t) - 1, 256, dtype=int)
            t, y, e = t[sample], y[sample], e[sample]
        unique_t = np.unique(t)
        if len(unique_t) < 20:
            return np.nan, np.nan
        cadence = float(np.median(np.diff(unique_t)))
        baseline = float(t.max() - t.min())
        if cadence <= 0 or baseline <= 0:
            return np.nan, np.nan
        min_frequency = max(1.0 / 1000.0, 1.0 / (2.0 * baseline))
        max_frequency = min(1.0 / 0.1, 0.5 / cadence)
        if max_frequency <= min_frequency:
            return np.nan, np.nan
        frequencies = np.geomspace(min_frequency, max_frequency, 128)
        weights = 1.0 / np.square(np.maximum(e, 1e-6))
        weights /= max(float(np.median(weights)), 1e-12)
        weights = np.clip(weights, 1e-3, 1e3)
        power = lombscargle(
            t - t.min(),
            y,
            2.0 * np.pi * frequencies,
            weights=weights,
            floating_mean=True,
            normalize="normalize",
        )
        if len(power) == 0 or not np.isfinite(power).any():
            return np.nan, np.nan
        index = int(np.nanargmax(power))
        return float(1.0 / frequencies[index]), float(power[index])
    except Exception:
        return np.nan, np.nan


def make_features(frame: pd.DataFrame, split: str) -> pd.DataFrame:
    records = []
    for index, row in enumerate(frame.to_dict("records")):
        bands = row["bands_data"]
        g = valid_band_arrays(bands.get("g"))
        r = valid_band_arrays(bands.get("r"))
        if g is None or r is None:
            raise RuntimeError("Curated row lost a required g/r band.")
        gt, gy, ge = g
        rt, ry, re = r
        features = {}
        features.update(band_features(gt, gy, ge, "g"))
        features.update(band_features(rt, ry, re, "r"))
        gp = float(np.median(gy))
        rp = float(np.median(ry))
        g_amp = float(np.percentile(gy, 95) - np.percentile(gy, 5))
        r_amp = float(np.percentile(ry, 95) - np.percentile(ry, 5))
        features["g_r_color_median"] = gp - rp
        features["g_r_amplitude_ratio"] = g_amp / (r_amp + 1e-8)
        features["g_r_nobs_ratio"] = len(gt) / max(len(rt), 1)
        features["g_r_baseline_ratio"] = (gt.max() - gt.min()) / max(rt.max() - rt.min(), 1e-8)
        period_est, period_power = estimate_period(rt, ry, re)
        features["r_period_ls_days"] = period_est
        features["r_period_ls_power"] = period_power
        catalog_period = float(row["period"])
        features["catalog_period_diagnostic"] = catalog_period
        features["sourceid"] = str(row["sourceid"])
        features["class_str"] = str(row["class_str"])
        features["split"] = split
        records.append(features)
        if (index + 1) % 500 == 0:
            print(f"Feature extraction {split}: {index + 1}/{len(frame)}", flush=True)
    return pd.DataFrame(records)


def feature_columns(frame: pd.DataFrame) -> list[str]:
    excluded = {"sourceid", "class_str", "split", "catalog_period_diagnostic",
                "g_median_mag_diagnostic", "r_median_mag_diagnostic"}
    return [name for name in frame.columns if name not in excluded]


def temperature_fit(probabilities: np.ndarray, labels: np.ndarray) -> float:
    clipped = np.clip(probabilities, 1e-12, 1.0)
    logp = np.log(clipped)
    def objective(log_temperature: float) -> float:
        temperature = math.exp(log_temperature)
        scaled = softmax(logp / temperature, axis=1)
        return float(log_loss(labels, scaled, labels=np.arange(probabilities.shape[1])))
    result = minimize_scalar(objective, bounds=(-2.3, 2.3), method="bounded")
    return float(math.exp(result.x))


def temperature_transform(probabilities: np.ndarray, temperature: float) -> np.ndarray:
    return softmax(np.log(np.clip(probabilities, 1e-12, 1.0)) / temperature, axis=1)


def calibration_metrics(labels: np.ndarray, probabilities: np.ndarray, class_names: list[str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    confidence = np.max(probabilities, axis=1)
    prediction = np.argmax(probabilities, axis=1)
    correct = (prediction == labels).astype(float)
    bins = np.linspace(0.0, 1.0, 11)
    reliability = []
    ece = 0.0
    for lower, upper in zip(bins[:-1], bins[1:]):
        mask = (confidence >= lower) & (confidence < upper if upper < 1 else confidence <= upper)
        count = int(mask.sum())
        if count:
            mean_conf = float(np.mean(confidence[mask]))
            accuracy = float(np.mean(correct[mask]))
            ece += count / len(labels) * abs(mean_conf - accuracy)
        else:
            mean_conf, accuracy = np.nan, np.nan
        reliability.append({"lower": float(lower), "upper": float(upper), "count": count,
                            "mean_confidence": mean_conf, "accuracy": accuracy})
    one_hot = np.eye(probabilities.shape[1])[labels]
    classwise = {}
    for class_index, class_name in enumerate(class_names):
        class_confidence = probabilities[:, class_index]
        class_truth = one_hot[:, class_index]
        class_ece = 0.0
        for lower, upper in zip(bins[:-1], bins[1:]):
            mask = (class_confidence >= lower) & (class_confidence < upper if upper < 1 else class_confidence <= upper)
            count = int(mask.sum())
            if count:
                class_ece += count / len(labels) * abs(float(np.mean(class_confidence[mask])) - float(np.mean(class_truth[mask])))
        classwise[class_name] = {
            "one_vs_rest_brier": float(np.mean(np.square(class_confidence - class_truth))),
            "one_vs_rest_ece": float(class_ece),
        }
    metrics = {
        "log_loss": float(log_loss(labels, probabilities, labels=np.arange(probabilities.shape[1]))),
        "multiclass_brier": float(np.mean(np.sum(np.square(probabilities - one_hot), axis=1))),
        "top_label_ece": float(ece),
        "classwise_calibration": classwise,
    }
    return metrics, reliability


def wilson_upper(errors: int, count: int, z: float = 1.96) -> float:
    if count <= 0:
        return 1.0
    p = errors / count
    denom = 1 + z * z / count
    center = p + z * z / (2 * count)
    margin = z * math.sqrt((p * (1 - p) + z * z / (4 * count)) / count)
    return min(1.0, (center + margin) / denom)


def choose_abstention_threshold(labels: np.ndarray, probabilities: np.ndarray,
                                target_risk: float = 0.05) -> dict[str, Any]:
    confidence = np.max(probabilities, axis=1)
    predictions = np.argmax(probabilities, axis=1)
    best = None
    curve = []
    for threshold in np.round(np.arange(0.50, 1.00, 0.01), 2):
        accepted = confidence >= threshold
        count = int(accepted.sum())
        errors = int(np.sum(predictions[accepted] != labels[accepted]))
        risk = errors / count if count else None
        upper = wilson_upper(errors, count) if count else 1.0
        coverage = count / len(labels)
        curve.append({"threshold": float(threshold), "accepted": count,
                      "coverage": float(coverage), "risk": risk,
                      "risk_wilson_95_upper": float(upper)})
        if count and upper <= target_risk and (best is None or coverage > best["coverage"]):
            best = {"threshold": float(threshold), "accepted": count,
                    "coverage": float(coverage), "risk": float(risk),
                    "risk_wilson_95_upper": float(upper)}
    return {"target_risk": target_risk, "selected_policy": best, "curve": curve}


def split_conformal(labels: np.ndarray, calibration_probabilities: np.ndarray,
                    test_probabilities: np.ndarray, alpha: float = 0.10) -> dict[str, Any]:
    scores = 1.0 - calibration_probabilities[np.arange(len(labels)), labels]
    rank = int(math.ceil((len(scores) + 1) * (1.0 - alpha)))
    q = float(np.sort(scores)[min(max(rank - 1, 0), len(scores) - 1)])
    prediction_sets = test_probabilities >= (1.0 - q)
    # The true labels are supplied by the caller for coverage calculation.
    return {"alpha": alpha, "calibration_n": len(labels), "quantile": q,
            "threshold": 1.0 - q, "prediction_sets": prediction_sets}


def evaluate_model(model: Any, X: pd.DataFrame, y: np.ndarray,
                   class_names: list[str]) -> tuple[dict[str, Any], list[dict[str, Any]], np.ndarray]:
    probabilities = model.predict_proba(X)
    predictions = np.argmax(probabilities, axis=1)
    calibration, reliability = calibration_metrics(y, probabilities, class_names)
    metrics = {
        "n": len(y),
        "accuracy": float(accuracy_score(y, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(y, predictions)),
        "macro_f1": float(f1_score(y, predictions, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y, predictions, average="weighted", zero_division=0)),
        **calibration,
        "per_class": classification_report(y, predictions, labels=np.arange(len(class_names)),
                                           target_names=class_names, output_dict=True,
                                           zero_division=0),
        "confusion_matrix": confusion_matrix(y, predictions, labels=np.arange(len(class_names))).tolist(),
    }
    return metrics, reliability, probabilities


def bootstrap_macro_f1(labels: np.ndarray, predictions: np.ndarray,
                       repeats: int = 300) -> dict[str, float]:
    rng = np.random.default_rng(RANDOM_STATE)
    values = []
    for _ in range(repeats):
        indices = rng.integers(0, len(labels), len(labels))
        values.append(f1_score(labels[indices], predictions[indices],
                               average="macro", zero_division=0))
    return {"lower_95": float(np.percentile(values, 2.5)),
            "median": float(np.percentile(values, 50)),
            "upper_95": float(np.percentile(values, 97.5)),
            "bootstrap_repeats": repeats}


def shap_diagnostics(model: Any, X_test: pd.DataFrame, y_test: np.ndarray,
                     model_name: str, out_dir: Path) -> dict[str, Any]:
    try:
        import shap
        sample = X_test.sample(min(300, len(X_test)), random_state=RANDOM_STATE)
        explainer = shap.TreeExplainer(model)
        values = explainer.shap_values(sample)
        if isinstance(values, list):
            array = np.stack([np.asarray(v) for v in values], axis=-1)
        else:
            array = np.asarray(values)
            if array.ndim == 2:
                array = array[:, :, None]
            elif array.ndim == 3 and array.shape[1] != sample.shape[1] and array.shape[2] == sample.shape[1]:
                array = np.transpose(array, (0, 2, 1))
        if array.ndim != 3 or array.shape[1] != sample.shape[1]:
            raise ValueError(f"Unexpected SHAP output shape: {array.shape}")
        importance = np.mean(np.abs(array), axis=(0, 2))
        importance_frame = pd.DataFrame({"feature": sample.columns, "mean_abs_shap": importance})
        importance_frame = importance_frame.sort_values("mean_abs_shap", ascending=False)
        importance_frame.to_csv(out_dir / f"{model_name}_shap_importance.csv", index=False)

        chunks = np.array_split(np.arange(len(sample)), 5)
        rankings = []
        for chunk in chunks:
            local = np.mean(np.abs(array[chunk]), axis=(0, 2))
            rankings.append(pd.Series(local, index=sample.columns).rank().to_numpy())
        correlations = []
        for i in range(len(rankings)):
            for j in range(i + 1, len(rankings)):
                correlations.append(float(spearmanr(rankings[i], rankings[j]).statistic))

        additivity = None
        try:
            if model_name == "xgboost":
                raw = model.predict(sample, output_margin=True)
            else:
                raw = model.booster_.predict(sample, raw_score=True)
            raw = np.asarray(raw)
            if raw.ndim == 1:
                raw = raw[:, None]
            expected = np.asarray(explainer.expected_value)
            if expected.ndim == 0:
                expected = np.repeat(expected, raw.shape[1])
            reconstructed = np.sum(array, axis=1) + expected.reshape(1, -1)
            if reconstructed.shape == raw.shape:
                additivity = float(np.mean(np.abs(reconstructed - raw)))
        except Exception:
            additivity = None

        top_features = importance_frame["feature"].head(5).tolist()
        baseline_pred = np.argmax(model.predict_proba(sample), axis=1)
        baseline_f1 = f1_score(y_test[sample.index.to_numpy()] if sample.index.dtype.kind in "iu" else y_test[:len(sample)],
                               baseline_pred, average="macro", zero_division=0)
        perturbation = {}
        for feature in top_features:
            altered = sample.copy()
            altered[feature] = np.random.default_rng(RANDOM_STATE).permutation(altered[feature].to_numpy())
            changed_pred = np.argmax(model.predict_proba(altered), axis=1)
            changed_f1 = f1_score(y_test[sample.index.to_numpy()] if sample.index.dtype.kind in "iu" else y_test[:len(sample)],
                                  changed_pred, average="macro", zero_division=0)
            perturbation[feature] = float(baseline_f1 - changed_f1)

        return {
            "status": "COMPUTED",
            "sample_n": len(sample),
            "mean_abs_additivity_residual": additivity,
            "median_pairwise_spearman_rank_correlation": float(np.median(correlations)) if correlations else None,
            "top_5_permutation_macro_f1_drop": perturbation,
            "interpretation_limit": "SHAP describes model behavior, not causal astrophysical mechanisms.",
        }
    except Exception as exc:
        return {"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}


def ood_metrics(id_scores: np.ndarray, ood_scores: np.ndarray) -> dict[str, Any]:
    labels = np.concatenate([np.zeros(len(id_scores), dtype=int), np.ones(len(ood_scores), dtype=int)])
    scores = np.concatenate([id_scores, ood_scores])
    return {"roc_auc": float(roc_auc_score(labels, scores)),
            "average_precision": float(average_precision_score(labels, scores)),
            "id_n": len(id_scores), "ood_n": len(ood_scores)}


def save_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(to_native(data), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    files = {}
    for name, expected_hash in EXPECTED_HASHES.items():
        path = args.data_dir / name
        if not path.is_file():
            raise FileNotFoundError(path)
        actual = sha256_file(path)
        if actual != expected_hash:
            raise RuntimeError(f"Source hash mismatch for {name}: {actual}")
        files[name] = {"bytes": path.stat().st_size, "sha256": actual}

    train_files = [args.data_dir / name for name in EXPECTED_HASHES if name.startswith("train-")]
    splits = {
        "train": read_parquet_rows(train_files),
        "validation": read_parquet_rows([args.data_dir / "validation-00000-of-00001.parquet"]),
        "test": read_parquet_rows([args.data_dir / "test-00000-of-00001.parquet"]),
        "anom": read_parquet_rows([args.data_dir / "anom-00000-of-00001.parquet"]),
    }
    raw_counts = {split: len(frame) for split, frame in splits.items()}
    curated, cohort_audit = quality_curate(splits)

    feature_frames = {
        split: make_features(frame, split)
        for split, frame in curated.items()
    }
    train_features = feature_frames["train"]
    val_features = feature_frames["validation"]
    test_features = feature_frames["test"]
    anom_features = feature_frames["anom"]
    columns = feature_columns(train_features)
    if columns != feature_columns(val_features) or columns != feature_columns(test_features):
        raise RuntimeError("Feature schema mismatch across ID splits.")

    # Reserve disjoint train-only subsets for fitting, temperature calibration,
    # abstention-policy selection and conformal calibration.
    pool, conformal = train_test_split(train_features, test_size=0.10, stratify=train_features["class_str"],
                                       random_state=42)
    pool, policy = train_test_split(pool, test_size=1 / 9, stratify=pool["class_str"], random_state=43)
    train_fit, calibration = train_test_split(pool, test_size=0.125, stratify=pool["class_str"], random_state=44)

    label_to_index = {name: i for i, name in enumerate(CLASSES)}
    def labels(frame: pd.DataFrame) -> np.ndarray:
        return frame["class_str"].map(label_to_index).to_numpy(dtype=int)

    X_train = train_fit[columns]
    y_train = labels(train_fit)
    X_cal = calibration[columns]
    y_cal = labels(calibration)
    X_policy = policy[columns]
    y_policy = labels(policy)
    X_conformal = conformal[columns]
    y_conformal = labels(conformal)
    X_val = val_features[columns]
    y_val = labels(val_features)
    X_test = test_features[columns]
    y_test = labels(test_features)
    X_anom = anom_features[columns]

    counts = np.bincount(y_train, minlength=len(CLASSES))
    class_weight = {i: len(y_train) / (len(CLASSES) * max(counts[i], 1)) for i in range(len(CLASSES))}
    sample_weight = np.asarray([class_weight[i] for i in y_train])

    models = {
        "xgboost": XGBClassifier(
            n_estimators=400, max_depth=4, learning_rate=0.05,
            subsample=0.85, colsample_bytree=0.85, min_child_weight=2,
            reg_lambda=1.0, objective="multi:softprob", num_class=len(CLASSES),
            eval_metric="mlogloss", tree_method="hist", n_jobs=4,
            random_state=RANDOM_STATE,
        ),
        "lightgbm": LGBMClassifier(
            n_estimators=400, num_leaves=15, learning_rate=0.05,
            max_depth=-1, subsample=0.85, colsample_bytree=0.85,
            min_child_samples=20, reg_lambda=1.0, objective="multiclass",
            subsample_freq=1, n_jobs=4, random_state=RANDOM_STATE, verbosity=-1,
        ),
    }

    summary = {
        "status": "RESEARCH_ONLY",
        "source": "StarEmbed/ZTF_40k",
        "source_revision": EXPECTED_REVISION,
        "source_license_declared": "MIT",
        "source_labels": "CSDR1 catalogue labels; not per-object spectroscopic ground truth",
        "known_lineage_blocker": "Paper/dataset card describe ZTF DR23; public query_csdr1_from_ztf.py uses ztf_dr14. The released-file generation path remains unconfirmed.",
        "time_basis_limit": "Source MJD is exposure-start time; time scale and heliocentric correction are not established. No conversion to DR24 HMJD is applied.",
        "raw_rows_by_split": raw_counts,
        "cohort_audit": cohort_audit,
        "feature_count": len(columns),
        "feature_names": columns,
        "model_results": {},
        "promotion_status": "BLOCKED_PENDING_SOURCE_LINEAGE_AND_EXTERNAL_REVIEW",
        "scientific_limits": [
            "This benchmark covers seven periodic-variable classes only.",
            "The anomaly split is a known-class OOD experiment, not astrophysical anomaly ground truth.",
            "No DR24 transfer claim is made.",
            "The frozen v0.2.0 baseline is not modified.",
        ],
    }

    for model_name, model in models.items():
        model.fit(X_train, y_train, sample_weight=sample_weight)
        val_metrics, _, val_prob = evaluate_model(model, X_val, y_val, CLASSES)
        cal_prob = model.predict_proba(X_cal)
        temperature = temperature_fit(cal_prob, y_cal)
        policy_prob = temperature_transform(model.predict_proba(X_policy), temperature)
        test_prob_raw = model.predict_proba(X_test)
        test_prob = temperature_transform(test_prob_raw, temperature)
        conformal_prob = temperature_transform(model.predict_proba(X_conformal), temperature)
        anom_prob = temperature_transform(model.predict_proba(X_anom), temperature)

        test_pred = np.argmax(test_prob, axis=1)
        raw_test_metrics, _, _ = evaluate_model(
            _ProbabilityModel(test_prob_raw), X_test, y_test, CLASSES
        )
        test_metrics, reliability, _ = evaluate_model(
            _ProbabilityModel(test_prob), X_test, y_test, CLASSES
        )
        policy_result = choose_abstention_threshold(y_policy, policy_prob, target_risk=0.05)
        conformal_result = split_conformal(y_conformal, conformal_prob, test_prob, alpha=0.10)
        conformal_sets = conformal_result.pop("prediction_sets")
        conformal_covered = conformal_sets[np.arange(len(y_test)), y_test]
        conformal_result["test_coverage"] = float(np.mean(conformal_covered))
        conformal_result["mean_set_size"] = float(np.mean(np.sum(conformal_sets, axis=1)))
        conformal_result["singleton_rate"] = float(np.mean(np.sum(conformal_sets, axis=1) == 1))

        id_ood_scores = 1.0 - np.max(test_prob, axis=1)
        anom_ood_scores = 1.0 - np.max(anom_prob, axis=1)
        maxprob_ood = ood_metrics(id_ood_scores, anom_ood_scores)
        entropy_id = -np.sum(test_prob * np.log(np.clip(test_prob, 1e-12, 1.0)), axis=1)
        entropy_ood = -np.sum(anom_prob * np.log(np.clip(anom_prob, 1e-12, 1.0)), axis=1)
        entropy_ood_metrics = ood_metrics(entropy_id, entropy_ood)

        imputer = SimpleImputer(strategy="median")
        scaler = RobustScaler()
        iso = IsolationForest(n_estimators=300, contamination="auto",
                              random_state=RANDOM_STATE, n_jobs=4)
        X_train_imp = imputer.fit_transform(X_train)
        X_test_imp = imputer.transform(X_test)
        X_anom_imp = imputer.transform(X_anom)
        X_train_scaled = scaler.fit_transform(X_train_imp)
        X_test_scaled = scaler.transform(X_test_imp)
        X_anom_scaled = scaler.transform(X_anom_imp)
        iso.fit(X_train_scaled)
        iso_metrics = ood_metrics(-iso.decision_function(X_test_scaled),
                                  -iso.decision_function(X_anom_scaled))

        model_path = args.output_dir / f"{model_name}.joblib"
        import joblib
        joblib.dump(model, model_path)
        model_hash = sha256_file(model_path)
        model_path.unlink(missing_ok=True)

        shap_result = shap_diagnostics(model, X_test, y_test, model_name, args.output_dir)

        summary["model_results"][model_name] = {
            "model_sha256": model_hash,
            "temperature": temperature,
            "validation_metrics": val_metrics,
            "raw_test_metrics": raw_test_metrics,
            "calibrated_test_metrics": test_metrics,
            "test_metrics": test_metrics,
            "test_macro_f1_bootstrap_95": bootstrap_macro_f1(y_test, test_pred),
            "abstention_policy": policy_result,
            "split_conformal": conformal_result,
            "known_ood_diagnostics": {
                "max_probability": maxprob_ood,
                "entropy": entropy_ood_metrics,
                "isolation_forest": iso_metrics,
                "interpretation": "Known-class OOD only; not evidence of novel astrophysical anomaly discovery.",
            },
            "shap": shap_result,
        }

        pd.DataFrame(test_metrics["confusion_matrix"], index=CLASSES, columns=CLASSES).to_csv(
            args.output_dir / f"{model_name}_confusion_matrix.csv"
        )
        pd.DataFrame(test_metrics["per_class"]).T.to_csv(
            args.output_dir / f"{model_name}_per_class_metrics.csv"
        )
        pd.DataFrame(reliability).to_csv(
            args.output_dir / f"{model_name}_reliability_bins.csv", index=False
        )
        pd.DataFrame(policy_result["curve"]).to_csv(
            args.output_dir / f"{model_name}_risk_coverage.csv", index=False
        )

    summary["environment"] = {
        "python": sys.version,
        "platform": platform.platform(),
        "packages": {},
        "random_state": RANDOM_STATE,
        "compute": "CPU only; no GPU or Fortran extension",
    }
    for package in ["numpy", "pandas", "scipy", "scikit-learn", "xgboost", "lightgbm", "pyarrow", "astropy", "shap"]:
        try:
            summary["environment"]["packages"][package] = version(package)
        except PackageNotFoundError:
            summary["environment"]["packages"][package] = None

    feature_schema = {
        "schema_id": "star_embed_periodic_lightcurve_features_v1",
        "class_order": CLASSES,
        "features": columns,
        "source_bands": ["g", "r"],
        "excluded_bands": ["i"],
        "time_handling": "relative time differences only; no absolute-time feature; no DR24 HMJD conversion",
        "catalog_period_used_as_feature": False,
    }
    schema_text = json.dumps(feature_schema, sort_keys=True, separators=(",", ":"))
    feature_schema["sha256"] = hashlib.sha256(schema_text.encode("utf-8")).hexdigest()
    save_json(args.output_dir / "feature_schema.json", feature_schema)
    save_json(args.output_dir / "summary.json", summary)
    save_json(args.output_dir / "source_manifest.json", {
        "dataset": "StarEmbed/ZTF_40k",
        "revision": EXPECTED_REVISION,
        "files": files,
        "cohort_audit": cohort_audit,
        "no_raw_data_or_model_weights_uploaded": True,
    })
    print(json.dumps(to_native({
        "source_rows": raw_counts,
        "curated_rows": cohort_audit["eligible_rows_by_split"],
        "models": {name: {
            "macro_f1": values["test_metrics"]["macro_f1"],
            "balanced_accuracy": values["test_metrics"]["balanced_accuracy"],
            "log_loss": values["test_metrics"]["log_loss"],
            "temperature": values["temperature"],
            "shap_status": values["shap"]["status"],
        } for name, values in summary["model_results"].items()},
        "promotion_status": summary["promotion_status"],
    }), indent=2))


class _ProbabilityModel:
    def __init__(self, probabilities: np.ndarray):
        self.probabilities = probabilities

    def predict_proba(self, _X: pd.DataFrame) -> np.ndarray:
        return self.probabilities


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=UserWarning)
    main()
