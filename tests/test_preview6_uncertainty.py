from __future__ import annotations

import numpy as np
import pytest

from ztf_classifier.models.preview6_uncertainty import (
    apply_preview6_abstention_policy,
    apply_preview6_temperature_scaling,
    fit_preview6_temperature_scaler,
    select_preview6_abstention_policy,
)


CLASSES = ("EA", "EW", "RR")
MODEL_SHA = "a" * 64
FEATURE_SHA = "b" * 64
CALIBRATION_DATA_SHA = "c" * 64
POLICY_DATA_SHA = "d" * 64


def _calibration_fixture():
    rng = np.random.default_rng(20261204)
    targets = np.tile(np.arange(3, dtype=int), 30)
    logits = rng.normal(0.0, 0.8, size=(len(targets), 3))
    logits[np.arange(len(targets)), targets] += 1.8
    logits *= 2.5
    logits -= logits.max(axis=1, keepdims=True)
    exp_values = np.exp(logits)
    probabilities = exp_values / exp_values.sum(axis=1, keepdims=True)
    calibration_ids = tuple(f"cal-{index:03d}" for index in range(len(targets)))
    training_ids = tuple(f"train-{index:03d}" for index in range(120))
    test_ids = tuple(f"test-{index:03d}" for index in range(60))
    artifact = fit_preview6_temperature_scaler(
        probabilities,
        targets,
        sample_ids=calibration_ids,
        class_order=CLASSES,
        model_sha256=MODEL_SHA,
        feature_schema_sha256=FEATURE_SHA,
        calibration_dataset_sha256=CALIBRATION_DATA_SHA,
        training_sample_ids=training_ids,
        independent_test_sample_ids=test_ids,
        calibration_split_locked=True,
    )
    return artifact, probabilities, targets, calibration_ids, training_ids, test_ids


def test_preview6_calibration_is_generic_and_model_bound() -> None:
    artifact, probabilities, targets, _, _, _ = _calibration_fixture()

    calibrated = apply_preview6_temperature_scaling(
        probabilities,
        artifact,
        model_sha256=MODEL_SHA,
        feature_schema_sha256=FEATURE_SHA,
        class_order=CLASSES,
    )

    assert calibrated.shape == probabilities.shape
    assert np.isfinite(calibrated).all()
    np.testing.assert_allclose(calibrated.sum(axis=1), 1.0, atol=1e-12)
    assert artifact.sample_count == len(targets)
    assert len(artifact.sha256) == 64
    assert artifact.class_order == CLASSES
    assert np.isfinite(
        [
            artifact.raw_log_loss,
            artifact.calibrated_log_loss,
            artifact.raw_brier,
            artifact.calibrated_brier,
            artifact.raw_ece,
            artifact.calibrated_ece,
        ]
    ).all()


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("model_sha256", "e" * 64, "different model"),
        ("feature_schema_sha256", "f" * 64, "different feature schema"),
    ],
)
def test_preview6_calibration_rejects_mismatched_model_contract(
    field: str,
    value: str,
    message: str,
) -> None:
    artifact, probabilities, *_ = _calibration_fixture()
    kwargs = {
        "model_sha256": MODEL_SHA,
        "feature_schema_sha256": FEATURE_SHA,
        "class_order": CLASSES,
    }
    kwargs[field] = value

    with pytest.raises(ValueError, match=message):
        apply_preview6_temperature_scaling(probabilities, artifact, **kwargs)


def test_preview6_calibration_rejects_reserved_cohort_overlap() -> None:
    _artifact, probabilities, targets, calibration_ids, training_ids, test_ids = (
        _calibration_fixture()
    )
    with pytest.raises(ValueError, match="overlap a reserved cohort"):
        fit_preview6_temperature_scaler(
            probabilities,
            targets,
            sample_ids=calibration_ids,
            class_order=CLASSES,
            model_sha256=MODEL_SHA,
            feature_schema_sha256=FEATURE_SHA,
            calibration_dataset_sha256=CALIBRATION_DATA_SHA,
            training_sample_ids=(*training_ids, calibration_ids[0]),
            independent_test_sample_ids=test_ids,
            calibration_split_locked=True,
        )


def test_preview6_calibration_requires_locked_split_and_valid_hashes() -> None:
    _, probabilities, targets, calibration_ids, training_ids, test_ids = (
        _calibration_fixture()
    )
    with pytest.raises(ValueError, match="explicitly locked"):
        fit_preview6_temperature_scaler(
            probabilities,
            targets,
            sample_ids=calibration_ids,
            class_order=CLASSES,
            model_sha256=MODEL_SHA,
            feature_schema_sha256=FEATURE_SHA,
            calibration_dataset_sha256=CALIBRATION_DATA_SHA,
            training_sample_ids=training_ids,
            independent_test_sample_ids=test_ids,
            calibration_split_locked=False,
        )


def test_preview6_abstention_selects_on_disjoint_policy_cohort_and_applies() -> None:
    calibration, *_ = _calibration_fixture()
    probabilities = np.asarray(
        [
            [0.95, 0.03, 0.02],
            [0.90, 0.05, 0.05],
            [0.80, 0.10, 0.10],
            [0.40, 0.50, 0.10],
            [0.34, 0.33, 0.33],
            [0.45, 0.50, 0.05],
        ],
        dtype=float,
    )
    targets = np.zeros(6, dtype=int)
    policy_ids = tuple(f"policy-{index}" for index in range(6))
    training_ids = tuple(f"train-{index:03d}" for index in range(120))
    calibration_ids = tuple(f"cal-{index:03d}" for index in range(90))
    test_ids = tuple(f"test-{index:03d}" for index in range(60))

    policy = select_preview6_abstention_policy(
        probabilities,
        targets,
        sample_ids=policy_ids,
        class_order=CLASSES,
        model_sha256=MODEL_SHA,
        calibration_artifact_sha256=calibration.sha256,
        feature_schema_sha256=FEATURE_SHA,
        policy_selection_dataset_sha256=POLICY_DATA_SHA,
        training_sample_ids=training_ids,
        calibration_sample_ids=calibration_ids,
        independent_test_sample_ids=test_ids,
        policy_selection_split_locked=True,
        max_risk_target=0.0,
        min_coverage_target=0.5,
    )

    assert policy.measured_coverage == pytest.approx(0.5)
    assert policy.measured_risk == 0.0
    assert policy.confidence_threshold == pytest.approx(0.8)
    assert len(policy.sha256) == 64

    result = apply_preview6_abstention_policy(
        probabilities,
        policy,
        model_sha256=MODEL_SHA,
        calibration_artifact_sha256=calibration.sha256,
        feature_schema_sha256=FEATURE_SHA,
        class_order=CLASSES,
        evidence_valid=(True, True, True, True, False, True),
    )

    assert result.accepted.tolist() == [True, True, True, False, False, False]
    assert result.predicted_class[:3] == ("EA", "EA", "EA")
    assert result.reason == (
        "ACCEPTED",
        "ACCEPTED",
        "ACCEPTED",
        "LOW_CONFIDENCE",
        "INSUFFICIENT_EVIDENCE",
        "LOW_CONFIDENCE",
    )


def test_preview6_abstention_rejects_reserved_cohort_overlap() -> None:
    calibration, *_ = _calibration_fixture()
    probabilities = np.asarray([[0.9, 0.05, 0.05], [0.8, 0.1, 0.1]])
    with pytest.raises(ValueError, match="Policy-selection vs Training"):
        select_preview6_abstention_policy(
            probabilities,
            np.asarray([0, 0]),
            sample_ids=("policy-1", "train-1"),
            class_order=CLASSES,
            model_sha256=MODEL_SHA,
            calibration_artifact_sha256=calibration.sha256,
            feature_schema_sha256=FEATURE_SHA,
            policy_selection_dataset_sha256=POLICY_DATA_SHA,
            training_sample_ids=("train-1",),
            calibration_sample_ids=("cal-1",),
            independent_test_sample_ids=("test-1",),
            policy_selection_split_locked=True,
            max_risk_target=0.5,
            min_coverage_target=0.5,
        )


def test_preview6_abstention_rejects_model_or_calibration_mismatch() -> None:
    calibration, *_ = _calibration_fixture()
    probabilities = np.asarray([[0.9, 0.05, 0.05], [0.8, 0.1, 0.1]])
    policy = select_preview6_abstention_policy(
        probabilities,
        np.asarray([0, 0]),
        sample_ids=("policy-1", "policy-2"),
        class_order=CLASSES,
        model_sha256=MODEL_SHA,
        calibration_artifact_sha256=calibration.sha256,
        feature_schema_sha256=FEATURE_SHA,
        policy_selection_dataset_sha256=POLICY_DATA_SHA,
        training_sample_ids=("train-1",),
        calibration_sample_ids=("cal-1",),
        independent_test_sample_ids=("test-1",),
        policy_selection_split_locked=True,
        max_risk_target=0.5,
        min_coverage_target=0.5,
    )
    with pytest.raises(ValueError, match="different model"):
        apply_preview6_abstention_policy(
            probabilities,
            policy,
            model_sha256="e" * 64,
            calibration_artifact_sha256=calibration.sha256,
            feature_schema_sha256=FEATURE_SHA,
            class_order=CLASSES,
        )
