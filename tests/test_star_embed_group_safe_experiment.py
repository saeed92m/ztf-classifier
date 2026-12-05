from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from scripts.research.evaluate_star_embed_group_safe import (
    extract_features,
    sha256_ids,
)


def _band(offset: float = 0.0) -> dict:
    return {
        "target": [15.0 + offset + index / 100 for index in range(20)],
        "past_feat_dynamic_real": [0.02] * 20,
        "feat_dynamic_real": [0.0] * 20,
        "mjd": [59000.0 + index for index in range(20)],
        "length": 20,
    }


def _row() -> dict:
    return {
        "sourceid": "CSS_TEST_001",
        "class_str": "EW",
        "ra": 120.0,
        "dec": 20.0,
        "period": 0.5,
        "bands_data": {"g": _band(), "r": _band(0.1), "i": None},
    }


def test_feature_adapter_emits_finite_47_feature_schema_without_identity_or_label():
    features = extract_features(_row())

    assert len(features) == 47
    assert "period_days" in features
    assert "g_n" in features
    assert "r_n" in features
    assert not {"sourceid", "class_str", "ra", "dec"}.intersection(features)
    assert all(np.isfinite(value) for value in features.values())


def test_slope_is_invariant_to_joint_time_magnitude_ordering():
    row = _row()
    original = extract_features(row)
    for band in row["bands_data"].values():
        if band is None:
            continue
        order = list(reversed(range(band["length"])))
        for key in ("target", "past_feat_dynamic_real", "feat_dynamic_real", "mjd"):
            band[key] = [band[key][index] for index in order]
    reordered = extract_features(row)

    assert reordered["g_slope_mag_per_day"] == pytest.approx(
        original["g_slope_mag_per_day"]
    )
    assert reordered["r_slope_mag_per_day"] == pytest.approx(
        original["r_slope_mag_per_day"]
    )


def test_feature_adapter_rejects_invalid_period():
    row = _row()
    row["period"] = 0.0

    with pytest.raises(ValueError, match="period must be finite and positive"):
        extract_features(row)


def test_feature_adapter_rejects_nonpositive_uncertainty_only_when_no_valid_points_remain():
    row = _row()
    row["bands_data"]["g"]["past_feat_dynamic_real"] = [0.0] * 20

    with pytest.raises(ValueError, match="no valid photometry points"):
        extract_features(row)


def test_id_hash_is_order_independent_and_keeps_identifier_strings():
    assert sha256_ids(["CSS_B", "CSS_A"]) == sha256_ids(["CSS_A", "CSS_B"])


def test_workflow_uses_single_shell_continuation_for_experiment_command():
    workflow = Path(".github/workflows/scientific-validation.yml").read_text(
        encoding="utf-8"
    )
    start = workflow.index(
        "      - name: Run group-safe XGBoost and LightGBM experiment"
    )
    end = workflow.index("      - name:", start + 10)
    block = workflow[start:end]
    command_lines = [
        line
        for line in block.splitlines()
        if line.lstrip().startswith(
            (
                "python scripts/research/evaluate_star_embed_group_safe.py",
                "--data-dir",
                "--audit-report",
                "--output-dir",
            )
        )
    ]

    assert len(command_lines) == 4
    for line in command_lines[:-1]:
        assert not line.endswith("\\\\")
        assert line.endswith("\\")
    assert not command_lines[-1].endswith("\\")
