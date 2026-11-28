from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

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

