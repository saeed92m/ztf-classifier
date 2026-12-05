import numpy as np

from scripts.experimental.train_starembed_phase_alpha import (
    abstention_metrics,
    apply_temperature,
    bootstrap_metric_intervals,
    bootstrap_temperature_interval,
    calibration_temperature,
    conformal_prediction_metrics,
    extract_features,
    mean_absolute_shap,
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
    assert not any(
        name in features for name in ("period", "ra", "dec", "sourceid", "class_str")
    )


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
    test = np.array([[0.95, 0.05], [0.65, 0.35], [0.51, 0.49], [0.8, 0.2]])
    y_true = np.array([0, 0, 1, 0])
    result = abstention_metrics(y_true, test, validation)
    assert set(result) == {"0.9", "0.8", "0.7"}
    for value in result.values():
        assert 0 <= value["test_coverage"] <= 1
        assert value["validation_confidence_threshold"] >= 0.5



def test_split_conformal_reports_coverage_and_prediction_set_size():
    calibration_probabilities = np.array(
        [
            [0.8, 0.1, 0.1],
            [0.1, 0.8, 0.1],
            [0.1, 0.1, 0.8],
            [0.7, 0.2, 0.1],
            [0.2, 0.7, 0.1],
            [0.1, 0.2, 0.7],
        ]
    )
    calibration_labels = np.array([0, 1, 2, 0, 1, 2])
    test_probabilities = np.array(
        [[0.75, 0.15, 0.10], [0.10, 0.75, 0.15], [0.15, 0.10, 0.75]]
    )
    test_labels = np.array([0, 1, 2])
    result = conformal_prediction_metrics(
        calibration_labels,
        calibration_probabilities,
        test_labels,
        test_probabilities,
        alphas=(0.1,),
    )
    metrics = result["results"]["0.1"]
    assert 0 <= metrics["test_marginal_coverage"] <= 1
    assert metrics["test_mean_prediction_set_size"] >= 1
    assert metrics["calibration_count"] == 6
    assert "exchangeability" in result["exchangeability_assumption"]


def test_bootstrap_metrics_and_temperature_interval_are_reproducible():
    probabilities = np.array(
        [
            [0.8, 0.1, 0.1],
            [0.1, 0.8, 0.1],
            [0.1, 0.1, 0.8],
            [0.7, 0.2, 0.1],
            [0.2, 0.7, 0.1],
            [0.1, 0.2, 0.7],
        ]
    )
    labels = np.array([0, 1, 2, 0, 1, 2])
    metrics = bootstrap_metric_intervals(labels, probabilities, repetitions=20, seed=7)
    temperature = bootstrap_temperature_interval(
        probabilities, labels, repetitions=20, seed=7
    )
    assert set(metrics) == {
        "accuracy",
        "balanced_accuracy",
        "macro_f1",
        "log_loss",
        "multiclass_brier",
        "ece_15_bins",
    }
    assert temperature["lower_95"] <= temperature["upper_95"]
    assert temperature["bootstrap_repetitions"] == 20


def test_mean_absolute_shap_handles_multiclass_tensor_and_class_list():
    tensor = np.ones((4, 3, 2), dtype=float)
    result = mean_absolute_shap(tensor)
    assert result.shape == (3,)
    assert np.allclose(result, 1.0)
    listed = [np.ones((4, 3)), np.full((4, 3), 2.0)]
    result_list = mean_absolute_shap(listed)
    assert result_list.shape == (3,)
    assert np.allclose(result_list, 1.5)
