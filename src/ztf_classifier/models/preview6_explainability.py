"""Model-bound TreeSHAP evidence for Preview 6 experiments.

SHAP values explain model outputs. They do not establish causal effects,
astrophysical validity, or scientific correctness of the training labels.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import shap


def _digest(value: str, field: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(char not in "0123456789abcdef" for char in value.lower())
    ):
        raise ValueError(f"{field} must be a SHA-256 digest.")
    return value.lower()


def _canonical_sha256(payload: object) -> str:
    return hashlib.sha256(
        json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()


def _tree_model_sha256(estimator: Any, model_family: str) -> str:
    """Hash the serialized tree ensemble, not a caller-supplied label."""
    if model_family == "xgboost":
        if not hasattr(estimator, "get_booster"):
            raise TypeError("XGBoost estimator does not expose a booster.")
        payload = bytes(estimator.get_booster().save_raw(raw_format="json"))
    elif model_family == "lightgbm":
        booster = getattr(estimator, "booster_", None)
        if booster is None:
            raise TypeError("LightGBM estimator is not fitted.")
        payload = booster.model_to_string().encode("utf-8")
    else:
        raise ValueError("model_family must be 'xgboost' or 'lightgbm'.")
    return hashlib.sha256(payload).hexdigest()


def _feature_schema_sha256(feature_names: Sequence[str]) -> str:
    return _canonical_sha256(
        {"schema": "preview6-feature-schema-v1", "features": list(feature_names)}
    )


@dataclass(frozen=True)
class Preview6SHAPEvidence:
    """Immutable TreeSHAP values and additivity diagnostics."""

    model_family: str
    model_sha256: str
    feature_schema_sha256: str
    class_order: tuple[str, ...]
    feature_names: tuple[str, ...]
    sample_ids: tuple[str, ...]
    values: np.ndarray
    base_values: np.ndarray
    raw_model_outputs: np.ndarray
    mean_absolute_by_feature: np.ndarray
    additivity_max_abs_error: float
    evidence_sha256: str

    def __post_init__(self) -> None:
        _digest(self.model_sha256, "model_sha256")
        _digest(self.feature_schema_sha256, "feature_schema_sha256")
        if self.model_family not in ("xgboost", "lightgbm"):
            raise ValueError("model_family must be 'xgboost' or 'lightgbm'.")
        if len(self.class_order) < 2 or len(set(self.class_order)) != len(
            self.class_order
        ):
            raise ValueError("class_order must contain at least two unique labels.")
        if len(self.feature_names) < 1 or len(set(self.feature_names)) != len(
            self.feature_names
        ):
            raise ValueError("feature_names must be non-empty and unique.")
        if len(self.sample_ids) < 1 or len(set(self.sample_ids)) != len(
            self.sample_ids
        ):
            raise ValueError("sample_ids must be non-empty and unique.")

        values = np.asarray(self.values, dtype=np.float64).copy()
        base_values = np.asarray(self.base_values, dtype=np.float64).copy()
        raw_outputs = np.asarray(self.raw_model_outputs, dtype=np.float64).copy()
        importance = np.asarray(self.mean_absolute_by_feature, dtype=np.float64).copy()

        expected_shape = (
            len(self.sample_ids),
            len(self.feature_names),
            len(self.class_order),
        )
        if values.shape != expected_shape:
            raise ValueError(f"SHAP values must have shape {expected_shape}.")
        expected_output_shape = (len(self.sample_ids), len(self.class_order))
        if base_values.shape != expected_output_shape:
            raise ValueError("SHAP base values have an invalid shape.")
        if raw_outputs.shape != expected_output_shape:
            raise ValueError("Raw model outputs have an invalid shape.")
        if importance.shape != (len(self.feature_names),):
            raise ValueError("Feature importance has an invalid shape.")
        if not all(
            np.isfinite(array).all()
            for array in (values, base_values, raw_outputs, importance)
        ):
            raise ValueError("SHAP evidence must contain only finite values.")
        if not np.isfinite(self.additivity_max_abs_error) or (
            self.additivity_max_abs_error < 0
        ):
            raise ValueError("SHAP additivity error must be finite and non-negative.")
        _digest(self.evidence_sha256, "evidence_sha256")

        for array in (values, base_values, raw_outputs, importance):
            array.setflags(write=False)
        object.__setattr__(self, "values", values)
        object.__setattr__(self, "base_values", base_values)
        object.__setattr__(self, "raw_model_outputs", raw_outputs)
        object.__setattr__(self, "mean_absolute_by_feature", importance)

    @property
    def top_features(self) -> tuple[str, ...]:
        """Return features ranked by mean absolute SHAP value."""
        order = np.argsort(self.mean_absolute_by_feature)[::-1]
        return tuple(self.feature_names[int(index)] for index in order)


def explain_preview6_tree_model(
    estimator: Any,
    features: pd.DataFrame,
    *,
    model_family: str,
    model_sha256: str,
    feature_schema_sha256: str,
    expected_model_sha256: str,
    expected_feature_schema_sha256: str,
    feature_names: Sequence[str],
    class_order: Sequence[str],
    sample_ids: Sequence[str],
    additivity_tolerance: float = 1e-4,
) -> Preview6SHAPEvidence:
    """Compute TreeSHAP and verify additivity against raw tree outputs.

    The caller must pass the serialized tree-model content hash and ordered
    feature-schema hash from the same immutable experiment manifest. This
    function verifies both against the loaded estimator and input columns.
    It does not infer or validate astrophysical class meaning.
    """

    model_digest = _digest(model_sha256, "model_sha256")
    expected_model_digest = _digest(expected_model_sha256, "expected_model_sha256")
    schema_digest = _digest(feature_schema_sha256, "feature_schema_sha256")
    expected_schema_digest = _digest(
        expected_feature_schema_sha256, "expected_feature_schema_sha256"
    )
    if model_family not in ("xgboost", "lightgbm"):
        raise ValueError("model_family must be 'xgboost' or 'lightgbm'.")
    names = tuple(feature_names)
    classes = tuple(class_order)
    actual_model_digest = _tree_model_sha256(estimator, model_family)
    if model_digest != expected_model_digest or model_digest != actual_model_digest:
        raise ValueError("Loaded model content does not match the approved model hash.")
    if (
        schema_digest != expected_schema_digest
        or schema_digest != _feature_schema_sha256(names)
    ):
        raise ValueError(
            "Feature schema hash does not match the approved ordered schema."
        )
    identifiers = tuple(str(item).strip() for item in sample_ids)
    if not names or len(set(names)) != len(names):
        raise ValueError("feature_names must be non-empty and unique.")
    if len(classes) < 2 or len(set(classes)) != len(classes):
        raise ValueError("class_order must contain at least two unique labels.")
    if len(identifiers) != len(features) or any(not item for item in identifiers):
        raise ValueError("sample_ids must be non-empty and align with feature rows.")
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("sample_ids must be unique.")
    if tuple(features.columns) != names:
        raise ValueError("Feature columns do not match the declared ordered schema.")
    if not np.isfinite(float(additivity_tolerance)) or additivity_tolerance <= 0:
        raise ValueError("additivity_tolerance must be finite and positive.")

    matrix = features.apply(pd.to_numeric, errors="coerce").to_numpy(dtype=np.float64)
    if matrix.ndim != 2 or not np.isfinite(matrix).all():
        raise ValueError("SHAP features must be a finite numeric matrix.")

    model_classes = np.asarray(getattr(estimator, "classes_", []), dtype=int)
    if not np.array_equal(model_classes, np.arange(len(classes), dtype=int)):
        raise ValueError("Estimator class indices do not match the declared taxonomy.")

    explainer = shap.TreeExplainer(
        estimator,
        model_output="raw",
        feature_perturbation="tree_path_dependent",
    )
    explanation = explainer(features)
    shap_values = np.asarray(explanation.values, dtype=np.float64)
    base_values = np.asarray(explanation.base_values, dtype=np.float64)

    expected_shap_shape = (len(features), len(names), len(classes))
    if shap_values.shape != expected_shap_shape:
        raise ValueError(
            f"TreeSHAP returned shape {shap_values.shape}; "
            f"expected {expected_shap_shape}."
        )

    if base_values.shape == (len(classes),):
        base_values = np.broadcast_to(
            base_values[np.newaxis, :],
            (len(features), len(classes)),
        ).copy()
    if base_values.shape != (len(features), len(classes)):
        raise ValueError("TreeSHAP base values do not match the multiclass output.")

    if model_family == "xgboost":
        raw_outputs = np.asarray(
            estimator.predict(features, output_margin=True),
            dtype=np.float64,
        )
    else:
        raw_outputs = np.asarray(
            estimator.predict(features, raw_score=True),
            dtype=np.float64,
        )
    if raw_outputs.shape != (len(features), len(classes)):
        raise ValueError("Estimator raw outputs do not match the declared taxonomy.")

    reconstructed = shap_values.sum(axis=1) + base_values
    additivity_error = float(np.max(np.abs(reconstructed - raw_outputs)))
    if additivity_error > additivity_tolerance:
        raise ValueError(
            "TreeSHAP additivity check failed: "
            f"{additivity_error} > {additivity_tolerance}."
        )

    importance = np.mean(np.abs(shap_values), axis=(0, 2))
    evidence_digest = _canonical_sha256(
        {
            "schema": "preview6-treeshap-evidence-v1",
            "model_family": model_family,
            "model_sha256": model_digest,
            "feature_schema_sha256": schema_digest,
            "class_order": list(classes),
            "feature_names": list(names),
            "sample_ids": list(identifiers),
            "values": shap_values.tolist(),
            "base_values": base_values.tolist(),
            "raw_model_outputs": raw_outputs.tolist(),
            "additivity_max_abs_error": additivity_error,
        }
    )

    return Preview6SHAPEvidence(
        model_family=model_family,
        model_sha256=model_digest,
        feature_schema_sha256=schema_digest,
        class_order=classes,
        feature_names=names,
        sample_ids=identifiers,
        values=shap_values,
        base_values=base_values,
        raw_model_outputs=raw_outputs,
        mean_absolute_by_feature=importance,
        additivity_max_abs_error=additivity_error,
        evidence_sha256=evidence_digest,
    )


__all__ = [
    "Preview6SHAPEvidence",
    "_feature_schema_sha256",
    "_tree_model_sha256",
    "explain_preview6_tree_model",
]
