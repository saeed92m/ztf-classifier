"""Source-native DR24 feature extraction.

This backend keeps HMJD and native DR24 magnitudes in their published
semantics. It does not rename HMJD to MJD, apply color correction, merge OIDs,
or classify objects. The output is a separate, experimental feature schema.
"""
from __future__ import annotations

import hashlib
from collections.abc import Mapping
from typing import Any

import numpy as np
import pandas as pd

from ztf_classifier.features.basic import basic_band_features
from ztf_classifier.features.periodicity import lomb_scargle_features

DR24_FEATURE_SCHEMA_VERSION = "ztf-dr24-native-feature-v1"
DR24_FEATURE_SOFTWARE_VERSION = "ztf-classifier-dr24-native-features-0.1"
DR24_FEATURE_QC_POLICY_ID = "ztf-dr24-feature-eligibility-v1"
DR24_FILTERS = {1: "g", 2: "r"}
CATFLAGS_CLOUD_MOON_BIT = 1 << 15
DR24_DEFAULT_FEATURE_PARAMETERS = {
    "min_basic_observations": 10,
    "min_periodicity_observations": 30,
    "min_period_days": 0.05,
    "samples_per_peak": 5,
    "time_column": "hmjd",
    "photometry_column": "mag",
    "color_correction_applied": False,
    "qc_policy_id": DR24_FEATURE_QC_POLICY_ID,
    "source": "IRSA ZTF DR24 Lightcurves HATS",
    "release": "DR24",
}


def build_dr24_feature_parameters(quality_policy: str) -> dict[str, Any]:
    """Return the complete, explicit parameter manifest for one DR24 run."""
    if quality_policy not in {"strict_clean", "likely_usable"}:
        raise ValueError(
            "quality_policy must be 'strict_clean' or 'likely_usable'."
        )
    return {
        **DR24_DEFAULT_FEATURE_PARAMETERS,
        "quality_policy": quality_policy,
    }

_BASIC_RENAMES = {
    "n_obs": "n_obs",
    "baseline_days": "baseline_hmjd_days",
    "mean_mag": "mean_native_mag",
    "median_mag": "median_native_mag",
    "weighted_mean_mag": "weighted_mean_native_mag",
    "std_mag": "std_native_mag",
    "mad_mag": "mad_native_mag",
    "min_mag": "min_native_mag",
    "max_mag": "max_native_mag",
    "amplitude_mag": "amplitude_native_mag",
    "p05_mag": "p05_native_mag",
    "p25_mag": "p25_native_mag",
    "p75_mag": "p75_native_mag",
    "p95_mag": "p95_native_mag",
    "iqr_mag": "iqr_native_mag",
    "p95_p05_mag": "p95_p05_native_mag",
    "mean_magerr": "mean_magerr",
    "median_magerr": "median_magerr",
    "rms_mag": "rms_native_mag",
    "reduced_chi2_like": "reduced_chi2_like",
    "median_abs_norm_resid": "median_abs_norm_resid",
}
_PERIODICITY_FEATURES = (
    "ls_best_period_days",
    "ls_best_frequency",
    "ls_best_power",
    "ls_fap",
    "ls_min_period_days",
    "ls_max_period_days",
)


def _feature_names() -> tuple[str, ...]:
    names: list[str] = []
    for band in ("g", "r"):
        names.extend(f"{band}_{name}" for name in _BASIC_RENAMES.values())
        names.append(f"{band}_median_sampling_interval_days")
        names.extend(f"{band}_{name}" for name in _PERIODICITY_FEATURES)
    return tuple(names)


def _parameters(parameters: Mapping[str, Any]) -> dict[str, Any]:
    quality_policy = parameters.get("quality_policy", "strict_clean")
    if quality_policy not in {"strict_clean", "likely_usable"}:
        raise ValueError(
            "quality_policy must be 'strict_clean' or 'likely_usable'."
        )
    min_basic = parameters.get("min_basic_observations", 10)
    min_periodicity = parameters.get("min_periodicity_observations", 30)
    min_period = parameters.get("min_period_days", 0.05)
    samples_per_peak = parameters.get("samples_per_peak", 5)
    if (
        isinstance(min_basic, bool)
        or not isinstance(min_basic, int)
        or min_basic < 10
    ):
        raise ValueError("min_basic_observations must be an integer >= 10.")
    if (
        isinstance(min_periodicity, bool)
        or not isinstance(min_periodicity, int)
        or min_periodicity < 30
        or min_periodicity < min_basic
    ):
        raise ValueError(
            "min_periodicity_observations must be an integer >= 30 and >= min_basic_observations."
        )
    if (
        isinstance(min_period, bool)
        or not isinstance(min_period, (int, float))
        or not np.isfinite(min_period)
        or min_period <= 0
    ):
        raise ValueError("min_period_days must be a finite positive number.")
    if (
        isinstance(samples_per_peak, bool)
        or not isinstance(samples_per_peak, int)
        or samples_per_peak < 1
    ):
        raise ValueError("samples_per_peak must be a positive integer.")
    return {
        "quality_policy": quality_policy,
        "min_basic_observations": min_basic,
        "min_periodicity_observations": min_periodicity,
        "min_period_days": float(min_period),
        "samples_per_peak": samples_per_peak,
    }


def _selected_epochs(
    observations: pd.DataFrame,
    parameters: Mapping[str, Any],
) -> tuple[dict[str, pd.DataFrame], dict[str, Any]]:
    required = {
        "objectid",
        "filterid",
        "fieldid",
        "rcid",
        "hmjd",
        "mag",
        "magerr",
        "catflags",
    }
    missing = required - set(observations.columns)
    if missing:
        raise ValueError(
            "DR24 native observations are missing required columns: "
            + ", ".join(sorted(missing))
        )

    effective = _parameters(parameters)
    frame = observations.copy(deep=True)
    for identity_column in ("objectid", "filterid", "fieldid", "rcid"):
        if frame[identity_column].nunique(dropna=False) != 1:
            raise ValueError(
                f"One DR24 feature run must contain exactly one {identity_column}."
            )
    filterid_value = pd.to_numeric(frame["filterid"], errors="coerce").iloc[0]
    if filterid_value not in (1, 2):
        raise ValueError(
            "The DR24 native feature schema supports filterid 1 (g) or 2 (r); "
            "filterid 3 (i) is not included."
        )
    for column in ("hmjd", "filterid", "mag", "magerr", "catflags"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    flags = frame["catflags"]
    flags_valid = (
        flags.notna()
        & np.isfinite(flags)
        & (flags >= 0)
        & (np.floor(flags) == flags)
    )
    if effective["quality_policy"] == "strict_clean":
        quality_valid = flags_valid & (flags == 0)
        quality_definition = "catflags == 0"
    else:
        quality_valid = flags_valid & (flags < CATFLAGS_CLOUD_MOON_BIT)
        quality_definition = "catflags < 32768"

    photometry_valid = (
        np.isfinite(frame["hmjd"])
        & np.isfinite(frame["mag"])
        & np.isfinite(frame["magerr"])
        & (frame["magerr"] > 0)
    )
    selected_mask = flags_valid & quality_valid & photometry_valid
    selected: dict[str, pd.DataFrame] = {}
    band_diagnostics: dict[str, Any] = {}

    for filterid, band in DR24_FILTERS.items():
        raw_mask = frame["filterid"] == filterid
        band_selected = frame.loc[raw_mask & selected_mask].copy()
        band_selected = band_selected.sort_values("hmjd", kind="stable")
        selected[band] = band_selected
        band_flags_valid = flags_valid.loc[raw_mask]
        band_quality_valid = quality_valid.loc[raw_mask]
        band_photometry_valid = photometry_valid.loc[raw_mask]
        count = len(band_selected)
        band_diagnostics[band] = {
            "filterid": filterid,
            "raw_epoch_count": int(raw_mask.sum()),
            "valid_catflags_count": int(band_flags_valid.sum()),
            "quality_eligible_count": int(band_quality_valid.sum()),
            "photometry_eligible_count": int(band_photometry_valid.sum()),
            "selected_epoch_count": count,
            "rejected_invalid_catflags_count": int((~band_flags_valid).sum()),
            "rejected_quality_flag_count": int(
                (band_flags_valid & ~band_quality_valid).sum()
            ),
            "rejected_photometry_count": int(
                (band_quality_valid & ~band_photometry_valid).sum()
            ),
            "basic_features_eligible": count >= effective["min_basic_observations"],
            "periodicity_features_eligible": (
                count >= effective["min_periodicity_observations"]
            ),
        }

    feature_names = _feature_names()
    feature_order_sha256 = hashlib.sha256(
        "\\n".join(feature_names).encode("utf-8")
    ).hexdigest()
    diagnostics = {
        "schema_version": "ztf-dr24-native-feature-diagnostics-v1",
        "feature_count": len(feature_names),
        "feature_names": list(feature_names),
        "feature_order_sha256": feature_order_sha256,
        "policy_id": DR24_FEATURE_QC_POLICY_ID,
        "policy_status": "EXPERIMENTAL_NOT_MODEL_APPROVED",
        "quality_policy": effective["quality_policy"],
        "quality_definition": quality_definition,
        "time_column": "hmjd",
        "time_semantics": (
            "HMJD = HJD - 2400000.5; heliocentric-based exposure-midpoint time."
        ),
        "time_conversion_applied": False,
        "photometry_column": "mag",
        "photometry_semantics": (
            "Native DR24 AB magnitude calibrated for source color g-r=0."
        ),
        "color_correction_applied": False,
        "clrcoeff_used": False,
        "raw_epochs_mutated": False,
        "raw_epochs_deleted": False,
        "filter_mapping": {
            "1": "g",
            "2": "r",
            "3": "i (not included in this feature schema)",
        },
        "thresholds": {
            "min_basic_observations": effective["min_basic_observations"],
            "min_periodicity_observations": effective["min_periodicity_observations"],
            "min_period_days": effective["min_period_days"],
            "samples_per_peak": effective["samples_per_peak"],
        },
        "bands": band_diagnostics,
        "classification_status": "NOT_EVALUATED",
        "grouping_applied": False,
        "single_oid_only": True,
        "interpretation": (
            "Source-native experimental features only. This output is not "
            "compatible with baseline_v0.2 and is not approved for model inference."
        ),
    }
    return selected, diagnostics


class DR24NativeFeatureBackend:
    """Compute a versioned feature vector from source-native DR24 epochs."""

    name = "dr24_native"
    software_version = DR24_FEATURE_SOFTWARE_VERSION
    feature_schema_version = DR24_FEATURE_SCHEMA_VERSION

    def extract(
        self,
        observations: pd.DataFrame,
        *,
        parameters: dict[str, Any],
    ) -> dict[str, float]:
        if not isinstance(observations, pd.DataFrame):
            raise TypeError("observations must be a pandas DataFrame.")
        if observations.empty:
            raise ValueError("DR24 native observations must contain at least one row.")

        effective = _parameters(parameters)
        selected, _ = _selected_epochs(observations, effective)
        features = {name: float("nan") for name in _feature_names()}

        for band, lightcurve in selected.items():
            prefix = f"{band}_"
            if len(lightcurve) >= effective["min_basic_observations"]:
                basic = basic_band_features(lightcurve, time_column="hmjd")
                for source_name, feature_name in _BASIC_RENAMES.items():
                    features[f"{prefix}{feature_name}"] = float(basic[source_name])
                times = np.sort(lightcurve["hmjd"].dropna().unique().astype(float))
                intervals = np.diff(times)
                if len(intervals):
                    features[f"{prefix}median_sampling_interval_days"] = float(
                        np.median(intervals)
                    )

            if len(lightcurve) >= effective["min_periodicity_observations"]:
                try:
                    periodicity = lomb_scargle_features(
                        lightcurve,
                        band,
                        min_period=effective["min_period_days"],
                        samples_per_peak=effective["samples_per_peak"],
                        time_column="hmjd",
                    )
                except ValueError:
                    periodicity = {}
                for source_name in _PERIODICITY_FEATURES:
                    value = periodicity.get(f"{band}_{source_name}")
                    if value is not None:
                        features[f"{prefix}{source_name}"] = float(value)

        return features

    def diagnose(
        self,
        observations: pd.DataFrame,
        *,
        parameters: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Return explicit source-native eligibility diagnostics."""
        _, diagnostics = _selected_epochs(observations, parameters or {})
        return diagnostics


__all__ = [
    "DR24_DEFAULT_FEATURE_PARAMETERS",
    "DR24_FEATURE_QC_POLICY_ID",
    "DR24_FEATURE_SCHEMA_VERSION",
    "DR24NativeFeatureBackend",
    "build_dr24_feature_parameters",
]
