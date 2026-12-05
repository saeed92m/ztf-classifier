import numpy as np
import pandas as pd
import pytest

from scripts.experimental.train_starembed_phase_alpha import (
    abstention_metrics,
    apply_temperature,
    calibration_temperature,
    extract_features,
    valid_band_arrays,
)


def _band(n, offset=0.0):
    times = np.linspace(59000.0, 59100.0, n)
    mags = 16.0 + offset + 0.2 * np.sin(np.linspace(0, 4 * np.pi, n))
    errors = np.full(n, 0.03)
    return {
        "mjd": times.tolist(),
        "target": mags.tolist(),
        "past_feat_dynamic_real": errors.tolist(),
        "feat_dynamic_real": [0.0] * n,
        "length": n,
    }


def test_valid_band_arrays_filters_nonfinite_and_nonpositive_uncertainties():
    band = {
        "mjd": [59000.0, 59001.0, float("nan"), 59003.0],
        "target": [16.0, 16.1, 16.2, 16.3],
        "past_feat_dynamic_real": [0.03, 0.0, 0.04, float("inf")],
    }
    result = valid_band_arrays(band)
    assert result is not None
    times, mags, errors = result
    assert len(times) == len(mags) == len(errors) == 1
    assert times[0] == 59000.0
    assert errors[0] > 0


def test_valid_band_arrays_rejects_misaligned_arrays():
    band = {
        "mjd": [59000.0, 59001.0],
        "target": [16.0],
        "past_feat_dynamic_real": [0.03, 0.04],
    }
    assert valid_band_arrays(band) is None


def test_extract_features_requires_both_bands_and_32_valid_points():
    row = {"sourceid": "CSS_TEST", "bands_data": {"g": _band(20), "r": _band(15, 0.3)}}
    features = extract_features(row)
    assert features is not None
    assert len(features) == 52
    assert all(np.isfinite(value) for value in features.values())
    assert "g_minus_r_median" in features
    assert not any(name in features for name in ("period", "ra", "dec", "sourceid", "class_str"))


def test_extract_features_rejects_missing_band_or_short_total_series():
    assert extract_features({"bands_data": {"g": _band(40), "r": None}}) is None
    assert extract_features({"bands_data": {"g": _band(10), "r": _band(10)}}) is None


def test_temperature_scaling_preserves_probability_simplex():
    probabilities = np.array(
        [[0.7, 0.2, 0.1], [0.1, 0.8, 0.1], [0.2, 0.2, 0.6], [0.6, 0.3, 0.1]]
    )
    y_true = np.array([0, 1, 2, 0])
    temperature = calibration_temperature(probabilities, y_true)
    scaled = apply_temperature(probabilities, temperature)
    assert temperature > 0
    assert np.allclose(scaled.sum(axis=1), 1.0)
    assert np.all(scaled >= 0)


def test_abstention_thresholds_are_selected_from_validation_only():
    validation = np.array(
        [[0.9, 0.1], [0.8, 0.2], [0.7, 0.3], [0.6, 0.4], [0.55, 0.45]]
    )
    test = np.array(
        [[0.95, 0.05], [0.65, 0.35], [0.51, 0.49], [0.8, 0.2]]
    )
    y_true = np.array([0, 0, 1, 0])
    result = abstention_metrics(y_true, test, validation)
    assert set(result) == {"0.9", "0.8", "0.7"}
    for value in result.values():
        assert 0 <= value["test_coverage"] <= 1
        assert value["validation_confidence_threshold"] >= 0.5
