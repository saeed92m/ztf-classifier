"""Conservative temporal holdout construction for Preview 6 experiments.

This module assigns complete source groups to a historical training role, a
future independent-test role, or an explicit exclusion role. It does not
establish physical-source identity; callers must provide a reviewed identity
manifest and its digest.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd

_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True)
class TemporalGroupHoldoutManifest:
    """Temporal split assignments and their provenance."""

    assignments: pd.DataFrame
    sha256: str
    metadata: dict[str, object]


def _validated_digest(value: str, field: str) -> str:
    """Return a normalized SHA-256 digest or fail closed."""
    digest = str(value).strip().lower()
    if not _SHA256_PATTERN.fullmatch(digest):
        raise ValueError(f"{field} must be a lowercase-compatible SHA-256 digest.")
    return digest


def _canonical_digest(payload: object) -> str:
    """Hash a JSON-compatible payload with stable serialization."""
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def build_temporal_group_holdout(
    dataset: pd.DataFrame,
    *,
    sample_id_column: str,
    group_column: str,
    target_column: str,
    first_observation_column: str,
    last_observation_column: str,
    label_available_column: str,
    class_order: Sequence[str],
    cutoff: float,
    time_basis: str,
    source_manifest_sha256: str,
    identity_manifest_sha256: str,
    label_manifest_sha256: str,
    time_normalization_manifest_sha256: str,
) -> TemporalGroupHoldoutManifest:
    """Build a fail-closed temporal holdout with whole-group isolation.

    All three time columns must already use the same declared time basis.
    This function performs no time-scale conversion. The normalization
    manifest must document the source semantics and any conversion.

    A group is assigned to training only when every observation ends at or
    before the cutoff and every label was available at or before the cutoff.
    A group is assigned to independent test only when every observation
    starts after the cutoff and every label became available after the cutoff.
    Groups that cross the cutoff or fail either temporal rule are excluded.

    Exclusions are retained in the output manifest. The supplied group IDs
    are trusted inputs from the identity manifest; this function does not
    infer physical-source identity from coordinates or proximity.
    """
    if not isinstance(dataset, pd.DataFrame) or dataset.empty:
        raise ValueError("Temporal split dataset must be a non-empty DataFrame.")

    column_names = (
        sample_id_column,
        group_column,
        target_column,
        first_observation_column,
        last_observation_column,
        label_available_column,
    )
    if any(not str(name).strip() for name in column_names):
        raise ValueError("Temporal split column names must be non-empty.")
    if len(set(column_names)) != len(column_names):
        raise ValueError("Temporal split column names must be distinct.")

    missing = sorted(set(column_names) - set(dataset.columns))
    if missing:
        raise ValueError(f"Temporal split dataset is missing columns: {missing}")

    if isinstance(class_order, (str, bytes)):
        raise ValueError(
            "class_order must be a sequence of class labels, not a string."
        )
    ordered_classes = tuple(str(label).strip() for label in class_order)
    if not ordered_classes or any(not label for label in ordered_classes):
        raise ValueError("class_order must contain non-empty class labels.")
    if len(set(ordered_classes)) != len(ordered_classes):
        raise ValueError("class_order must not contain duplicate labels.")

    try:
        cutoff_value = float(cutoff)
    except (TypeError, ValueError) as exc:
        raise ValueError("Temporal split cutoff must be a finite number.") from exc
    if not np.isfinite(cutoff_value):
        raise ValueError("Temporal split cutoff must be finite.")

    basis = str(time_basis).strip()
    if not basis:
        raise ValueError("time_basis must identify the normalized time convention.")

    source_digest = _validated_digest(source_manifest_sha256, "source_manifest_sha256")
    identity_digest = _validated_digest(
        identity_manifest_sha256, "identity_manifest_sha256"
    )
    label_digest = _validated_digest(label_manifest_sha256, "label_manifest_sha256")
    time_digest = _validated_digest(
        time_normalization_manifest_sha256,
        "time_normalization_manifest_sha256",
    )

    frame = dataset.loc[:, list(column_names)].copy()
    if frame.isna().any().any():
        raise ValueError("Temporal split identifiers, labels and times cannot be null.")

    frame[sample_id_column] = frame[sample_id_column].astype(str).str.strip()
    frame[group_column] = frame[group_column].astype(str).str.strip()
    frame[target_column] = frame[target_column].astype(str).str.strip()

    for identifier_column in (sample_id_column, group_column, target_column):
        if frame[identifier_column].eq("").any():
            raise ValueError(f"{identifier_column} values must be non-empty.")

    if frame[sample_id_column].duplicated().any():
        raise ValueError("Temporal split sample IDs must be unique.")

    unknown_classes = sorted(set(frame[target_column]) - set(ordered_classes))
    if unknown_classes:
        raise ValueError(
            f"Targets are outside the declared taxonomy: {unknown_classes}"
        )

    numeric_columns = (
        first_observation_column,
        last_observation_column,
        label_available_column,
    )
    for column in numeric_columns:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
        values = frame[column].to_numpy(dtype=np.float64)
        if not np.isfinite(values).all():
            raise ValueError(f"{column} must contain finite normalized time values.")

    if (frame[first_observation_column] > frame[last_observation_column]).any():
        raise ValueError(
            "First-observation time cannot be later than last-observation time."
        )

    group_label_counts = frame.groupby(group_column, sort=True)[target_column].nunique()
    if (group_label_counts != 1).any():
        raise ValueError("A source group maps to more than one target class.")

    grouped = (
        frame.groupby(group_column, sort=True)
        .agg(
            class_label=(target_column, "first"),
            first_observation=(first_observation_column, "min"),
            last_observation=(last_observation_column, "max"),
            label_available_min=(label_available_column, "min"),
            label_available_max=(label_available_column, "max"),
        )
        .reset_index()
    )

    group_roles: dict[str, tuple[str, str | None]] = {}
    for (
        group_id_value,
        _class_label,
        first_observation_value,
        last_observation_value,
        label_available_min_value,
        label_available_max_value,
    ) in grouped.itertuples(index=False, name=None):
        group_id = str(group_id_value)
        first_observation = float(first_observation_value)
        last_observation = float(last_observation_value)
        label_available_min = float(label_available_min_value)
        label_available_max = float(label_available_max_value)

        if last_observation <= cutoff_value and label_available_max <= cutoff_value:
            role, reason = "training", None
        elif first_observation > cutoff_value and label_available_min > cutoff_value:
            role, reason = "independent_test", None
        elif first_observation <= cutoff_value < last_observation:
            role, reason = "excluded", "OBSERVATION_WINDOW_CROSSES_CUTOFF"
        elif last_observation <= cutoff_value and label_available_max > cutoff_value:
            role, reason = "excluded", "TRAIN_LABEL_NOT_AVAILABLE_AT_CUTOFF"
        elif first_observation > cutoff_value and label_available_min <= cutoff_value:
            role, reason = "excluded", "TEST_LABEL_PREEXISTED_AT_CUTOFF"
        else:
            role, reason = "excluded", "MIXED_TEMPORAL_ROLE"
        group_roles[group_id] = (role, reason)

    assignments = frame.rename(
        columns={
            sample_id_column: "sample_id",
            group_column: "group_id",
            target_column: "class_label",
            first_observation_column: "first_observation",
            last_observation_column: "last_observation",
            label_available_column: "label_available_at",
        }
    )
    assignments["role"] = assignments["group_id"].map(
        lambda group_id: group_roles[str(group_id)][0]
    )
    assignments["exclusion_reason"] = assignments["group_id"].map(
        lambda group_id: group_roles[str(group_id)][1]
    )

    group_summary = grouped.rename(
        columns={
            group_column: "group_id",
            "first_observation": "group_first_observation",
            "last_observation": "group_last_observation",
            "label_available_min": "group_label_available_min",
            "label_available_max": "group_label_available_max",
        }
    )
    assignments = assignments.merge(
        group_summary[
            [
                "group_id",
                "group_first_observation",
                "group_last_observation",
                "group_label_available_min",
                "group_label_available_max",
            ]
        ],
        on="group_id",
        how="left",
        validate="many_to_one",
    )
    assignments = assignments.sort_values("sample_id", kind="mergesort").reset_index(
        drop=True
    )

    training_groups = set(
        assignments.loc[assignments["role"] == "training", "group_id"]
    )
    test_groups = set(
        assignments.loc[assignments["role"] == "independent_test", "group_id"]
    )
    if training_groups & test_groups:
        raise ValueError(
            "A source group appears in both training and independent test."
        )

    if not training_groups or not test_groups:
        raise ValueError(
            "Temporal split must contain training and independent-test groups."
        )

    role_counts = assignments["role"].value_counts().to_dict()
    group_role_counts = {
        role: int(sum(group_role == role for group_role, _ in group_roles.values()))
        for role in ("training", "independent_test", "excluded")
    }
    class_counts = {
        role: {
            label: int(
                (
                    (assignments["role"] == role)
                    & (assignments["class_label"] == label)
                ).sum()
            )
            for label in ordered_classes
        }
        for role in ("training", "independent_test", "excluded")
    }
    missing_classes = {
        role: [label for label in ordered_classes if class_counts[role][label] == 0]
        for role in ("training", "independent_test")
    }

    assignment_records = []
    for row in assignments.itertuples(index=False):
        assignment_records.append(
            {
                "sample_id": str(row.sample_id),
                "group_id": str(row.group_id),
                "class_label": str(row.class_label),
                "role": str(row.role),
                "exclusion_reason": (
                    None if pd.isna(row.exclusion_reason) else str(row.exclusion_reason)
                ),
                "first_observation": format(float(row.first_observation), ".17g"),
                "last_observation": format(float(row.last_observation), ".17g"),
                "label_available_at": format(float(row.label_available_at), ".17g"),
                "group_first_observation": format(
                    float(row.group_first_observation), ".17g"
                ),
                "group_last_observation": format(
                    float(row.group_last_observation), ".17g"
                ),
                "group_label_available_min": format(
                    float(row.group_label_available_min), ".17g"
                ),
                "group_label_available_max": format(
                    float(row.group_label_available_max), ".17g"
                ),
            }
        )

    metadata: dict[str, object] = {
        "schema": "preview6-temporal-group-holdout-v1",
        "cutoff": format(cutoff_value, ".17g"),
        "time_basis": basis,
        "class_order": list(ordered_classes),
        "source_manifest_sha256": source_digest,
        "identity_manifest_sha256": identity_digest,
        "label_manifest_sha256": label_digest,
        "time_normalization_manifest_sha256": time_digest,
        "sample_count": len(assignments),
        "group_count": len(group_roles),
        "sample_counts_by_role": {
            role: int(role_counts.get(role, 0))
            for role in ("training", "independent_test", "excluded")
        },
        "group_counts_by_role": group_role_counts,
        "class_sample_counts_by_role": class_counts,
        "missing_classes_by_role": missing_classes,
        "assignment_sha256": _canonical_digest(assignment_records),
    }
    manifest_payload = {
        **metadata,
        "assignments": assignment_records,
    }
    digest = _canonical_digest(manifest_payload)

    return TemporalGroupHoldoutManifest(
        assignments=assignments,
        sha256=digest,
        metadata=metadata,
    )


__all__ = [
    "TemporalGroupHoldoutManifest",
    "build_temporal_group_holdout",
]
