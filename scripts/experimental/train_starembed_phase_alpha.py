"""Train bounded experimental StarEmbed classifiers with leakage and calibration controls.

The experiment preserves the publisher's splits, excludes duplicate and
cross-split source IDs, and keeps all source-derived raw data out of Git.
It does not change the frozen v0.2.0 baseline.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import urllib.request
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.special import softmax
from scipy.stats import spearmanr
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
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
from sklearn.utils.class_weight import compute_sample_weight

CLASS_ORDER = ["EA", "EW", "LPV", "RRab", "RRc", "RRd", "RS CVn"]
CLASS_TO_INDEX = {name: index for index, name in enumerate(CLASS_ORDER)}
OOD_CLASSES = {
    "ACEP", "Beta_Lyrae", "Blazhko", "Cep-II", "EA_UP",
    "ELL", "HADS", "Hump", "LADS", "PCEB",
}
EXPECTED_COUNTS = {"train": 27996, "validation": 3967, "test": 7953, "anom": 1039}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_source_manifest(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != "phase-alpha-starembed-source-v1":
        raise ValueError("Unsupported StarEmbed source manifest schema.")
    if manifest["source"]["revision"] != "33046797fb619f93a991aa4e38a9dc36f27e2d24":
        raise ValueError("Unexpected StarEmbed dataset revision.")
    for item in manifest.get("files", []):
        digest = item.get("sha256", "")
        if len(digest) != 64 or any(character not in "0123456789abcdef" for character in digest):
            raise ValueError(f"Invalid SHA-256 declaration for {item.get('path')}.")
    if len(manifest.get("files", [])) != 5:
        raise ValueError("StarEmbed source manifest must pin exactly five Parquet files.")
    return manifest


def download_pinned_files(manifest: dict[str, Any], data_dir: Path) -> dict[str, str]:
    data_dir.mkdir(parents=True, exist_ok=True)
    revision = manifest["source"]["revision"]
    hashes: dict[str, str] = {}
    for spec in manifest["files"]:
        path = data_dir / Path(spec["path"]).name
        if path.exists() and sha256_file(path) == spec["sha256"]:
            hashes[spec["path"]] = spec["sha256"]
            continue
        url = (
            "https://huggingface.co/datasets/StarEmbed/ZTF_40k/resolve/"
            f"{revision}/{spec['path']}?download=true"
        )
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "ztf-classifier-phase-alpha/1.0"},
        )
        temporary = path.with_suffix(path.suffix + ".partial")
        with urllib.request.urlopen(request, timeout=180) as response, temporary.open("wb") as stream:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                stream.write(chunk)
        actual = sha256_file(temporary)
        if actual != spec["sha256"]:
            temporary.unlink(missing_ok=True)
            raise ValueError(
                f"SHA-256 mismatch for {spec['path']}: expected {spec['sha256']}, got {actual}"
            )
        if temporary.stat().st_size != spec["size_bytes"]:
            temporary.unlink(missing_ok=True)
            raise ValueError(f"Size mismatch for {spec['path']}.")
        temporary.replace(path)
        hashes[spec["path"]] = actual
    return hashes


def load_publisher_splits(manifest: dict[str, Any], data_dir: Path) -> dict[str, pd.DataFrame]:
    specs = {Path(item["path"]).name: item for item in manifest["files"]}
    split_files = {
        "train": ["train-00000-of-00002.parquet", "train-00001-of-00002.parquet"],
        "validation": ["validation-00000-of-00001.parquet"],
        "test": ["test-00000-of-00001.parquet"],
        "anom": ["anom-00000-of-00001.parquet"],
    }
    result: dict[str, pd.DataFrame] = {}
    for split, names in split_files.items():
        frames = [pd.read_parquet(data_dir / name, engine="pyarrow") for name in names]
        result[split] = pd.concat(frames, ignore_index=True)
    return result


def valid_band_arrays(band: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
    if not isinstance(band, dict):
        return None
    try:
        times = np.asarray(band["mjd"], dtype=float)
        mags = np.asarray(band["target"], dtype=float)
        errors = np.asarray(band["past_feat_dynamic_real"], dtype=float)
    except (KeyError, TypeError, ValueError):
        return None
    if not (len(times) == len(mags) == len(errors)):
        return None
    mask = np.isfinite(times) & np.isfinite(mags) & np.isfinite(errors) & (errors > 0)
    if not mask.any():
        return None
    times, mags, errors = times[mask], mags[mask], errors[mask]
    order = np.argsort(times, kind="mergesort")
    return times[order], mags[order], errors[order]


def band_features(prefix: str, band: tuple[np.ndarray, np.ndarray, np.ndarray]) -> dict[str, float]:
    times, mags, errors = band
    n = len(mags)
    median = float(np.median(mags))
    mean = float(np.mean(mags))
    std = float(np.std(mags, ddof=1)) if n > 1 else 0.0
    mad = float(np.median(np.abs(mags - median)))
    q05, q25, q75, q95 = np.quantile(mags, [0.05, 0.25, 0.75, 0.95])
    if std > 0:
        centered = (mags - mean) / std
        skew = float(np.mean(centered ** 3))
        kurtosis = float(np.mean(centered ** 4) - 3.0)
    else:
        skew = 0.0
        kurtosis = 0.0
    intervals = np.diff(times)
    intervals = intervals[intervals > 0]
    baseline = float(times[-1] - times[0]) if n > 1 else 0.0
    median_cadence = float(np.median(intervals)) if len(intervals) else 0.0
    mean_cadence = float(np.mean(intervals)) if len(intervals) else 0.0
    std_cadence = float(np.std(intervals)) if len(intervals) > 1 else 0.0
    max_cadence = float(np.max(intervals)) if len(intervals) else 0.0
    slope = 0.0
    if n > 1 and np.var(times) > 0:
        slope = float(np.polyfit(times - np.mean(times), mags, 1)[0])
    residual = mags - median
    normalized_residual = np.abs(residual) / errors
    chi2_red = float(np.mean((residual / errors) ** 2))
    abs_diff = np.abs(np.diff(mags))
    return {
        f"{prefix}_n_obs": float(n),
        f"{prefix}_baseline": baseline,
        f"{prefix}_mag_mean": mean,
        f"{prefix}_mag_median": median,
        f"{prefix}_mag_std": std,
        f"{prefix}_mag_mad": mad,
        f"{prefix}_mag_iqr": float(q75 - q25),
        f"{prefix}_mag_q05": float(q05),
        f"{prefix}_mag_q95": float(q95),
        f"{prefix}_mag_amp90": float(q95 - q05),
        f"{prefix}_mag_skew": skew,
        f"{prefix}_mag_kurtosis": kurtosis,
        f"{prefix}_magerr_median": float(np.median(errors)),
        f"{prefix}_magerr_mean": float(np.mean(errors)),
        f"{prefix}_normalized_residual_median": float(np.median(normalized_residual)),
        f"{prefix}_chi2_red": chi2_red,
        f"{prefix}_median_cadence": median_cadence,
        f"{prefix}_mean_cadence": mean_cadence,
        f"{prefix}_std_cadence": std_cadence,
        f"{prefix}_max_cadence": max_cadence,
        f"{prefix}_cadence_ratio": (max_cadence / median_cadence) if median_cadence > 0 else 0.0,
        f"{prefix}_slope_per_day": slope,
        f"{prefix}_median_abs_diff": float(np.median(abs_diff)) if len(abs_diff) else 0.0,
    }


def extract_features(row: dict[str, Any]) -> dict[str, float] | None:
    bands = row.get("bands_data")
    if not isinstance(bands, dict):
        return None
    g = valid_band_arrays(bands.get("g"))
    r = valid_band_arrays(bands.get("r"))
    if g is None or r is None or len(g[1]) + len(r[1]) < 32:
        return None
    features = {}
    features.update(band_features("g", g))
    features.update(band_features("r", r))
    features.update({
        "g_minus_r_median": features["g_mag_median"] - features["r_mag_median"],
        "g_minus_r_mean": features["g_mag_mean"] - features["r_mag_mean"],
        "g_r_std_ratio": features["g_mag_std"] / max(features["r_mag_std"], 1e-8),
        "g_r_amp90_ratio": features["g_mag_amp90"] / max(features["r_mag_amp90"], 1e-8),
        "g_r_n_obs_ratio": features["g_n_obs"] / max(features["r_n_obs"], 1.0),
        "g_r_baseline_diff": features["g_baseline"] - features["r_baseline"],
    })
    if not all(math.isfinite(value) for value in features.values()):
        raise ValueError(f"Non-finite engineered feature for {row.get('sourceid')}.")
    return features


def curate_splits(splits: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], dict[str, Any]]:
    locations: dict[str, set[str]] = defaultdict(set)
    duplicate_ids: set[str] = set()
    for split, frame in splits.items():
        if "sourceid" not in frame.columns:
            raise ValueError(f"{split} split is missing sourceid.")
        duplicate_ids.update(
            frame.loc[frame["sourceid"].duplicated(keep=False), "sourceid"].dropna().astype(str)
        )
        for sourceid in frame["sourceid"].dropna().astype(str).unique():
            locations[sourceid].add(split)
    cross_split_ids = {sourceid for sourceid, names in locations.items() if len(names) > 1}
    excluded_ids = duplicate_ids | cross_split_ids

    curated: dict[str, pd.DataFrame] = {}
    quality: dict[str, Any] = {}
    for split, frame in splits.items():
        rows = []
        counts = Counter()
        for row in frame.to_dict(orient="records"):
            sourceid = row.get("sourceid")
            if sourceid is None or pd.isna(sourceid):
                counts["missing_sourceid"] += 1
                continue
            sourceid = str(sourceid)
            if sourceid in excluded_ids:
                counts["duplicate_or_cross_split_sourceid"] += 1
                continue
            label = row.get("class_str")
            if split == "anom":
                if label not in OOD_CLASSES:
                    counts["invalid_ood_taxonomy"] += 1
                    continue
            elif label not in CLASS_TO_INDEX:
                counts["invalid_in_distribution_taxonomy"] += 1
                continue
            try:
                period = float(row.get("period"))
                ra = float(row.get("ra"))
                dec = float(row.get("dec"))
            except (TypeError, ValueError):
                counts["invalid_metadata"] += 1
                continue
            if not (math.isfinite(period) and period > 0 and math.isfinite(ra) and 0 <= ra < 360 and math.isfinite(dec) and -90 <= dec <= 90):
                counts["invalid_metadata"] += 1
                continue
            features = extract_features(row)
            if features is None:
                counts["invalid_or_insufficient_gr_photometry"] += 1
                continue
            rows.append({"sourceid": sourceid, "class_str": label, **features})
            counts["eligible"] += 1
        curated[split] = pd.DataFrame(rows)
        quality[split] = {
            "source_rows": int(len(frame)),
            "eligible_rows": int(len(rows)),
            "eligible_class_counts": dict(sorted(Counter(row["class_str"] for row in rows).items())),
            "quality_exclusions": dict(sorted(counts.items())),
            "sourceid_sha256": hashlib.sha256(
                "\n".join(sorted(row["sourceid"] for row in rows)).encode("utf-8")
            ).hexdigest(),
        }

    overlaps = {}
    for left, right in [("train", "validation"), ("train", "test"), ("validation", "test")]:
        left_ids = set(curated[left]["sourceid"])
        right_ids = set(curated[right]["sourceid"])
        overlaps[f"{left}__{right}"] = sorted(left_ids & right_ids)
        if overlaps[f"{left}__{right}"]:
            raise ValueError(f"Curated source-ID leakage remains between {left} and {right}.")
    quality["duplicate_source_ids"] = len(duplicate_ids)
    quality["cross_split_source_ids"] = len(cross_split_ids)
    quality["excluded_unique_source_ids"] = len(excluded_ids)
    quality["sourceid_split_overlaps"] = overlaps

    actual = {split: len(frame) for split, frame in curated.items()}
    if actual != EXPECTED_COUNTS:
        raise ValueError(
            f"Curated cohort does not match the pinned audit counts. Expected {EXPECTED_COUNTS}; got {actual}."
        )
    return curated, quality


def calibration_temperature(probabilities: np.ndarray, y_true: np.ndarray) -> float:
    probabilities = np.clip(probabilities, 1e-12, 1.0)
    logits = np.log(probabilities)

    def objective(log_temperature: float) -> float:
        temperature = float(np.exp(log_temperature))
        scaled = softmax(logits / temperature, axis=1)
        return float(log_loss(y_true, scaled, labels=np.arange(probabilities.shape[1])))

    result = minimize_scalar(objective, bounds=(-3.0, 3.0), method="bounded")
    if not result.success or not math.isfinite(float(result.fun)):
        raise RuntimeError("Temperature calibration failed.")
    return float(np.exp(result.x))


def apply_temperature(probabilities: np.ndarray, temperature: float) -> np.ndarray:
    return softmax(np.log(np.clip(probabilities, 1e-12, 1.0)) / temperature, axis=1)


def expected_calibration_error(y_true: np.ndarray, probabilities: np.ndarray, bins: int = 15) -> float:
    confidence = probabilities.max(axis=1)
    predictions = probabilities.argmax(axis=1)
    correct = (predictions == y_true).astype(float)
    edges = np.linspace(0.0, 1.0, bins + 1)
    error = 0.0
    for index in range(bins):
        mask = (confidence >= edges[index]) & (
            confidence < edges[index + 1] if index < bins - 1 else confidence <= edges[index + 1]
        )
        if mask.any():
            error += float(mask.mean()) * abs(float(correct[mask].mean()) - float(confidence[mask].mean()))
    return error


def classification_metrics(y_true: np.ndarray, probabilities: np.ndarray) -> dict[str, Any]:
    predictions = probabilities.argmax(axis=1)
    one_hot = np.eye(len(CLASS_ORDER))[y_true]
    return {
        "accuracy": float(accuracy_score(y_true, predictions)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, predictions)),
        "macro_f1": float(f1_score(y_true, predictions, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, predictions, average="weighted", zero_division=0)),
        "log_loss": float(log_loss(y_true, probabilities, labels=np.arange(len(CLASS_ORDER)))),
        "multiclass_brier": float(np.mean(np.sum((probabilities - one_hot) ** 2, axis=1))),
        "ece_15_bins": expected_calibration_error(y_true, probabilities, bins=15),
        "classification_report": classification_report(
            y_true, predictions, labels=np.arange(len(CLASS_ORDER)),
            target_names=CLASS_ORDER, output_dict=True, zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(
            y_true, predictions, labels=np.arange(len(CLASS_ORDER))
        ).tolist(),
    }


def abstention_metrics(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    validation_probabilities: np.ndarray,
) -> dict[str, Any]:
    validation_confidence = validation_probabilities.max(axis=1)
    test_confidence = probabilities.max(axis=1)
    predictions = probabilities.argmax(axis=1)
    result = {}
    for target_coverage in (0.9, 0.8, 0.7):
        accepted_count = max(1, int(math.ceil(target_coverage * len(validation_confidence))))
        threshold = float(np.sort(validation_confidence)[::-1][accepted_count - 1])
        accepted = test_confidence >= threshold
        result[str(target_coverage)] = {
            "validation_target_coverage": target_coverage,
            "validation_confidence_threshold": threshold,
            "test_coverage": float(accepted.mean()),
            "test_accepted_count": int(accepted.sum()),
            "test_risk": None if not accepted.any() else float(1.0 - np.mean(predictions[accepted] == y_true[accepted])),
            "test_accuracy_when_accepted": None if not accepted.any() else float(accuracy_score(y_true[accepted], predictions[accepted])),
        }
    return result


def conformal_prediction_metrics(
    y_calibration: np.ndarray,
    p_calibration: np.ndarray,
    y_test: np.ndarray,
    p_test: np.ndarray,
    alphas: tuple[float, ...] = (0.05, 0.1, 0.2),
) -> dict[str, Any]:
    """Split-conformal prediction sets with a separate calibration subset."""
    row_index = np.arange(len(y_calibration))
    nonconformity = 1.0 - p_calibration[row_index, y_calibration]
    result = {}
    for alpha in alphas:
        quantile_level = min(
            1.0,
            math.ceil((len(nonconformity) + 1) * (1.0 - alpha)) / len(nonconformity),
        )
        quantile = float(np.quantile(nonconformity, quantile_level, method="higher"))
        prediction_sets = (1.0 - p_test) <= quantile
        covered = prediction_sets[np.arange(len(y_test)), y_test]
        set_sizes = prediction_sets.sum(axis=1)
        per_class = {}
        for class_index, class_name in enumerate(CLASS_ORDER):
            mask = y_test == class_index
            per_class[class_name] = (
                None if not mask.any() else float(covered[mask].mean())
            )
        result[str(alpha)] = {
            "target_miscoverage": alpha,
            "calibration_count": int(len(nonconformity)),
            "finite_sample_quantile_level": quantile_level,
            "nonconformity_quantile": quantile,
            "test_marginal_coverage": float(covered.mean()),
            "test_mean_prediction_set_size": float(set_sizes.mean()),
            "test_singleton_rate": float(np.mean(set_sizes == 1)),
            "test_empty_set_rate": float(np.mean(set_sizes == 0)),
            "test_per_class_coverage": per_class,
        }
    return {
        "method": "split_conformal_nonconformity_1_minus_calibrated_probability",
        "exchangeability_assumption": "The exchangeability assumption is required for the marginal coverage guarantee; it is not established across surveys or populations.",
        "results": result,
    }


def bootstrap_metric_intervals(
    y_true: np.ndarray,
    probabilities: np.ndarray,
    repetitions: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    labels = np.arange(probabilities.shape[1])
    values: dict[str, list[float]] = {
        "accuracy": [],
        "balanced_accuracy": [],
        "macro_f1": [],
        "log_loss": [],
        "multiclass_brier": [],
        "ece_15_bins": [],
    }
    for _ in range(repetitions):
        sample = rng.integers(0, len(y_true), size=len(y_true))
        y_sample = y_true[sample]
        p_sample = probabilities[sample]
        prediction = p_sample.argmax(axis=1)
        one_hot = np.eye(probabilities.shape[1])[y_sample]
        values["accuracy"].append(float(accuracy_score(y_sample, prediction)))
        values["balanced_accuracy"].append(
            float(balanced_accuracy_score(y_sample, prediction))
        )
        values["macro_f1"].append(
            float(f1_score(y_sample, prediction, labels=labels, average="macro", zero_division=0))
        )
        values["log_loss"].append(float(log_loss(y_sample, p_sample, labels=labels)))
        values["multiclass_brier"].append(
            float(np.mean(np.sum((p_sample - one_hot) ** 2, axis=1)))
        )
        values["ece_15_bins"].append(
            expected_calibration_error(y_sample, p_sample, bins=15)
        )
    return {
        metric: {
            "lower_95": float(np.quantile(samples, 0.025)),
            "upper_95": float(np.quantile(samples, 0.975)),
            "bootstrap_repetitions": repetitions,
            "seed": seed,
        }
        for metric, samples in values.items()
    }


def bootstrap_temperature_interval(
    probabilities: np.ndarray,
    y_true: np.ndarray,
    repetitions: int = 100,
    seed: int = 42,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    temperatures = []
    for _ in range(repetitions):
        sample = rng.integers(0, len(y_true), size=len(y_true))
        temperatures.append(
            calibration_temperature(probabilities[sample], y_true[sample])
        )
    return {
        "lower_95": float(np.quantile(temperatures, 0.025)),
        "upper_95": float(np.quantile(temperatures, 0.975)),
        "bootstrap_repetitions": repetitions,
        "seed": seed,
    }


def mean_absolute_shap(values: Any) -> np.ndarray:
    if isinstance(values, list):
        array = np.stack([np.asarray(item) for item in values], axis=-1)
    else:
        array = np.asarray(values)
    if array.ndim == 3:
        return np.mean(np.abs(array), axis=(0, 2))
    if array.ndim == 2:
        return np.mean(np.abs(array), axis=0)
    raise ValueError(f"Unexpected SHAP output shape: {array.shape}")


def train_models(
    curated: dict[str, pd.DataFrame], output_dir: Path, model_seed: int
) -> dict[str, Any]:
    from lightgbm import LGBMClassifier
    from xgboost import XGBClassifier
    import xgboost as xgb

    feature_columns = sorted(
        column for column in curated["train"].columns
        if column not in {"sourceid", "class_str"}
    )
    x_train = curated["train"][feature_columns].astype(float)
    x_val = curated["validation"][feature_columns].astype(float)
    x_test = curated["test"][feature_columns].astype(float)
    x_anom = curated["anom"][feature_columns].astype(float)
    y_train = curated["train"]["class_str"].map(CLASS_TO_INDEX).to_numpy(dtype=int)
    y_val = curated["validation"]["class_str"].map(CLASS_TO_INDEX).to_numpy(dtype=int)
    y_test = curated["test"]["class_str"].map(CLASS_TO_INDEX).to_numpy(dtype=int)

    all_val_indices = np.arange(len(y_val))
    calibration_indices, remainder_indices = train_test_split(
        all_val_indices,
        test_size=0.5,
        random_state=42,
        stratify=y_val,
    )
    abstention_indices, conformal_indices = train_test_split(
        remainder_indices,
        test_size=0.5,
        random_state=43,
        stratify=y_val[remainder_indices],
    )
    validation_roles = {
        "temperature_calibration": {
            "count": int(len(calibration_indices)),
            "sourceid_sha256": hashlib.sha256(
                "\n".join(sorted(curated["validation"].iloc[calibration_indices]["sourceid"])).encode("utf-8")
            ).hexdigest(),
        },
        "abstention_threshold": {
            "count": int(len(abstention_indices)),
            "sourceid_sha256": hashlib.sha256(
                "\n".join(sorted(curated["validation"].iloc[abstention_indices]["sourceid"])).encode("utf-8")
            ).hexdigest(),
        },
        "conformal_quantile": {
            "count": int(len(conformal_indices)),
            "sourceid_sha256": hashlib.sha256(
                "\n".join(sorted(curated["validation"].iloc[conformal_indices]["sourceid"])).encode("utf-8")
            ).hexdigest(),
        },
        "split_policy": "Stratified 50/25/25 validation roles; random_state 42 then 43.",
    }

    sample_weights = compute_sample_weight(class_weight="balanced", y=y_train)
    models = {
        "xgboost": XGBClassifier(
            n_estimators=400, max_depth=6, learning_rate=0.05,
            subsample=0.9, colsample_bytree=0.9, reg_lambda=1.0,
            objective="multi:softprob", num_class=len(CLASS_ORDER),
            eval_metric="mlogloss", tree_method="hist", n_jobs=2,
            random_state=model_seed,
        ),
        "lightgbm": LGBMClassifier(
            n_estimators=400, num_leaves=31, learning_rate=0.05,
            subsample=0.9, subsample_freq=1, colsample_bytree=0.9,
            class_weight="balanced", objective="multiclass",
            random_state=model_seed, n_jobs=2, verbosity=-1,
        ),
    }
    outputs: dict[str, Any] = {}
    for name, model in models.items():
        if name == "xgboost":
            model.fit(x_train, y_train, sample_weight=sample_weights, verbose=False)
        else:
            model.fit(x_train, y_train)
        val_raw = model.predict_proba(x_val)
        test_raw = model.predict_proba(x_test)
        calibration_raw = val_raw[calibration_indices]
        calibration_y = y_val[calibration_indices]
        temperature = calibration_temperature(calibration_raw, calibration_y)
        val_calibrated = apply_temperature(val_raw, temperature)
        test_calibrated = apply_temperature(test_raw, temperature)
        outputs[name] = {
            "temperature": temperature,
            "temperature_bootstrap_95ci": bootstrap_temperature_interval(
                calibration_raw, calibration_y, repetitions=100, seed=42
            ),
            "validation_role_counts": {
                "temperature_calibration": int(len(calibration_indices)),
                "abstention_threshold": int(len(abstention_indices)),
                "conformal_quantile": int(len(conformal_indices)),
            },
            "validation_temperature_calibration_fit": classification_metrics(
                calibration_y, val_calibrated[calibration_indices]
            ),
            "validation_abstention_subset": classification_metrics(
                y_val[abstention_indices], val_calibrated[abstention_indices]
            ),
            "validation_conformal_subset": classification_metrics(
                y_val[conformal_indices], val_calibrated[conformal_indices]
            ),
            "test_raw": classification_metrics(y_test, test_raw),
            "test_calibrated": classification_metrics(y_test, test_calibrated),
            "test_metric_bootstrap_95ci": bootstrap_metric_intervals(
                y_test, test_calibrated, repetitions=200, seed=42
            ),
            "abstention": abstention_metrics(
                y_test, test_calibrated, val_calibrated[abstention_indices]
            ),
            "conformal_prediction": conformal_prediction_metrics(
                y_val[conformal_indices],
                val_calibrated[conformal_indices],
                y_test,
                test_calibrated,
            ),
            "validation_probabilities": val_calibrated,
            "test_probabilities": test_calibrated,
            "model": model,
        }
        joblib.dump(model, output_dir / f"{name}_model.joblib", compress=3)

    # OOD detection: fit an unsupervised detector on in-distribution train only.
    detector = IsolationForest(
        n_estimators=300, contamination="auto", random_state=model_seed, n_jobs=2
    )
    detector.fit(x_train)
    x_ood_eval = pd.concat([x_test, x_anom], ignore_index=True)
    y_ood = np.concatenate([np.zeros(len(x_test), dtype=int), np.ones(len(x_anom), dtype=int)])
    anomaly_scores = -detector.decision_function(x_ood_eval)
    ood_metrics = {
        "method": "IsolationForest trained on in-distribution train only",
        "test_in_distribution_rows": int(len(x_test)),
        "anom_ood_rows": int(len(x_anom)),
        "roc_auc": float(roc_auc_score(y_ood, anomaly_scores)),
        "average_precision": float(average_precision_score(y_ood, anomaly_scores)),
    }
    joblib.dump(detector, output_dir / "isolation_forest_model.joblib", compress=3)

    # Confidence-based OOD scores are secondary diagnostics, not calibrated truth.
    for name, item in outputs.items():
        model = item["model"]
        probabilities = model.predict_proba(x_ood_eval)
        confidence_scores = 1.0 - probabilities.max(axis=1)
        ood_metrics[f"{name}_one_minus_max_probability_roc_auc"] = float(
            roc_auc_score(y_ood, confidence_scores)
        )

    # SHAP: global attribution, additivity and stability across disjoint test samples.
    import shap

    xgb_model = outputs["xgboost"]["model"]
    explainer = shap.TreeExplainer(xgb_model.get_booster())
    shap_sample_a = x_test.sample(n=min(512, len(x_test) // 2), random_state=42)
    shap_sample_b = x_test.drop(index=shap_sample_a.index).sample(
        n=min(512, len(x_test) - len(shap_sample_a)), random_state=43
    )
    shap_values_a = explainer.shap_values(shap_sample_a, check_additivity=True)
    shap_values_b = explainer.shap_values(shap_sample_b, check_additivity=True)
    mean_abs_a = mean_absolute_shap(shap_values_a)
    mean_abs_b = mean_absolute_shap(shap_values_b)
    rank_result = spearmanr(mean_abs_a, mean_abs_b)

    additivity_sample = shap_sample_a.iloc[: min(128, len(shap_sample_a))]
    additivity_values = explainer.shap_values(additivity_sample, check_additivity=True)
    if isinstance(additivity_values, list):
        additivity_tensor = np.stack(
            [np.asarray(value) for value in additivity_values], axis=-1
        )
    else:
        additivity_tensor = np.asarray(additivity_values)
        if additivity_tensor.ndim == 2:
            additivity_tensor = additivity_tensor[:, :, np.newaxis]
    expected_value = np.asarray(explainer.expected_value).reshape(1, -1)
    reconstructed_margin = additivity_tensor.sum(axis=1) + expected_value
    raw_margin = xgb_model.get_booster().predict(
        xgb.DMatrix(additivity_sample), output_margin=True
    )
    if raw_margin.ndim == 1:
        raw_margin = raw_margin.reshape(-1, 1)
    max_additivity_error = float(
        np.max(np.abs(reconstructed_margin - raw_margin))
    )

    shap_frame = pd.DataFrame({
        "feature": feature_columns,
        "mean_absolute_shap_sample_a": mean_abs_a,
        "mean_absolute_shap_sample_b": mean_abs_b,
    })
    shap_frame["rank_sample_a"] = shap_frame["mean_absolute_shap_sample_a"].rank(
        ascending=False, method="average"
    )
    shap_frame["rank_sample_b"] = shap_frame["mean_absolute_shap_sample_b"].rank(
        ascending=False, method="average"
    )
    shap_frame = shap_frame.sort_values(
        "mean_absolute_shap_sample_a", ascending=False
    )
    shap_frame.to_csv(output_dir / "xgboost_shap_feature_importance.csv", index=False)
    shap_diagnostics = {
        "method": "SHAP TreeExplainer, multiclass XGBoost",
        "sample_a_rows": int(len(shap_sample_a)),
        "sample_b_rows": int(len(shap_sample_b)),
        "global_importance_rank_spearman": (
            None if not np.isfinite(rank_result.statistic) else float(rank_result.statistic)
        ),
        "global_importance_rank_spearman_pvalue": (
            None if not np.isfinite(rank_result.pvalue) else float(rank_result.pvalue)
        ),
        "additivity_check_rows": int(len(additivity_sample)),
        "max_absolute_additivity_error": max_additivity_error,
        "interpretation_limit": "SHAP describes model attribution. It is not causal evidence or astrophysical explanation.",
    }

    for name, item in outputs.items():
        item.pop("model")
        item.pop("validation_probabilities")
        item.pop("test_probabilities")
    return {
        "models": outputs,
        "ood_detection": ood_metrics,
        "feature_columns": feature_columns,
        "validation_role_manifest": validation_roles,
        "shap_diagnostics": shap_diagnostics,
        "shap_top_20": shap_frame.head(20).to_dict(orient="records"),
    }


def run(
    manifest_path: Path, data_dir: Path, output_dir: Path, model_seed: int = 42
) -> dict[str, Any]:
    manifest = load_source_manifest(manifest_path)
    hashes = download_pinned_files(manifest, data_dir)
    splits = load_publisher_splits(manifest, data_dir)
    curated, quality = curate_splits(splits)
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics = train_models(curated, output_dir, model_seed)

    # Save a compact, reproducible feature contract; no source IDs or raw data.
    (output_dir / "feature_schema.json").write_text(
        json.dumps(metrics["feature_columns"], indent=2) + "\n", encoding="utf-8"
    )
    metrics_path = output_dir / "model_metrics.json"
    metrics_path.write_text(
        json.dumps(metrics, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    report = {
        "schema_version": "phase-alpha-starembed-experiment-v1",
        "status": "EXPERIMENTAL_MODEL_RUN_COMPLETE",
        "created_at_utc": datetime.now(UTC).isoformat(),
        "model_seed": model_seed,
        "source_manifest_sha256": sha256_file(manifest_path),
        "dataset": manifest["source"],
        "dataset_revision": manifest["source"]["revision"],
        "dataset_file_sha256": hashes,
        "cohort_quality": quality,
        "cohort_counts": {name: int(len(frame)) for name, frame in curated.items()},
        "class_order": CLASS_ORDER,
        "feature_count": len(metrics["feature_columns"]),
        "feature_columns": metrics["feature_columns"],
        "models": metrics["models"],
        "ood_detection": metrics["ood_detection"],
        "validation_role_manifest": metrics["validation_role_manifest"],
        "shap_diagnostics": metrics["shap_diagnostics"],
        "shap_top_20": metrics["shap_top_20"],
        "scientific_status": {
            "v0_2_0_baseline_changed": False,
            "publisher_split_preserved": True,
            "duplicate_and_cross_split_source_ids_excluded": True,
            "physical_identity_across_catalogues_proven": False,
            "source_generation_lineage_fully_reconstructed": False,
            "source_rights_fully_cleared": False,
            "labels_are_independent_ground_truth": False,
            "independent_external_evaluation": False,
            "multi_seed_reproducibility": False,
            "calibration_fitted_on_validation_only": True,
            "conformal_prediction_evaluated": True,
            "shap_additivity_and_subsample_stability_evaluated": True,
            "test_used_for_model_selection": False,
            "ood_split_used_for_training": False,
            "claim": "Experimental weak-label benchmark run; not scientific validation or production acceptance.",
        },
        "outputs": {},
    }
    for path in sorted(output_dir.iterdir()):
        if path.is_file() and path.name != "run_manifest.json":
            report["outputs"][path.name] = {
                "size_bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
    manifest_out = output_dir / "run_manifest.json"
    manifest_out.write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    report = run(args.manifest, args.data_dir, args.output_dir, args.seed)
    print(
        "status={status} seed={seed} counts={counts} features={features}".format(
            status=report["status"],
            seed=report["model_seed"],
            counts=report["cohort_counts"],
            features=report["feature_count"],
        )
    )
    for name, result in report["models"].items():
        print(
            f"{name}: test macro_f1={result['test_calibrated']['macro_f1']:.6f} "
            f"balanced_accuracy={result['test_calibrated']['balanced_accuracy']:.6f}"
        )
    print(
        "isolation_forest_ood_roc_auc="
        f"{report['ood_detection']['roc_auc']:.6f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
