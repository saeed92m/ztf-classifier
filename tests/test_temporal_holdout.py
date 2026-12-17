from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from ztf_classifier.validation.temporal_holdout import (
    build_temporal_group_holdout,
)


def _dataset() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "sample_id": "train-1",
                "group_id": "source-train",
                "class_label": "RR",
                "first_obs": 1.0,
                "last_obs": 2.0,
                "label_time": 3.0,
            },
            {
                "sample_id": "test-1",
                "group_id": "source-test",
                "class_label": "EA",
                "first_obs": 6.0,
                "last_obs": 7.0,
                "label_time": 8.0,
            },
            {
                "sample_id": "cross-1",
                "group_id": "source-cross",
                "class_label": "RR",
                "first_obs": 4.0,
                "last_obs": 6.0,
                "label_time": 7.0,
            },
            {
                "sample_id": "late-label-1",
                "group_id": "source-late-label",
                "class_label": "EA",
                "first_obs": 1.0,
                "last_obs": 2.0,
                "label_time": 6.0,
            },
            {
                "sample_id": "known-test-1",
                "group_id": "source-known-test",
                "class_label": "RR",
                "first_obs": 6.0,
                "last_obs": 7.0,
                "label_time": 4.0,
            },
        ]
    )


def _build(frame: pd.DataFrame):
    return build_temporal_group_holdout(
        frame,
        sample_id_column="sample_id",
        group_column="group_id",
        target_column="class_label",
        first_observation_column="first_obs",
        last_observation_column="last_obs",
        label_available_column="label_time",
        class_order=("RR", "EA"),
        cutoff=5.0,
        time_basis="MJD_UTC",
        source_manifest_sha256="1" * 64,
        identity_manifest_sha256="2" * 64,
        label_manifest_sha256="3" * 64,
        time_normalization_manifest_sha256="4" * 64,
    )


def test_temporal_holdout_assigns_whole_groups_and_records_exclusions() -> None:
    result = _build(_dataset())
    assignments = result.assignments.set_index("sample_id")

    assert assignments.loc["train-1", "role"] == "training"
    assert assignments.loc["test-1", "role"] == "independent_test"
    assert assignments.loc["cross-1", "exclusion_reason"] == (
        "OBSERVATION_WINDOW_CROSSES_CUTOFF"
    )
    assert assignments.loc["late-label-1", "exclusion_reason"] == (
        "TRAIN_LABEL_NOT_AVAILABLE_AT_CUTOFF"
    )
    assert assignments.loc["known-test-1", "exclusion_reason"] == (
        "TEST_LABEL_PREEXISTED_AT_CUTOFF"
    )

    training_groups = set(
        assignments.loc[assignments["role"] == "training", "group_id"]
    )
    test_groups = set(
        assignments.loc[assignments["role"] == "independent_test", "group_id"]
    )
    assert training_groups.isdisjoint(test_groups)
    assert result.metadata["sample_counts_by_role"] == {
        "training": 1,
        "independent_test": 1,
        "excluded": 3,
    }
    assert result.metadata["group_counts_by_role"] == {
        "training": 1,
        "independent_test": 1,
        "excluded": 3,
    }
    assert result.metadata["missing_classes_by_role"]["training"] == ["EA"]
    assert result.metadata["missing_classes_by_role"]["independent_test"] == ["RR"]
    assert len(result.sha256) == 64


def test_temporal_holdout_is_invariant_to_input_row_order() -> None:
    frame = _dataset()
    first = _build(frame)
    second = _build(frame.sample(frac=1.0, random_state=91).reset_index(drop=True))

    assert first.sha256 == second.sha256
    pd.testing.assert_frame_equal(
        first.assignments.reset_index(drop=True),
        second.assignments.reset_index(drop=True),
    )


def test_temporal_holdout_rejects_mixed_labels_within_source_group() -> None:
    frame = _dataset()
    frame.loc[1, "group_id"] = "source-train"

    with pytest.raises(ValueError, match="more than one target class"):
        _build(frame)


@pytest.mark.parametrize(
    ("column", "value", "message"),
    [
        ("sample_id", "", "must be non-empty"),
        ("group_id", "  ", "must be non-empty"),
        ("first_obs", np.inf, "finite normalized time values"),
        ("last_obs", np.nan, "cannot be null"),
        ("label_time", "not-a-time", "finite normalized time values"),
    ],
)
def test_temporal_holdout_rejects_invalid_identifiers_or_times(
    column: str,
    value: object,
    message: str,
) -> None:
    frame = _dataset()
    if column == "label_time" and value == "not-a-time":
        frame[column] = frame[column].astype(object)
    frame.loc[0, column] = value

    with pytest.raises(ValueError, match=message):
        _build(frame)


def test_temporal_holdout_rejects_reversed_observation_window() -> None:
    frame = _dataset()
    frame.loc[0, "first_obs"] = 3.0
    frame.loc[0, "last_obs"] = 2.0

    with pytest.raises(ValueError, match="First-observation time"):
        _build(frame)


def test_temporal_holdout_rejects_duplicate_sample_ids() -> None:
    frame = _dataset()
    frame.loc[1, "sample_id"] = frame.loc[0, "sample_id"]

    with pytest.raises(ValueError, match="sample IDs must be unique"):
        _build(frame)


def test_temporal_holdout_rejects_invalid_provenance_hashes() -> None:
    with pytest.raises(ValueError, match="identity_manifest_sha256"):
        build_temporal_group_holdout(
            _dataset(),
            sample_id_column="sample_id",
            group_column="group_id",
            target_column="class_label",
            first_observation_column="first_obs",
            last_observation_column="last_obs",
            label_available_column="label_time",
            class_order=("RR", "EA"),
            cutoff=5.0,
            time_basis="MJD_UTC",
            source_manifest_sha256="1" * 64,
            identity_manifest_sha256="not-a-hash",
            label_manifest_sha256="3" * 64,
            time_normalization_manifest_sha256="4" * 64,
        )


def test_temporal_holdout_rejects_empty_training_or_test_role() -> None:
    frame = _dataset().query("first_obs <= 5").copy()

    with pytest.raises(ValueError, match="must contain training and independent-test"):
        _build(frame)


def test_temporal_holdout_keeps_every_sample_from_a_source_group_together() -> None:
    frame = _dataset()
    extra = frame.iloc[[0]].copy()
    extra.loc[:, "sample_id"] = "train-2"
    extra.loc[:, "first_obs"] = 2.0
    extra.loc[:, "last_obs"] = 3.0
    frame = pd.concat([frame, extra], ignore_index=True)

    result = _build(frame)
    group_rows = result.assignments.loc[
        result.assignments["group_id"] == "source-train"
    ]
    assert set(group_rows["sample_id"]) == {"train-1", "train-2"}
    assert set(group_rows["role"]) == {"training"}


def test_temporal_holdout_excludes_all_samples_when_a_group_crosses_cutoff() -> None:
    frame = _dataset()
    extra = frame.loc[frame["group_id"] == "source-cross"].iloc[[0]].copy()
    extra.loc[:, "sample_id"] = "crossing-2"
    extra.loc[:, "first_obs"] = 4.0
    extra.loc[:, "last_obs"] = 6.0
    extra.loc[:, "label_time"] = 7.0
    frame = pd.concat([frame, extra], ignore_index=True)

    result = _build(frame)
    group_rows = result.assignments.loc[
        result.assignments["group_id"] == "source-cross"
    ]
    assert set(group_rows["sample_id"]) == {"cross-1", "crossing-2"}
    assert set(group_rows["role"]) == {"excluded"}
    assert set(group_rows["exclusion_reason"]) == {"OBSERVATION_WINDOW_CROSSES_CUTOFF"}


def test_temporal_holdout_rejects_string_class_order() -> None:
    with pytest.raises(TypeError, match="sequence of class labels"):
        build_temporal_group_holdout(
            _dataset(),
            sample_id_column="sample_id",
            group_column="group_id",
            target_column="class_label",
            first_observation_column="first_obs",
            last_observation_column="last_obs",
            label_available_column="label_time",
            class_order="RR",
            cutoff=5.0,
            time_basis="MJD_UTC",
            source_manifest_sha256="1" * 64,
            identity_manifest_sha256="2" * 64,
            label_manifest_sha256="3" * 64,
            time_normalization_manifest_sha256="4" * 64,
        )


def test_temporal_holdout_rejects_non_numeric_cutoff() -> None:
    with pytest.raises(ValueError, match="finite number"):
        build_temporal_group_holdout(
            _dataset(),
            sample_id_column="sample_id",
            group_column="group_id",
            target_column="class_label",
            first_observation_column="first_obs",
            last_observation_column="last_obs",
            label_available_column="label_time",
            class_order=("RR", "EA"),
            cutoff="not-a-time",
            time_basis="MJD_UTC",
            source_manifest_sha256="1" * 64,
            identity_manifest_sha256="2" * 64,
            label_manifest_sha256="3" * 64,
            time_normalization_manifest_sha256="4" * 64,
        )
