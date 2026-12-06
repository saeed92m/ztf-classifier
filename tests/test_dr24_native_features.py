from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from astropy.timeseries import LombScargle

from scripts.experimental.evaluate_dr24_native_features import (
    validate_retrieval_manifest,
)
from scripts.experimental.validate_dr24_native_basic_features import (
    recompute_basic_features,
    recompute_lomb_scargle_peak,
    select_epochs,
)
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
    frequency, power = reference.autopower(
        minimum_frequency=1.0 / (baseline / 2.0),
        maximum_frequency=1.0 / 0.05,
        samples_per_peak=5,
    )
    best_index = int(np.argmax(power))
    periodicity_reference = {
        "ls_best_period_days": float(1.0 / frequency[best_index]),
        "ls_best_frequency": float(frequency[best_index]),
        "ls_best_power": float(power[best_index]),
        "ls_fap": float(reference.false_alarm_probability(power[best_index])),
        "ls_min_period_days": 0.05,
        "ls_max_period_days": baseline / 2.0,
    }
    for name, expected in periodicity_reference.items():
        assert result[f"g_{name}"] == pytest.approx(expected, rel=1e-10, abs=1e-12)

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


def _valid_retrieval_manifest():
    oids = list(range(1000, 1129))
    return {
        "requested_oids": oids,
        "returned_oids": oids.copy(),
        "missing_oids": [],
        "failed_batches": [],
        "summary_count": 129,
        "qc_summary_count": 129,
        "epoch_row_count": 52347,
    }


def test_retrieval_manifest_accepts_published_oid_lists():
    validate_retrieval_manifest(_valid_retrieval_manifest())


def test_retrieval_manifest_rejects_duplicate_returned_oids():
    manifest = _valid_retrieval_manifest()
    manifest["returned_oids"][-1] = manifest["returned_oids"][0]
    with pytest.raises(ValueError, match="duplicate OIDs"):
        validate_retrieval_manifest(manifest)


def test_retrieval_manifest_rejects_mismatched_requested_and_returned_sets():
    manifest = _valid_retrieval_manifest()
    manifest["returned_oids"][-1] += 1
    with pytest.raises(ValueError, match="sets do not match"):
        validate_retrieval_manifest(manifest)


def test_retrieval_manifest_rejects_missing_or_incomplete_counts():
    manifest = _valid_retrieval_manifest()
    manifest["summary_count"] = 128
    with pytest.raises(ValueError, match="summary_count"):
        validate_retrieval_manifest(manifest)



def test_independent_basic_reference_recomputes_all_basic_statistics() -> None:
    frame = pd.DataFrame(
        {
            "hmjd": [
                60000.0,
                60000.5,
                60001.0,
                60001.5,
                60002.0,
                60002.5,
                60003.0,
                60003.5,
                60004.0,
                60004.5,
            ],
            "mag": [19.1, 19.2, 19.0, 19.4, 19.3, 18.9, 19.5, 19.2, 19.1, 19.4],
            "magerr": [0.03, 0.04, 0.05, 0.03, 0.02, 0.04, 0.06, 0.03, 0.05, 0.04],
        }
    )
    result = recompute_basic_features(frame)

    assert result["n_obs"] == 10.0
    assert result["baseline_hmjd_days"] == pytest.approx(4.5)
    assert result["mean_native_mag"] == pytest.approx(frame["mag"].mean())
    assert result["median_native_mag"] == pytest.approx(frame["mag"].median())
    assert result["min_native_mag"] == pytest.approx(frame["mag"].min())
    assert result["max_native_mag"] == pytest.approx(frame["mag"].max())
    assert result["median_sampling_interval_days"] == pytest.approx(0.5)


def test_independent_basic_reference_quality_selection_matches_declared_rules() -> None:
    frame = pd.DataFrame(
        {
            "hmjd": [60000.0, 60000.1, 60000.2, 60000.3, 60000.4, 60000.5],
            "mag": [19.0, 19.1, 19.2, 19.3, 19.4, 19.5],
            "magerr": [0.1, 0.1, 0.1, 0.1, 0.1, 0.0],
            "catflags": [0, 1, 32767, 32768, -1, 0],
        }
    )

    strict = select_epochs(frame, "strict_clean")
    likely = select_epochs(frame, "likely_usable")

    assert strict.index.tolist() == [0]
    assert likely.index.tolist() == [0, 1, 2]



def test_scipy_periodicity_reference_matches_astropy_peak() -> None:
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

    scipy_result = recompute_lomb_scargle_peak(
        frame,
        min_period_days=0.05,
        samples_per_peak=5,
        chunk_size=128,
    )
    baseline = float(frame["hmjd"].max() - frame["hmjd"].min())
    astropy = LombScargle(
        frame["hmjd"].to_numpy(dtype=float),
        frame["mag"].to_numpy(dtype=float),
        frame["magerr"].to_numpy(dtype=float),
    )
    frequency, power = astropy.autopower(
        minimum_frequency=1.0 / (baseline / 2.0),
        maximum_frequency=1.0 / 0.05,
        samples_per_peak=5,
    )
    best = int(np.argmax(power))

    assert scipy_result["best_frequency"] == pytest.approx(
        float(frequency[best]), rel=2e-8, abs=2e-10
    )
    assert scipy_result["best_power"] == pytest.approx(
        float(power[best]), rel=2e-8, abs=2e-10
    )
    assert scipy_result["best_period_days"] == pytest.approx(
        float(1.0 / frequency[best]), rel=2e-8, abs=2e-10
    )
