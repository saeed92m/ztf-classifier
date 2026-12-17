"""Preview 6 calibration and abstention contracts.

This module is separate from the frozen v0.2.0 15-class uncertainty path.
It provides software primitives only. It does not establish calibration,
scientific validity, or a valid abstention threshold without approved data.
"""

from __future__ import annotations

import collections.abc
import hashlib
import json
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.optimize import minimize_scalar

SCHEMA_VERSION = "preview6-uncertainty-v1"
_EPSILON = 1e-12


def _sha256(value: object) -> str:
    payload = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _validate_digest(value: str, field: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(char not in "0123456789abcdef" for char in value.lower())
    ):
        raise ValueError(f"{field} must be a lowercase SHA-256 digest.")
    return value.lower()


def _validate_class_order(
    class_order: collections.abc.Sequence[str],
) -> tuple[str, ...]:
    if isinstance(class_order, str):
        raise TypeError("class_order must be a sequence of class labels.")
    result = tuple(class_order)
    if len(result) < 2 or any(not isinstance(item, str) or not item for item in result):
        raise ValueError("class_order must contain at least two non-empty labels.")
    if len(set(result)) != len(result):
        raise ValueError("class_order labels must be unique.")
    return result


def _validate_probabilities(
    probabilities: np.ndarray,
    class_count: int,
) -> np.ndarray:
    values = np.asarray(probabilities, dtype=np.float64)
    if values.ndim != 2 or values.shape[1] != class_count:
        raise ValueError("Probability matrix shape does not match the class order.")
    if len(values) == 0 or not np.isfinite(values).all() or (values < 0).any():
        raise ValueError("Probabilities must be non-empty, finite and non-negative.")
    row_sums = values.sum(axis=1)
    if (row_sums <= 0).any() or np.any(np.abs(row_sums - 1.0) > 1e-6):
        raise ValueError("Probability rows must sum to one within 1e-6.")
    return values / row_sums[:, None]


def _validate_targets(y_true: np.ndarray, rows: int, class_count: int) -> np.ndarray:
    targets = np.asarray(y_true, dtype=np.int64)
    if targets.ndim != 1 or len(targets) != rows:
        raise ValueError("Target vector must align with probability rows.")
    if not np.isin(targets, np.arange(class_count)).all():
        raise ValueError("Target indices are outside the declared class order.")
    return targets


def _validate_sample_ids(
    sample_ids: collections.abc.Sequence[str], expected_rows: int
) -> tuple[str, ...]:
    if isinstance(sample_ids, str):
        raise TypeError("sample_ids must be a sequence of unique identifiers.")
    identifiers = tuple(str(item).strip() for item in sample_ids)
    if len(identifiers) != expected_rows or any(not item for item in identifiers):
        raise ValueError(
            "Sample IDs must be non-empty and align with probability rows."
        )
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Sample IDs must be unique.")
    return identifiers


def _validate_disjoint(
    sample_ids: collections.abc.Sequence[str],
    forbidden_sample_ids: collections.abc.Sequence[str],
    role: str,
) -> None:
    overlap = set(sample_ids) & {str(item) for item in forbidden_sample_ids}
    if overlap:
        raise ValueError(
            f"{role} samples overlap a reserved cohort ({len(overlap)} IDs)."
        )


def _log_loss(probabilities: np.ndarray, y_true: np.ndarray) -> float:
    selected = probabilities[np.arange(len(y_true)), y_true]
    return float(-np.mean(np.log(np.clip(selected, _EPSILON, 1.0))))


def _multiclass_brier(probabilities: np.ndarray, y_true: np.ndarray) -> float:
    one_hot = np.eye(probabilities.shape[1], dtype=np.float64)[y_true]
    return float(np.mean(np.sum(np.square(probabilities - one_hot), axis=1)))


def _top_label_ece(
    probabilities: np.ndarray,
    y_true: np.ndarray,
    bins: int = 15,
) -> float:
    confidence = probabilities.max(axis=1)
    predicted = probabilities.argmax(axis=1)
    correct = (predicted == y_true).astype(np.float64)
    edges = np.linspace(0.0, 1.0, bins + 1)
    error = 0.0
    for index in range(bins):
        selected = (confidence > edges[index]) & (confidence <= edges[index + 1])
        if selected.any():
            error += float(selected.mean()) * abs(
                float(correct[selected].mean()) - float(confidence[selected].mean())
            )
    return float(error)


@dataclass(frozen=True)
class Preview6CalibrationArtifact:
    """Immutable temperature-scaling state bound to a model and calibration cohort."""

    temperature: float
    class_order: tuple[str, ...]
    model_sha256: str
    feature_schema_sha256: str
    calibration_dataset_sha256: str
    calibration_sample_ids_sha256: str
    calibration_prediction_sha256: str
    sample_count: int
    raw_log_loss: float
    calibrated_log_loss: float
    raw_brier: float
    calibrated_brier: float
    raw_ece: float
    calibrated_ece: float

    def __post_init__(self) -> None:
        _validate_class_order(self.class_order)
        if not np.isfinite(self.temperature) or self.temperature <= 0:
            raise ValueError("temperature must be finite and positive.")
        for field in (
            "model_sha256",
            "feature_schema_sha256",
            "calibration_dataset_sha256",
            "calibration_sample_ids_sha256",
            "calibration_prediction_sha256",
        ):
            _validate_digest(getattr(self, field), field)
        if self.sample_count < 1:
            raise ValueError("sample_count must be positive.")
        metrics = (
            self.raw_log_loss,
            self.calibrated_log_loss,
            self.raw_brier,
            self.calibrated_brier,
            self.raw_ece,
            self.calibrated_ece,
        )
        if not all(np.isfinite(value) and value >= 0 for value in metrics):
            raise ValueError("Calibration metrics must be finite and non-negative.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "method": "temperature_scaling",
            "temperature": float(self.temperature),
            "class_order": list(self.class_order),
            "model_sha256": self.model_sha256,
            "feature_schema_sha256": self.feature_schema_sha256,
            "calibration_dataset_sha256": self.calibration_dataset_sha256,
            "calibration_sample_ids_sha256": self.calibration_sample_ids_sha256,
            "calibration_prediction_sha256": self.calibration_prediction_sha256,
            "sample_count": self.sample_count,
            "metrics": {
                "raw_log_loss": self.raw_log_loss,
                "calibrated_log_loss": self.calibrated_log_loss,
                "raw_multiclass_brier": self.raw_brier,
                "calibrated_multiclass_brier": self.calibrated_brier,
                "raw_top_label_ece": self.raw_ece,
                "calibrated_top_label_ece": self.calibrated_ece,
            },
        }

    @property
    def sha256(self) -> str:
        return _sha256(self.to_dict())


def fit_preview6_temperature_scaler(
    probabilities: np.ndarray,
    y_true: np.ndarray,
    *,
    sample_ids: collections.abc.Sequence[str],
    class_order: collections.abc.Sequence[str],
    model_sha256: str,
    feature_schema_sha256: str,
    calibration_dataset_sha256: str,
    training_sample_ids: collections.abc.Sequence[str],
    independent_test_sample_ids: collections.abc.Sequence[str],
    calibration_split_locked: bool,
) -> Preview6CalibrationArtifact:
    """Fit temperature scaling on a locked calibration-only cohort.

    The caller must provide the final model's predictions on a dedicated
    calibration cohort. Training and independent-test IDs are checked for
    overlap. The independent test cohort is never used to fit temperature.
    """

    classes = _validate_class_order(class_order)
    if calibration_split_locked is not True:
        raise ValueError("Calibration split must be explicitly locked.")
    values = _validate_probabilities(probabilities, len(classes))
    targets = _validate_targets(y_true, len(values), len(classes))
    identifiers = _validate_sample_ids(sample_ids, len(values))
    _validate_disjoint(identifiers, training_sample_ids, "Calibration")
    _validate_disjoint(identifiers, independent_test_sample_ids, "Calibration")

    model_digest = _validate_digest(model_sha256, "model_sha256")
    schema_digest = _validate_digest(feature_schema_sha256, "feature_schema_sha256")
    dataset_digest = _validate_digest(
        calibration_dataset_sha256, "calibration_dataset_sha256"
    )

    logits = np.log(np.clip(values, _EPSILON, 1.0))

    def objective(temperature: float) -> float:
        scaled = logits / temperature
        scaled -= scaled.max(axis=1, keepdims=True)
        exp_values = np.exp(scaled)
        calibrated = exp_values / exp_values.sum(axis=1, keepdims=True)
        return _log_loss(calibrated, targets)

    result = minimize_scalar(
        objective,
        bounds=(0.05, 10.0),
        method="bounded",
        options={"xatol": 1e-8, "maxiter": 500},
    )
    if not result.success or not np.isfinite(result.x) or result.x <= 0:
        raise RuntimeError(f"Temperature optimization failed: {result.message}")

    temperature = float(result.x)
    scaled = logits / temperature
    scaled -= scaled.max(axis=1, keepdims=True)
    exp_values = np.exp(scaled)
    calibrated = exp_values / exp_values.sum(axis=1, keepdims=True)
    prediction_digest = _sha256(
        {
            "sample_ids": list(identifiers),
            "targets": targets.tolist(),
            "probabilities": values.tolist(),
        }
    )
    return Preview6CalibrationArtifact(
        temperature=temperature,
        class_order=classes,
        model_sha256=model_digest,
        feature_schema_sha256=schema_digest,
        calibration_dataset_sha256=dataset_digest,
        calibration_sample_ids_sha256=_sha256(list(identifiers)),
        calibration_prediction_sha256=prediction_digest,
        sample_count=len(targets),
        raw_log_loss=_log_loss(values, targets),
        calibrated_log_loss=_log_loss(calibrated, targets),
        raw_brier=_multiclass_brier(values, targets),
        calibrated_brier=_multiclass_brier(calibrated, targets),
        raw_ece=_top_label_ece(values, targets),
        calibrated_ece=_top_label_ece(calibrated, targets),
    )


def apply_preview6_temperature_scaling(
    probabilities: np.ndarray,
    artifact: Preview6CalibrationArtifact,
    *,
    model_sha256: str,
    feature_schema_sha256: str,
    class_order: collections.abc.Sequence[str],
) -> np.ndarray:
    """Apply calibration only to the exact model, schema and taxonomy."""

    classes = _validate_class_order(class_order)
    if classes != artifact.class_order:
        raise ValueError("Calibration class order does not match the model taxonomy.")
    if _validate_digest(model_sha256, "model_sha256") != artifact.model_sha256:
        raise ValueError("Calibration artifact belongs to a different model.")
    if (
        _validate_digest(feature_schema_sha256, "feature_schema_sha256")
        != artifact.feature_schema_sha256
    ):
        raise ValueError("Calibration artifact belongs to a different feature schema.")
    values = _validate_probabilities(probabilities, len(classes))
    logits = np.log(np.clip(values, _EPSILON, 1.0)) / artifact.temperature
    logits -= logits.max(axis=1, keepdims=True)
    exp_values = np.exp(logits)
    return exp_values / exp_values.sum(axis=1, keepdims=True)


@dataclass(frozen=True)
class Preview6AbstentionPolicy:
    """Versioned confidence-rejection policy selected without test data."""

    confidence_threshold: float
    max_risk_target: float
    min_coverage_target: float
    measured_coverage: float
    measured_risk: float
    sample_count: int
    class_order: tuple[str, ...]
    model_sha256: str
    calibration_artifact_sha256: str
    feature_schema_sha256: str
    policy_selection_dataset_sha256: str
    policy_selection_sample_ids_sha256: str

    def __post_init__(self) -> None:
        _validate_class_order(self.class_order)
        for value, name in (
            (self.confidence_threshold, "confidence_threshold"),
            (self.max_risk_target, "max_risk_target"),
            (self.min_coverage_target, "min_coverage_target"),
            (self.measured_coverage, "measured_coverage"),
            (self.measured_risk, "measured_risk"),
        ):
            if not np.isfinite(value) or not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between zero and one.")
        if self.sample_count < 1:
            raise ValueError("sample_count must be positive.")
        for field in (
            "model_sha256",
            "calibration_artifact_sha256",
            "feature_schema_sha256",
            "policy_selection_dataset_sha256",
            "policy_selection_sample_ids_sha256",
        ):
            _validate_digest(getattr(self, field), field)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "method": "max_calibrated_probability_threshold",
            "confidence_threshold": self.confidence_threshold,
            "max_risk_target": self.max_risk_target,
            "min_coverage_target": self.min_coverage_target,
            "measured_coverage": self.measured_coverage,
            "measured_risk": self.measured_risk,
            "sample_count": self.sample_count,
            "class_order": list(self.class_order),
            "model_sha256": self.model_sha256,
            "calibration_artifact_sha256": self.calibration_artifact_sha256,
            "feature_schema_sha256": self.feature_schema_sha256,
            "policy_selection_dataset_sha256": self.policy_selection_dataset_sha256,
            "policy_selection_sample_ids_sha256": (
                self.policy_selection_sample_ids_sha256
            ),
        }

    @property
    def sha256(self) -> str:
        return _sha256(self.to_dict())


def select_preview6_abstention_policy(
    calibrated_probabilities: np.ndarray,
    y_true: np.ndarray,
    *,
    sample_ids: collections.abc.Sequence[str],
    class_order: collections.abc.Sequence[str],
    model_sha256: str,
    calibration_artifact_sha256: str,
    feature_schema_sha256: str,
    policy_selection_dataset_sha256: str,
    training_sample_ids: collections.abc.Sequence[str],
    calibration_sample_ids: collections.abc.Sequence[str],
    independent_test_sample_ids: collections.abc.Sequence[str],
    policy_selection_split_locked: bool,
    max_risk_target: float,
    min_coverage_target: float,
) -> Preview6AbstentionPolicy:
    """Select a confidence threshold on a dedicated policy-selection cohort.

    The independent test cohort is excluded from threshold selection. The
    returned coverage and risk are selection-set diagnostics, not test results.
    """

    classes = _validate_class_order(class_order)
    if policy_selection_split_locked is not True:
        raise ValueError("Abstention policy-selection split must be explicitly locked.")
    if not 0.0 <= max_risk_target <= 1.0:
        raise ValueError("max_risk_target must be between zero and one.")
    if not 0.0 < min_coverage_target <= 1.0:
        raise ValueError("min_coverage_target must be in (0, 1].")

    values = _validate_probabilities(calibrated_probabilities, len(classes))
    targets = _validate_targets(y_true, len(values), len(classes))
    identifiers = _validate_sample_ids(sample_ids, len(values))
    for reserved, role in (
        (training_sample_ids, "Training"),
        (calibration_sample_ids, "Calibration"),
        (independent_test_sample_ids, "Independent-test"),
    ):
        _validate_disjoint(identifiers, reserved, f"Policy-selection vs {role}")

    confidence = values.max(axis=1)
    predicted = values.argmax(axis=1)
    correct = predicted == targets
    candidates = np.unique(confidence)
    accepted_options: list[tuple[float, float, float]] = []
    for threshold in candidates:
        accepted = confidence >= threshold
        coverage = float(accepted.mean())
        if not accepted.any() or coverage < min_coverage_target:
            continue
        risk = float((~correct[accepted]).mean())
        if risk <= max_risk_target:
            accepted_options.append((coverage, float(threshold), risk))

    if not accepted_options:
        raise ValueError(
            "No abstention threshold satisfies both the maximum risk and "
            "minimum coverage targets."
        )

    # Maximize coverage while satisfying the predeclared risk target.
    coverage, threshold, risk = max(
        accepted_options,
        key=lambda item: (item[0], -item[1]),
    )
    return Preview6AbstentionPolicy(
        confidence_threshold=threshold,
        max_risk_target=float(max_risk_target),
        min_coverage_target=float(min_coverage_target),
        measured_coverage=coverage,
        measured_risk=risk,
        sample_count=len(targets),
        class_order=classes,
        model_sha256=_validate_digest(model_sha256, "model_sha256"),
        calibration_artifact_sha256=_validate_digest(
            calibration_artifact_sha256, "calibration_artifact_sha256"
        ),
        feature_schema_sha256=_validate_digest(
            feature_schema_sha256, "feature_schema_sha256"
        ),
        policy_selection_dataset_sha256=_validate_digest(
            policy_selection_dataset_sha256, "policy_selection_dataset_sha256"
        ),
        policy_selection_sample_ids_sha256=_sha256(list(identifiers)),
    )


@dataclass(frozen=True)
class Preview6AbstentionResult:
    """Per-sample accepted prediction or explicit abstention."""

    predicted_class: tuple[str | None, ...]
    confidence: np.ndarray
    accepted: np.ndarray
    reason: tuple[str, ...]


def apply_preview6_abstention_policy(
    calibrated_probabilities: np.ndarray,
    policy: Preview6AbstentionPolicy,
    *,
    model_sha256: str,
    calibration_artifact_sha256: str,
    feature_schema_sha256: str,
    class_order: collections.abc.Sequence[str],
    evidence_valid: collections.abc.Sequence[bool] | None = None,
) -> Preview6AbstentionResult:
    """Apply a locked policy; missing scientific evidence always abstains."""

    classes = _validate_class_order(class_order)
    if classes != policy.class_order:
        raise ValueError("Abstention policy class order does not match.")
    if _validate_digest(model_sha256, "model_sha256") != policy.model_sha256:
        raise ValueError("Abstention policy belongs to a different model.")
    if (
        _validate_digest(calibration_artifact_sha256, "calibration_artifact_sha256")
        != policy.calibration_artifact_sha256
    ):
        raise ValueError(
            "Abstention policy belongs to a different calibration artifact."
        )
    if (
        _validate_digest(feature_schema_sha256, "feature_schema_sha256")
        != policy.feature_schema_sha256
    ):
        raise ValueError("Abstention policy belongs to a different feature schema.")

    values = _validate_probabilities(calibrated_probabilities, len(classes))
    if evidence_valid is None:
        valid = np.ones(len(values), dtype=bool)
    else:
        valid = np.asarray(evidence_valid, dtype=bool)
        if valid.ndim != 1 or len(valid) != len(values):
            raise ValueError("evidence_valid must align with probability rows.")

    confidence = values.max(axis=1)
    predicted_indices = values.argmax(axis=1)
    accepted = valid & (confidence >= policy.confidence_threshold)
    labels = tuple(
        classes[int(index)] if accepted[row] else None
        for row, index in enumerate(predicted_indices)
    )
    reasons = tuple(
        "ACCEPTED"
        if accepted[row]
        else "INSUFFICIENT_EVIDENCE"
        if not valid[row]
        else "LOW_CONFIDENCE"
        for row in range(len(values))
    )
    confidence.setflags(write=False)
    accepted.setflags(write=False)
    return Preview6AbstentionResult(
        predicted_class=labels,
        confidence=confidence,
        accepted=accepted,
        reason=reasons,
    )


__all__ = [
    "Preview6AbstentionPolicy",
    "Preview6AbstentionResult",
    "Preview6CalibrationArtifact",
    "apply_preview6_abstention_policy",
    "apply_preview6_temperature_scaling",
    "fit_preview6_temperature_scaler",
    "select_preview6_abstention_policy",
]
