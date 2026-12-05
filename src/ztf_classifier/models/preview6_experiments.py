"""Leakage-safe Preview 6 model comparison primitives.

This module is separate from the frozen v0.2.0 XGBoost training engine.
It does not approve data, labels, rights, or scientific claims. Training
requires an explicit, hash-bound approval manifest.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Literal

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, log_loss
from sklearn.model_selection import StratifiedGroupKFold
from xgboost import XGBClassifier

ModelFamily = Literal["xgboost", "lightgbm"]

_REQUIRED_APPROVALS = (
    "cohort_status",
    "identity_status",
    "taxonomy_status",
    "split_status",
)
_REQUIRED_USE_FIELDS = (
    "use_purpose",
    "published_terms_status",
    "published_terms_reference",
    "published_terms_basis",
)
_VALID_TERMS_COMPATIBILITY_STATUSES = {
    "COMPATIBLE",
    "INCOMPATIBLE",
    "UNRESOLVED",
}
_REQUIRED_HASHES = (
    "dataset_sha256",
    "dataset_content_sha256",
    "feature_schema_sha256",
    "taxonomy_sha256",
    "split_manifest_sha256",
    "source_manifest_sha256",
    "calibration_manifest_sha256",
    "independent_test_manifest_sha256",
)


class TrainingGateError(ValueError):
    """Raised when a Preview 6 training approval is missing or invalid."""


@dataclass(frozen=True)
class Preview6ExperimentConfig:
    """Predeclared settings shared by XGBoost and LightGBM experiments."""

    model_family: ModelFamily
    class_order: tuple[str, ...]
    n_splits: int = 5
    random_state: int = 42
    n_estimators: int = 200
    learning_rate: float = 0.05
    max_depth: int = 6
    num_leaves: int = 31
    n_jobs: int = 1

    def __post_init__(self) -> None:
        if self.model_family not in ("xgboost", "lightgbm"):
            raise ValueError("model_family must be 'xgboost' or 'lightgbm'.")
        if len(self.class_order) < 2 or len(set(self.class_order)) != len(
            self.class_order
        ):
            raise ValueError(
                "class_order must contain at least two unique class labels."
            )
        if any(not label for label in self.class_order):
            raise ValueError("class_order cannot contain empty labels.")
        if self.n_splits < 2:
            raise ValueError("n_splits must be at least 2.")
        if self.n_estimators < 1 or self.learning_rate <= 0:
            raise ValueError("n_estimators and learning_rate must be positive.")
        if self.max_depth < 1 or self.num_leaves < 2 or self.n_jobs < 1:
            raise ValueError("max_depth, num_leaves and n_jobs must be positive.")


@dataclass(frozen=True)
class GroupedFoldManifest:
    """Deterministic fold assignments and their canonical digest."""

    assignments: pd.DataFrame
    sha256: str


@dataclass(frozen=True)
class Preview6OOFResult:
    """Out-of-fold predictions and fold metrics for one model family."""

    predictions: pd.DataFrame
    fold_metrics: pd.DataFrame
    metadata: dict[str, object]


@dataclass(frozen=True)
class Preview6ModelComparisonResult:
    """Paired XGBoost/LightGBM results over identical grouped folds."""

    xgboost: Preview6OOFResult
    lightgbm: Preview6OOFResult
    paired_fold_metrics: pd.DataFrame


def _canonical_sha256(payload: object) -> str:
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _numeric_feature_matrix(
    dataset: pd.DataFrame,
    feature_columns: Sequence[str],
) -> tuple[pd.DataFrame, np.ndarray]:
    """Preserve native missing values; reject invalid or unusable feature matrices."""
    columns = list(feature_columns)
    raw = dataset.loc[:, columns]
    numeric = raw.apply(pd.to_numeric, errors="coerce")
    invalid = raw.notna() & numeric.isna()
    if invalid.any().any():
        invalid_columns = sorted(invalid.columns[invalid.any()].tolist())
        raise ValueError(
            f"Non-numeric non-null feature values in columns: {invalid_columns}"
        )

    values = numeric.to_numpy(dtype=float, na_value=np.nan)
    if np.isinf(values).any():
        raise ValueError("Feature matrix contains infinite values.")
    all_missing_columns = [
        columns[index] for index in np.flatnonzero(np.isnan(values).all(axis=0))
    ]
    if all_missing_columns:
        raise ValueError(f"Feature columns are entirely missing: {all_missing_columns}")
    if np.isnan(values).all(axis=1).any():
        raise ValueError("Feature rows with all values missing are not allowed.")
    return numeric, values


def canonical_feature_schema_sha256(feature_columns: Sequence[str]) -> str:
    """Hash ordered features and the declared native missing-value policy."""
    return _canonical_sha256(
        {
            "schema": "preview6-feature-schema-v2",
            "features": list(feature_columns),
            "missing_value_policy": "native_tree_missing_values_no_imputation",
        }
    )


def canonical_taxonomy_sha256(class_order: Sequence[str]) -> str:
    """Hash the explicit ordered taxonomy used by one Preview 6 experiment."""
    return _canonical_sha256(
        {"schema": "preview6-taxonomy-v1", "class_order": list(class_order)}
    )


def canonical_dataset_content_sha256(
    dataset: pd.DataFrame,
    *,
    feature_columns: Sequence[str],
    sample_id_column: str,
    group_column: str,
    target_column: str,
) -> str:
    """Hash sample, group, label, finite values and explicit nulls for missing features."""
    columns = [sample_id_column, group_column, target_column, *feature_columns]
    missing = sorted(set(columns) - set(dataset.columns))
    if missing:
        raise ValueError(f"Dataset is missing hash columns: {missing}")
    ordered = dataset.loc[:, columns].copy()
    ordered[sample_id_column] = ordered[sample_id_column].astype(str)
    ordered[group_column] = ordered[group_column].astype(str)
    ordered[target_column] = ordered[target_column].astype(str)
    ordered = ordered.sort_values(sample_id_column, kind="mergesort")
    numeric, values = _numeric_feature_matrix(ordered, feature_columns)
    rows = []
    for position in range(len(ordered)):
        rows.append(
            [
                str(ordered.iloc[position, 0]),
                str(ordered.iloc[position, 1]),
                str(ordered.iloc[position, 2]),
                *[
                    None if np.isnan(value) else format(float(value), ".17g")
                    for value in values[position]
                ],
            ]
        )
    return _canonical_sha256(
        {
            "schema": "preview6-dataset-content-v2",
            "columns": columns,
            "rows": rows,
        }
    )


def validate_training_manifest(manifest: Mapping[str, object]) -> None:
    """Fail closed for the selected use purpose and all scientific approvals."""

    required_fields = (*_REQUIRED_APPROVALS, *_REQUIRED_USE_FIELDS, *_REQUIRED_HASHES)
    missing = [key for key in required_fields if key not in manifest]
    if missing:
        raise TrainingGateError(f"Training manifest is missing fields: {missing}")

    unapproved = [key for key in _REQUIRED_APPROVALS if manifest[key] != "APPROVED"]
    if unapproved:
        details = {key: manifest[key] for key in unapproved}
        raise TrainingGateError(f"Training approval is not complete: {details}")

    use_purpose = manifest["use_purpose"]
    terms_status = manifest["published_terms_status"]
    terms_reference = manifest["published_terms_reference"]
    terms_basis = manifest["published_terms_basis"]

    if terms_status not in _VALID_TERMS_COMPATIBILITY_STATUSES:
        raise TrainingGateError("published_terms_status is invalid.")
    if not isinstance(terms_reference, str) or not terms_reference.strip():
        raise TrainingGateError("Published terms reference is missing.")
    if not isinstance(terms_basis, str) or not terms_basis.strip():
        raise TrainingGateError("Published terms compatibility basis is missing.")

    if use_purpose == "NONCOMMERCIAL_RESEARCH_PREVIEW":
        pass
    elif use_purpose == "COMMERCIAL":
        if manifest.get("commercial_use_authorized") is not True:
            raise TrainingGateError(
                "commercial use is not authorized by the Project Owner."
            )
    else:
        raise TrainingGateError(
            "use_purpose must be NONCOMMERCIAL_RESEARCH_PREVIEW or COMMERCIAL."
        )

    if terms_status != "COMPATIBLE":
        raise TrainingGateError(
            f"published terms are not verified compatible: {terms_status}"
        )

    if manifest.get("dataset_role") != "TRAINING_MODEL_SELECTION_ONLY":
        raise TrainingGateError(
            "OOF training accepts only the training/model-selection cohort."
        )
    if manifest.get("project_owner_training_authorized") is not True:
        raise TrainingGateError("Project Owner training authorization is not explicit.")
    if manifest.get("calibration_split_locked") is not True:
        raise TrainingGateError("Calibration split is not locked.")
    if manifest.get("independent_test_locked") is not True:
        raise TrainingGateError("Independent test split is not locked.")

    invalid_hashes = [
        key
        for key in _REQUIRED_HASHES
        if not isinstance(manifest[key], str)
        or len(manifest[key]) != 64
        or any(char not in "0123456789abcdef" for char in manifest[key].lower())
    ]
    if invalid_hashes:
        raise TrainingGateError(
            f"Manifest SHA-256 values are invalid: {invalid_hashes}"
        )


def build_preview6_estimator(config: Preview6ExperimentConfig):
    """Build a deterministic CPU estimator; GPU execution is not enabled."""

    class_count = len(config.class_order)
    if config.model_family == "xgboost":
        return XGBClassifier(
            objective="multi:softprob",
            num_class=class_count,
            eval_metric="mlogloss",
            n_estimators=config.n_estimators,
            learning_rate=config.learning_rate,
            max_depth=config.max_depth,
            subsample=0.8,
            colsample_bytree=0.8,
            tree_method="hist",
            device="cpu",
            random_state=config.random_state,
            n_jobs=config.n_jobs,
            verbosity=0,
        )

    return LGBMClassifier(
        objective="multiclass",
        num_class=class_count,
        n_estimators=config.n_estimators,
        learning_rate=config.learning_rate,
        max_depth=config.max_depth,
        num_leaves=config.num_leaves,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.8,
        reg_lambda=1.0,
        random_state=config.random_state,
        n_jobs=config.n_jobs,
        deterministic=True,
        force_col_wise=True,
        verbosity=-1,
    )


def build_grouped_fold_manifest(
    dataset: pd.DataFrame,
    config: Preview6ExperimentConfig,
    *,
    sample_id_column: str,
    group_column: str,
    target_column: str,
) -> GroupedFoldManifest:
    """Create deterministic stratified folds with group-level isolation.

    Each sample ID must be unique. Each group must map to exactly one class.
    Every class must have at least n_splits distinct groups and must occur
    in every validation fold. The latter is a deliberate fail-closed rule.
    """

    required = {sample_id_column, group_column, target_column}
    missing = sorted(required - set(dataset.columns))
    if missing:
        raise ValueError(f"Dataset is missing split columns: {missing}")
    if dataset.empty:
        raise ValueError("Dataset is empty.")
    if dataset[[sample_id_column, group_column, target_column]].isna().any().any():
        raise ValueError("Sample IDs, group IDs and targets cannot be null.")
    for identifier_column in (sample_id_column, group_column):
        identifiers = dataset[identifier_column].astype(str)
        if identifiers.str.strip().eq("").any():
            raise ValueError(f"{identifier_column} values must be non-empty.")
    if dataset[sample_id_column].astype(str).duplicated().any():
        raise ValueError("Sample IDs must be unique.")

    labels = dataset[target_column].astype(str)
    unknown = sorted(set(labels) - set(config.class_order))
    absent = sorted(set(config.class_order) - set(labels))
    if unknown or absent:
        raise ValueError(
            f"Target taxonomy mismatch; unknown={unknown}, absent={absent}"
        )

    group_labels = (
        pd.DataFrame({"group": dataset[group_column].astype(str), "label": labels})
        .groupby("group", sort=True)["label"]
        .nunique()
    )
    if (group_labels != 1).any():
        raise ValueError("A source group maps to more than one target class.")

    group_counts = (
        pd.DataFrame({"group": dataset[group_column].astype(str), "label": labels})
        .drop_duplicates()
        .groupby("label")["group"]
        .nunique()
    )
    insufficient = {
        label: int(group_counts.get(label, 0))
        for label in config.class_order
        if int(group_counts.get(label, 0)) < config.n_splits
    }
    if insufficient:
        raise ValueError(
            "Not enough independent groups per class for the requested folds: "
            f"{insufficient}"
        )

    ordered = (
        dataset.assign(
            _sample_id=dataset[sample_id_column].astype(str),
            _group=dataset[group_column].astype(str),
            _label=labels,
            _row_index=np.arange(len(dataset), dtype=int),
        )
        .sort_values("_sample_id", kind="mergesort")
        .reset_index(drop=True)
    )

    splitter = StratifiedGroupKFold(
        n_splits=config.n_splits,
        shuffle=True,
        random_state=config.random_state,
    )
    fold_ids = np.zeros(len(ordered), dtype=int)
    for fold_id, (train_idx, valid_idx) in enumerate(
        splitter.split(
            np.zeros((len(ordered), 1), dtype=np.uint8),
            ordered["_label"],
            groups=ordered["_group"],
        ),
        start=1,
    ):
        train_groups = set(ordered.iloc[train_idx]["_group"])
        valid_groups = set(ordered.iloc[valid_idx]["_group"])
        if train_groups & valid_groups:
            raise ValueError(f"Group leakage detected in fold {fold_id}.")
        train_classes = set(ordered.iloc[train_idx]["_label"])
        valid_classes = set(ordered.iloc[valid_idx]["_label"])
        expected_classes = set(config.class_order)
        if train_classes != expected_classes or valid_classes != expected_classes:
            raise ValueError(
                f"Fold {fold_id} does not contain every class in train and validation."
            )
        fold_ids[valid_idx] = fold_id

    if np.any(fold_ids == 0):
        raise ValueError("Some samples did not receive a fold assignment.")

    assignments = ordered[["_sample_id", "_group", "_label", "_row_index"]].copy()
    assignments["fold"] = fold_ids
    assignments = (
        assignments.rename(
            columns={
                "_sample_id": "sample_id",
                "_group": "group_id",
                "_label": "class_label",
                "_row_index": "row_index",
            }
        )
        .sort_values("sample_id", kind="mergesort")
        .reset_index(drop=True)
    )

    canonical = {
        "schema": "preview6-grouped-folds-v1",
        "n_splits": config.n_splits,
        "random_state": config.random_state,
        "class_order": list(config.class_order),
        "assignments": assignments[
            ["sample_id", "group_id", "class_label", "fold"]
        ].to_dict(orient="records"),
    }
    encoded = json.dumps(
        canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()
    return GroupedFoldManifest(assignments=assignments, sha256=digest)


class Preview6ExperimentRunner:
    """Run one model family on an approved cohort using shared grouped folds."""

    def __init__(self, config: Preview6ExperimentConfig) -> None:
        self.config = config

    def run_oof(
        self,
        dataset: pd.DataFrame,
        *,
        feature_columns: Sequence[str],
        sample_id_column: str,
        group_column: str,
        target_column: str,
        training_manifest: Mapping[str, object],
    ) -> Preview6OOFResult:
        """Fit fold models only after the full approval manifest passes."""

        validate_training_manifest(training_manifest)
        features = list(feature_columns)
        if not features or len(set(features)) != len(features):
            raise ValueError("feature_columns must be non-empty and unique.")
        missing = sorted(set(features) - set(dataset.columns))
        if missing:
            raise ValueError(f"Dataset is missing model features: {missing}")

        X, values = _numeric_feature_matrix(dataset, features)
        missing_feature_mask = np.isnan(values)
        missing_feature_value_count = int(missing_feature_mask.sum())
        missing_feature_value_fraction = float(missing_feature_mask.mean())
        missing_feature_value_counts_by_feature = {
            feature: int(missing_feature_mask[:, index].sum())
            for index, feature in enumerate(features)
        }

        y_labels = dataset[target_column].astype(str)
        class_to_index = {
            name: index for index, name in enumerate(self.config.class_order)
        }
        unknown = sorted(set(y_labels) - set(class_to_index))
        if unknown:
            raise ValueError(f"Unknown target classes: {unknown}")
        y = y_labels.map(class_to_index).to_numpy(dtype=int)

        computed_dataset_hash = canonical_dataset_content_sha256(
            dataset,
            feature_columns=features,
            sample_id_column=sample_id_column,
            group_column=group_column,
            target_column=target_column,
        )
        if (
            computed_dataset_hash
            != str(training_manifest["dataset_content_sha256"]).lower()
        ):
            raise TrainingGateError(
                "Canonical dataset content hash does not match the approved manifest."
            )
        computed_schema_hash = canonical_feature_schema_sha256(features)
        if (
            computed_schema_hash
            != str(training_manifest["feature_schema_sha256"]).lower()
        ):
            raise TrainingGateError(
                "Feature schema hash does not match the approved manifest."
            )
        computed_taxonomy_hash = canonical_taxonomy_sha256(self.config.class_order)
        if computed_taxonomy_hash != str(training_manifest["taxonomy_sha256"]).lower():
            raise TrainingGateError(
                "Taxonomy hash does not match the approved manifest."
            )

        folds = build_grouped_fold_manifest(
            dataset,
            self.config,
            sample_id_column=sample_id_column,
            group_column=group_column,
            target_column=target_column,
        )
        expected_split_hash = str(training_manifest["split_manifest_sha256"]).lower()
        if folds.sha256 != expected_split_hash:
            raise TrainingGateError(
                "Computed grouped split hash does not match "
                "the approved split manifest."
            )

        fold_by_row = folds.assignments.set_index("row_index")["fold"]
        fold_ids = fold_by_row.reindex(np.arange(len(dataset))).to_numpy(dtype=int)
        prediction_rows: list[dict[str, object]] = []
        metric_rows: list[dict[str, object]] = []

        for fold_id in range(1, self.config.n_splits + 1):
            train_idx = np.flatnonzero(fold_ids != fold_id)
            valid_idx = np.flatnonzero(fold_ids == fold_id)
            estimator = build_preview6_estimator(self.config)
            estimator.fit(X.iloc[train_idx], y[train_idx])
            expected_classes = np.arange(len(self.config.class_order), dtype=int)
            observed_classes = np.asarray(estimator.classes_, dtype=int)
            if not np.array_equal(observed_classes, expected_classes):
                raise ValueError(
                    "Model probability class order does not match the declared taxonomy."
                )
            probabilities = np.asarray(
                estimator.predict_proba(X.iloc[valid_idx]), dtype=float
            )

            expected_shape = (len(valid_idx), len(self.config.class_order))
            if probabilities.shape != expected_shape:
                raise ValueError(
                    "Model probability shape "
                    f"{probabilities.shape} != {expected_shape}."
                )
            if not np.isfinite(probabilities).all() or np.any(probabilities < 0):
                raise ValueError("Model produced invalid probabilities.")

            # Accept only bounded floating-point drift, then normalize it explicitly.
            # This does not repair materially invalid model outputs: deviations above
            # 1e-6 fail closed before any metric is calculated.
            row_sums = probabilities.sum(axis=1)
            if (
                not np.isfinite(row_sums).all()
                or np.any(row_sums <= 0.0)
                or np.any(np.abs(row_sums - 1.0) > 1e-6)
            ):
                raise ValueError(
                    "Model probabilities do not sum to one within tolerance."
                )
            probabilities = probabilities / row_sums[:, np.newaxis]

            predicted = np.argmax(probabilities, axis=1)
            y_valid = y[valid_idx]
            metric_rows.append(
                {
                    "fold": fold_id,
                    "train_rows": len(train_idx),
                    "validation_rows": len(valid_idx),
                    "accuracy": float(accuracy_score(y_valid, predicted)),
                    "balanced_accuracy": float(
                        balanced_accuracy_score(y_valid, predicted)
                    ),
                    "macro_f1": float(
                        f1_score(
                            y_valid,
                            predicted,
                            labels=np.arange(len(self.config.class_order)),
                            average="macro",
                            zero_division=0,
                        )
                    ),
                    "log_loss": float(
                        log_loss(
                            y_valid,
                            probabilities,
                            labels=np.arange(len(self.config.class_order)),
                        )
                    ),
                    "multiclass_brier": float(
                        np.mean(
                            np.sum(
                                (
                                    probabilities
                                    - np.eye(len(self.config.class_order))[y_valid]
                                )
                                ** 2,
                                axis=1,
                            )
                        )
                    ),
                }
            )

            for position, row_index in enumerate(valid_idx):
                record: dict[str, object] = {
                    "row_index": int(row_index),
                    "sample_id": str(dataset.iloc[row_index][sample_id_column]),
                    "group_id": str(dataset.iloc[row_index][group_column]),
                    "fold": fold_id,
                    "true_class": self.config.class_order[int(y_valid[position])],
                    "predicted_class": self.config.class_order[
                        int(predicted[position])
                    ],
                }
                for class_index, class_name in enumerate(self.config.class_order):
                    record[f"proba_{class_name}"] = float(
                        probabilities[position, class_index]
                    )
                prediction_rows.append(record)

        predictions = (
            pd.DataFrame(prediction_rows)
            .sort_values("row_index")
            .reset_index(drop=True)
        )
        if (
            len(predictions) != len(dataset)
            or predictions["sample_id"].duplicated().any()
        ):
            raise ValueError("OOF predictions do not cover each sample exactly once.")

        return Preview6OOFResult(
            predictions=predictions,
            fold_metrics=pd.DataFrame(metric_rows),
            metadata={
                "schema": "preview6-oof-result-v2",
                "model_family": self.config.model_family,
                "class_order": list(self.config.class_order),
                "feature_columns": features,
                "n_splits": self.config.n_splits,
                "random_state": self.config.random_state,
                "compute_device": "cpu",
                "n_jobs": self.config.n_jobs,
                "feature_missing_value_policy": "native_tree_missing_values_no_imputation",
                "feature_missing_value_count": missing_feature_value_count,
                "feature_missing_value_fraction": missing_feature_value_fraction,
                "feature_missing_value_counts_by_feature": missing_feature_value_counts_by_feature,
                "dataset_sha256": training_manifest["dataset_sha256"],
                "dataset_content_sha256": computed_dataset_hash,
                "feature_schema_sha256": computed_schema_hash,
                "taxonomy_sha256": training_manifest["taxonomy_sha256"],
                "split_manifest_sha256": folds.sha256,
                "source_manifest_sha256": training_manifest["source_manifest_sha256"],
                "calibration_manifest_sha256": training_manifest[
                    "calibration_manifest_sha256"
                ],
                "independent_test_manifest_sha256": training_manifest[
                    "independent_test_manifest_sha256"
                ],
                "dataset_role": training_manifest["dataset_role"],
                "training_status": "COMPLETED_ON_APPROVED_COHORT",
            },
        )


def compare_preview6_models(
    dataset: pd.DataFrame,
    config: Preview6ExperimentConfig,
    *,
    feature_columns: Sequence[str],
    sample_id_column: str,
    group_column: str,
    target_column: str,
    training_manifest: Mapping[str, object],
) -> Preview6ModelComparisonResult:
    """Compare XGBoost and LightGBM on identical approved grouped folds.

    This function reports paired fold metrics. It does not select a winner,
    tune hyperparameters, fit calibration, or access reserved test data.
    """

    xgboost_config = replace(config, model_family="xgboost")
    lightgbm_config = replace(config, model_family="lightgbm")

    xgboost_result = Preview6ExperimentRunner(xgboost_config).run_oof(
        dataset,
        feature_columns=feature_columns,
        sample_id_column=sample_id_column,
        group_column=group_column,
        target_column=target_column,
        training_manifest=training_manifest,
    )
    lightgbm_result = Preview6ExperimentRunner(lightgbm_config).run_oof(
        dataset,
        feature_columns=feature_columns,
        sample_id_column=sample_id_column,
        group_column=group_column,
        target_column=target_column,
        training_manifest=training_manifest,
    )

    xgb_split_hash = xgboost_result.metadata["split_manifest_sha256"]
    lgbm_split_hash = lightgbm_result.metadata["split_manifest_sha256"]
    if xgb_split_hash != lgbm_split_hash:
        raise RuntimeError("Model comparison did not use identical grouped folds.")

    paired = xgboost_result.fold_metrics.merge(
        lightgbm_result.fold_metrics,
        on="fold",
        how="inner",
        validate="one_to_one",
        suffixes=("_xgboost", "_lightgbm"),
    )
    for metric in (
        "accuracy",
        "balanced_accuracy",
        "macro_f1",
        "log_loss",
        "multiclass_brier",
    ):
        paired[f"{metric}_delta_lightgbm_minus_xgboost"] = (
            paired[f"{metric}_lightgbm"] - paired[f"{metric}_xgboost"]
        )

    return Preview6ModelComparisonResult(
        xgboost=xgboost_result,
        lightgbm=lightgbm_result,
        paired_fold_metrics=paired,
    )


__all__ = [
    "GroupedFoldManifest",
    "Preview6ExperimentConfig",
    "Preview6ExperimentRunner",
    "Preview6ModelComparisonResult",
    "Preview6OOFResult",
    "TrainingGateError",
    "build_grouped_fold_manifest",
    "build_preview6_estimator",
    "canonical_dataset_content_sha256",
    "canonical_feature_schema_sha256",
    "canonical_taxonomy_sha256",
    "compare_preview6_models",
    "validate_training_manifest",
]
