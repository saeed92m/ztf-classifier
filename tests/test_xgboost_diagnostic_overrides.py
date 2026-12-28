"""Tests for diagnostic-only XGBoost sampling overrides."""

from __future__ import annotations

import pytest
import xgboost as xgb

from scripts.diagnose_xgboost_serialized_inference import (
    build_diagnostic_model,
)


class StubTrainingEngine:
    """Return a fresh baseline classifier without loading scientific data."""

    def _build_model(self) -> xgb.XGBClassifier:
        return xgb.XGBClassifier(
            tree_method="hist",
            n_estimators=10,
            random_state=42,
            subsample=0.85,
            colsample_bytree=0.85,
            colsample_bylevel=1.0,
            colsample_bynode=1.0,
        )


def test_no_overrides_preserve_baseline_parameters() -> None:
    engine = StubTrainingEngine()
    baseline_params = engine._build_model().get_params()

    model = build_diagnostic_model(engine, "hist")

    assert isinstance(model, xgb.XGBClassifier)
    params = model.get_params()
    for name in (
        "tree_method",
        "subsample",
        "colsample_bytree",
        "colsample_bylevel",
        "colsample_bynode",
        "random_state",
        "n_estimators",
    ):
        assert params[name] == baseline_params[name]


def test_row_sampling_override_does_not_change_feature_sampling() -> None:
    engine = StubTrainingEngine()
    baseline = engine._build_model()

    model = build_diagnostic_model(
        engine,
        "hist",
        {"subsample": 1.0},
    )

    assert model is not baseline
    assert model.get_params()["subsample"] == 1.0
    assert model.get_params()["colsample_bytree"] == 0.85
    assert baseline.get_params()["subsample"] == 0.85


def test_single_thread_override_does_not_mutate_baseline_parameters() -> None:
    engine = StubTrainingEngine()
    baseline_params = engine._build_model().get_params()

    model = build_diagnostic_model(
        engine,
        "hist",
        {"n_jobs": 1},
    )

    assert model.get_params()["n_jobs"] == 1
    assert baseline_params["n_jobs"] is None
    assert model.get_params()["subsample"] == 0.85
    assert model.get_params()["colsample_bytree"] == 0.85


def test_feature_sampling_override_does_not_change_row_sampling() -> None:
    engine = StubTrainingEngine()

    model = build_diagnostic_model(
        engine,
        "hist",
        {"colsample_bytree": 1.0},
    )

    assert model.get_params()["subsample"] == 0.85
    assert model.get_params()["colsample_bytree"] == 1.0


def test_exact_method_and_sampling_overrides_are_combined() -> None:
    engine = StubTrainingEngine()

    model = build_diagnostic_model(
        engine,
        "exact",
        {"subsample": 1.0, "colsample_bytree": 1.0},
    )

    params = model.get_params()
    assert params["tree_method"] == "exact"
    assert params["subsample"] == 1.0
    assert params["colsample_bytree"] == 1.0


@pytest.mark.parametrize(
    "overrides",
    [
        {"unknown_parameter": 1.0},
        {"subsample": 0.0},
        {"subsample": 1.01},
        {"colsample_bytree": -0.1},
        {"n_jobs": 0},
        {"n_jobs": -1},
        {"n_jobs": 1.5},
    ],
)
def test_invalid_diagnostic_overrides_are_rejected(
    overrides: dict[str, float],
) -> None:
    with pytest.raises(ValueError):
        build_diagnostic_model(
            StubTrainingEngine(),
            "hist",
            overrides,
        )
