from __future__ import annotations

from scripts.research.audit_alerce_tap_feature_compatibility import (
    canonical_feature_name,
    summarize_feature_version,
)


def test_canonical_feature_name_maps_filter_suffixes() -> None:
    expected = {"Amplitude_1", "Amplitude_2", "Multiband_period"}
    assert canonical_feature_name("Amplitude", "1", expected) == "Amplitude_1"
    assert canonical_feature_name("Amplitude", "2", expected) == "Amplitude_2"
    assert (
        canonical_feature_name("Multiband_period", "0", expected)
        == "Multiband_period"
    )
    assert canonical_feature_name("unknown", "1", expected) is None


def test_summary_detects_full_numeric_parity() -> None:
    names = ["Amplitude_1", "Amplitude_2"]
    archived = {
        "ZTF18abc": {"Amplitude_1": 1.25, "Amplitude_2": 2.5},
        "ZTF18def": {"Amplitude_1": None, "Amplitude_2": 4.0},
    }
    live = {
        "ZTF18abc": {"Amplitude_1": [1.25], "Amplitude_2": [2.5]},
        "ZTF18def": {"Amplitude_1": [None], "Amplitude_2": [4.0]},
    }

    result = summarize_feature_version("v1", list(archived), names, archived, live)

    assert result["coverage_fraction"] == 1.0
    assert result["numeric_match_fraction"] == 1.0
    assert result["missing_feature_cells"] == 0
    assert result["duplicate_feature_cells"] == 0
    assert result["objects_with_full_numeric_parity"] == 2


def test_summary_detects_missing_and_duplicate_values() -> None:
    names = ["Amplitude_1", "Amplitude_2"]
    archived = {"ZTF18abc": {"Amplitude_1": 1.25, "Amplitude_2": 2.5}}
    live = {"ZTF18abc": {"Amplitude_1": [1.25, 1.25]}}

    result = summarize_feature_version("v1", ["ZTF18abc"], names, archived, live)

    assert result["missing_feature_cells"] == 1
    assert result["duplicate_feature_cells"] == 1
    assert result["coverage_fraction"] == 0.5
    assert result["objects_with_full_numeric_parity"] == 0


def test_summary_rejects_numeric_mismatch() -> None:
    names = ["Amplitude_1"]
    archived = {"ZTF18abc": {"Amplitude_1": 1.0}}
    live = {"ZTF18abc": {"Amplitude_1": [1.01]}}

    result = summarize_feature_version("v1", ["ZTF18abc"], names, archived, live)

    assert result["numeric_match_fraction"] == 0.0
    assert result["objects_with_full_numeric_parity"] == 0
