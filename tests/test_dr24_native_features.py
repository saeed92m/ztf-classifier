from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from astropy.timeseries import LombScargle

from ztf_classifier.features.dr24_native import (
    DR24_FEATURE_QC_POLICY_ID,
    DR24_FEATURE_SCHEMA_VERSION,
    DR24NativeFeatureBackend,
    build_dr24_feature_parameters,
)
from ztf_classifier.features.engine import ScientificFeatureEngine


def _frame(count: int = 40) -> pd.DataFrame:
    rows = []
    for index in range(count):
        hmjd = 60000.0 + index * 0.1
        mag = 19.0 + 0.2 * np.sin(2.0 * np.pi * index / 10.0)
        rows.append(
            {
                "objectid": 12345,
                "filterid": 1,
                "fieldid": 123,
                "rcid": 7,
                "hmjd": hmjd,
                "mag": mag,
                "magerr": 0.05,
                "clrcoeff": 0.1 + index * 0.001,
                "catflags": 0,
            }
        )
    return pd.DataFrame(rows)


def test_dr24_features_match_independent_numeric_reference() -> None:
    frame = _frame(count=120)
    index = np.arange(len(frame), dtype=float)
    elapsed = 0.1 * index + 0.012 * np.sin(index * 0.37)
    frame["hmjd"] = 60000.0 + elapsed
    frame["mag"] = (
        19.1
        + 0.18 * np.sin(2.0 * np.pi * elapsed / 0.83)
        + 0.015 * np.cos(2.0 * np.pi * elapsed / 0.29)
    )
    frame["magerr"] = 0.03 + 0.002 * (index % 7)

    result = DR24NativeFeatureBackend().extract(
        frame,
        parameters=build_dr24_feature_parameters("strict_clean"),
    )

    times = frame["hmjd"].to_numpy(dtype=float)
    magnitudes = frame["mag"].to_numpy(dtype=float)
    errors = frame["magerr"].to_numpy(dtype=float)
    weights = 1.0 / np.square(errors)
    median = float(np.median(magnitudes))
    weighted_mean = float(np.sum(weights * magnitudes) / np.sum(weights))
    residuals = magnitudes - weighted_mean
    q05, q25, q75, q95 = np.percentile(magnitudes, [5, 25, 75, 95])

    basic_reference = {
        "n_obs": float(len(magnitudes)),
        "baseline_hmjd_days": float(np.max(times) - np.min(times)),
        "mean_native_mag": float(np.mean(magnitudes)),
        "median_native_mag": median,
        "weighted_mean_native_mag": weighted_mean,
        "std_native_mag": float(np.std(magnitudes, ddof=1)),
        "mad_native_mag": float(np.median(np.abs(magnitudes - median))),
        "min_native_mag": float(np.min(magnitudes)),
        "max_native_mag": float(np.max(magnitudes)),
        "amplitude_native_mag": float(np.max(magnitudes) - np.min(magnitudes)),
        "p05_native_mag": float(q05),
        "p25_native_mag": float(q25),
        "p75_native_mag": float(q75),
        "p95_native_mag": float(q95),
        "iqr_native_mag": float(q75 - q25),
        "p95_p05_native_mag": float(q95 - q05),
        "mean_magerr": float(np.mean(errors)),
        "median_magerr": float(np.median(errors)),
        "rms_native_mag": float(np.sqrt(np.mean(np.square(residuals)))),
        "reduced_chi2_like": float(np.sum(np.square(residuals / errors)) / len(errors)),
        "median_abs_norm_resid": float(np.median(np.abs(residuals / errors))),
    }
    for name, expected in basic_reference.items():
        assert result[f"g_{name}"] == pytest.approx(expected, rel=1e-10, abs=1e-12)

    intervals = np.diff(np.sort(np.unique(times)))
    assert result["g_median_sampling_interval_days"] == pytest.approx(
        float(np.median(intervals)), rel=1e-10, abs=1e-12
    )

    baseline = float(np.max(times) - np.min(times))
    reference = LombScargle(times, magnitudes, errors)
    frequency = reference.autofrequency(
        minimum_frequency=1.0 / (baseline / 2.0),
        maximum_frequency=1.0 / 0.05,
        samples_per_peak=5,
    )

    # Independently calculate the standard-normalized Lomb–Scargle power
    # with weighted least squares. Astropy supplies only the frequency grid;
    # it does not calculate the reference powers used in this assertion.
    relative_times = times - np.mean(times)
    weights = 1.0 / np.square(errors)
    weighted_mean = float(np.sum(weights * magnitudes) / np.sum(weights))
    null_chi2 = float(np.sum(weights * np.square(magnitudes - weighted_mean)))
    reference_power = np.empty(len(frequency), dtype=float)
    sqrt_weights = np.sqrt(weights)
    weighted_target = magnitudes * sqrt_weights

    for index, value in enumerate(frequency):
        phase = 2.0 * np.pi * value * relative_times
        design = np.column_stack(
            (np.ones(len(times)), np.cos(phase), np.sin(phase))
        )
        coefficients = np.linalg.lstsq(
            design * sqrt_weights[:, None],
            weighted_target,
            rcond=None,
        )[0]
        residuals = magnitudes - design @ coefficients
        model_chi2 = float(np.sum(weights * np.square(residuals)))
        reference_power[index] = (null_chi2 - model_chi2) / null_chi2

    best_index = int(np.argmax(reference_power))
    periodicity_reference = {
        "ls_best_period_days": float(1.0 / frequency[best_index]),
        "ls_best_frequency": float(frequency[best_index]),
        "ls_best_power": float(reference_power[best_index]),
        "ls_min_period_days": 0.05,
        "ls_max_period_days": baseline / 2.0,
    }
    for name, expected in periodicity_reference.items():
        assert result[f"g_{name}"] == pytest.approx(expected, rel=1e-8, abs=1e-10)

    assert np.isfinite(result["g_ls_fap"])
    assert 0.0 <= result["g_ls_fap"] <= 1.0
    assert len(result) == 56


def test_dr24_backend_uses_hmjd_and_returns_a_separate_schema() -> None:
    frame = _frame()
    original = frame.copy(deep=True)
    engine = ScientificFeatureEngine()

    result = engine.compute(
        frame,
        backend="dr24_native",
        parameters=build_dr24_feature_parameters("strict_clean"),
    )

    assert result.feature_schema_version == DR24_FEATURE_SCHEMA_VERSION
    assert result.provenance.backend == "dr24_native"
    assert result.provenance.parameters["quality_policy"] == "strict_clean"
    assert result.provenance.parameters["min_basic_observations"] == 10
    assert result.provenance.parameters["min_periodicity_observations"] == 30
    assert result.provenance.parameters["time_column"] == "hmjd"
    assert result.provenance.parameters["color_correction_applied"] is False
    assert result.values["g_n_obs"] == 40.0
    assert np.isnan(result.values["r_n_obs"])
    assert result.values["g_baseline_hmjd_days"] == pytest.approx(3.9)
    assert np.isfinite(result.values["g_ls_best_period_days"])
    assert not any("color" in name or "minus_r" in name for name in result.values)
    pd.testing.assert_frame_equal(frame, original)


def test_dr24_qc_policies_are_explicit_and_distinct() -> None:
    frame = _frame(count=3)
    frame.loc[0, "catflags"] = 1
    frame.loc[1, "catflags"] = 32768
    backend = DR24NativeFeatureBackend()

    strict = backend.diagnose(
        frame,
        parameters={
            "quality_policy": "strict_clean",
            "min_basic_observations": 10,
            "min_periodicity_observations": 30,
        },
    )
    likely = backend.diagnose(
        frame,
        parameters={
            "quality_policy": "likely_usable",
            "min_basic_observations": 10,
            "min_periodicity_observations": 30,
        },
    )

    assert strict["policy_id"] == DR24_FEATURE_QC_POLICY_ID
    assert strict["quality_definition"] == "catflags == 0"
    assert likely["quality_definition"] == "catflags < 32768"
    assert strict["bands"]["g"]["selected_epoch_count"] == 1
    assert likely["bands"]["g"]["selected_epoch_count"] == 2
    assert strict["grouping_applied"] is False
    assert strict["single_oid_only"] is True
    assert strict["time_conversion_applied"] is False
    assert strict["color_correction_applied"] is False
    assert strict["policy_status"] == "EXPERIMENTAL_NOT_MODEL_APPROVED"
    assert strict["feature_count"] == 56
    assert len(strict["feature_order_sha256"]) == 64


def test_dr24_backend_does_not_apply_clrcoeff_or_modify_raw_epochs() -> None:
    frame = _frame()
    changed = frame.copy(deep=True)
    changed["clrcoeff"] = changed["clrcoeff"] * 1000.0
    backend = DR24NativeFeatureBackend()

    first = backend.extract(frame, parameters={"quality_policy": "strict_clean"})
    second = backend.extract(changed, parameters={"quality_policy": "strict_clean"})

    assert first.keys() == second.keys()
    np.testing.assert_allclose(
        list(first.values()), list(second.values()), equal_nan=True
    )
    assert frame["clrcoeff"].iloc[0] != changed["clrcoeff"].iloc[0]


def test_dr24_backend_reports_ineligible_features_without_imputation() -> None:
    frame = _frame(count=5)
    backend = DR24NativeFeatureBackend()
    result = backend.extract(
        frame,
        parameters={
            "quality_policy": "strict_clean",
            "min_basic_observations": 10,
            "min_periodicity_observations": 30,
        },
    )

    assert result["g_n_obs"] != result["g_n_obs"]
    assert result["g_ls_best_period_days"] != result["g_ls_best_period_days"]


def test_dr24_backend_rejects_implicit_or_unknown_quality_policy() -> None:
    backend = DR24NativeFeatureBackend()
    with pytest.raises(ValueError, match="quality_policy"):
        backend.extract(_frame(), parameters={"quality_policy": "drop_bad_rows"})


def test_dr24_backend_rejects_cross_oid_or_cross_filter_grouping() -> None:
    frame = _frame()
    mixed = pd.concat(
        [frame, frame.assign(objectid=67890, filterid=2)],
        ignore_index=True,
    )
    backend = DR24NativeFeatureBackend()

    with pytest.raises(ValueError, match="exactly one objectid"):
        backend.extract(mixed, parameters={"quality_policy": "strict_clean"})

    mixed_filter = pd.concat(
        [frame, frame.assign(filterid=2)],
        ignore_index=True,
    )
    with pytest.raises(ValueError, match="exactly one filterid"):
        backend.extract(mixed_filter, parameters={"quality_policy": "strict_clean"})


def test_dr24_backend_rejects_thresholds_below_shared_feature_minima() -> None:
    backend = DR24NativeFeatureBackend()
    with pytest.raises(ValueError, match="min_basic_observations"):
        backend.extract(
            _frame(),
            parameters={"min_basic_observations": 2},
        )
    with pytest.raises(ValueError, match="min_periodicity_observations"):
        backend.extract(
            _frame(),
            parameters={"min_periodicity_observations": 20},
        )
