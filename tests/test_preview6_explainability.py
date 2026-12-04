from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from lightgbm import LGBMClassifier
from xgboost import XGBClassifier

import ztf_classifier.models.preview6_explainability as explainability


CLASSES = ("EA", "EW", "RR")


def _dataset() -> tuple[pd.DataFrame, np.ndarray]:
    rng = np.random.default_rng(20261204)
    features = pd.DataFrame(
        rng.normal(size=(90, 4)),
        columns=("amplitude", "period", "color", "sampling"),
    )
    targets = np.tile(np.arange(3, dtype=int), 30)
    features["amplitude"] += targets * 0.8
    features["period"] += targets * 0.4
    return features, targets


@pytest.mark.parametrize("model_family", ["xgboost", "lightgbm"])
def test_preview6_treeshap_is_model_bound_and_additive(model_family: str) -> None:
    features, targets = _dataset()
    if model_family == "xgboost":
        estimator = XGBClassifier(
            objective="multi:softprob",
            num_class=3,
            eval_metric="mlogloss",
            n_estimators=20,
            max_depth=3,
            tree_method="hist",
            device="cpu",
            random_state=42,
            n_jobs=1,
            verbosity=0,
        )
    else:
        estimator = LGBMClassifier(
            objective="multiclass",
            num_class=3,
            n_estimators=20,
            max_depth=3,
            num_leaves=7,
            random_state=42,
            n_jobs=1,
            deterministic=True,
            force_col_wise=True,
            verbosity=-1,
        )
    estimator.fit(features, targets)

    feature_names = tuple(features.columns)
    model_sha = explainability._tree_model_sha256(estimator, model_family)
    schema_sha = explainability._feature_schema_sha256(feature_names)
    evidence = explainability.explain_preview6_tree_model(
        estimator,
        features.iloc[:12].copy(),
        model_family=model_family,
        model_sha256=model_sha,
        feature_schema_sha256=schema_sha,
        expected_model_sha256=model_sha,
        expected_feature_schema_sha256=schema_sha,
        feature_names=feature_names,
        class_order=CLASSES,
        sample_ids=tuple(f"sample-{index}" for index in range(12)),
    )

    assert evidence.values.shape == (12, 4, 3)
    assert evidence.base_values.shape == (12, 3)
    assert evidence.raw_model_outputs.shape == (12, 3)
    assert evidence.additivity_max_abs_error <= 1e-4
    assert len(evidence.top_features) == 4
    assert len(evidence.evidence_sha256) == 64
    assert not evidence.values.flags.writeable


def test_preview6_treeshap_rejects_mismatched_model_hash() -> None:
    features, targets = _dataset()
    estimator = XGBClassifier(
        objective="multi:softprob",
        num_class=3,
        eval_metric="mlogloss",
        n_estimators=10,
        max_depth=2,
        tree_method="hist",
        device="cpu",
        random_state=42,
        n_jobs=1,
        verbosity=0,
    )
    estimator.fit(features, targets)
    names = tuple(features.columns)
    model_sha = explainability._tree_model_sha256(estimator, "xgboost")
    schema_sha = explainability._feature_schema_sha256(names)

    with pytest.raises(ValueError, match="approved model hash"):
        explainability.explain_preview6_tree_model(
            estimator,
            features.iloc[:4].copy(),
            model_family="xgboost",
            model_sha256=model_sha,
            feature_schema_sha256=schema_sha,
            expected_model_sha256="0" * 64,
            expected_feature_schema_sha256=schema_sha,
            feature_names=names,
            class_order=CLASSES,
            sample_ids=("a", "b", "c", "d"),
        )


def test_preview6_treeshap_rejects_schema_order_mismatch() -> None:
    features, targets = _dataset()
    estimator = XGBClassifier(
        objective="multi:softprob",
        num_class=3,
        eval_metric="mlogloss",
        n_estimators=10,
        max_depth=2,
        tree_method="hist",
        device="cpu",
        random_state=42,
        n_jobs=1,
        verbosity=0,
    )
    estimator.fit(features, targets)
    names = tuple(features.columns)
    model_sha = explainability._tree_model_sha256(estimator, "xgboost")
    schema_sha = explainability._feature_schema_sha256(names)

    with pytest.raises(ValueError, match="ordered schema"):
        explainability.explain_preview6_tree_model(
            estimator,
            features.iloc[:4].copy(),
            model_family="xgboost",
            model_sha256=model_sha,
            feature_schema_sha256=schema_sha,
            expected_model_sha256=model_sha,
            expected_feature_schema_sha256="1" * 64,
            feature_names=names,
            class_order=CLASSES,
            sample_ids=("a", "b", "c", "d"),
        )
