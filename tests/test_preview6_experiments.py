from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
import pytest

from ztf_classifier.models.preview6_experiments import (
    Preview6ExperimentConfig,
    Preview6ExperimentRunner,
    TrainingGateError,
    build_grouped_fold_manifest,
    build_preview6_estimator,
    canonical_dataset_content_sha256,
    canonical_feature_schema_sha256,
    canonical_taxonomy_sha256,
    compare_preview6_models,
    validate_training_manifest,
)

CLASSES = ("AGN", "SN", "Variable")


def make_synthetic_dataset() -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    rng = np.random.default_rng(20261204)
    centers = {
        "AGN": (0.0, 0.0, 0.0),
        "SN": (3.0, 3.0, 3.0),
        "Variable": (6.0, 6.0, 6.0),
    }
    for class_name, center in centers.items():
        for group_number in range(6):
            group_id = f"{class_name}-{group_number:02d}"
            for observation in range(2):
                values = np.asarray(center) + rng.normal(0.0, 0.15, size=3)
                rows.append(
                    {
                        "sample_id": f"{group_id}-{observation}",
                        "source_group": group_id,
                        "class": class_name,
                        "f1": values[0],
                        "f2": values[1],
                        "f3": values[2],
                    }
                )
    return pd.DataFrame(rows)


def make_config(model_family: str) -> Preview6ExperimentConfig:
    return Preview6ExperimentConfig(
        model_family=model_family,  # type: ignore[arg-type]
        class_order=CLASSES,
        n_splits=3,
        random_state=42,
        n_estimators=8,
        learning_rate=0.1,
        max_depth=3,
        num_leaves=7,
        n_jobs=1,
    )


def make_training_manifest(
    dataset: pd.DataFrame,
    config: Preview6ExperimentConfig,
    split_hash: str,
) -> dict[str, object]:
    digest = "a" * 64
    return {
        "cohort_status": "APPROVED",
        "rights_status": "APPROVED",  # Legacy generic flag must not grant a use purpose.
        "use_purpose": "NONCOMMERCIAL_RESEARCH_PREVIEW",
        "research_use_status": "APPROVED",
        "commercial_use_status": "NOT_CLEARED",
        "rights_basis_reference": "synthetic-test-fixture-only",
        "identity_status": "APPROVED",
        "taxonomy_status": "APPROVED",
        "split_status": "APPROVED",
        "dataset_role": "TRAINING_MODEL_SELECTION_ONLY",
        "project_owner_training_authorized": True,
        "calibration_split_locked": True,
        "independent_test_locked": True,
        "dataset_sha256": digest,
        "dataset_content_sha256": canonical_dataset_content_sha256(
            dataset,
            feature_columns=("f1", "f2", "f3"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
        ),
        "feature_schema_sha256": canonical_feature_schema_sha256(("f1", "f2", "f3")),
        "taxonomy_sha256": canonical_taxonomy_sha256(config.class_order),
        "split_manifest_sha256": split_hash,
        "source_manifest_sha256": "d" * 64,
        "calibration_manifest_sha256": "e" * 64,
        "independent_test_manifest_sha256": "f" * 64,
    }


def test_grouped_folds_are_deterministic_and_leakage_safe() -> None:
    dataset = make_synthetic_dataset()
    config = make_config("lightgbm")

    first = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    second = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )

    assert first.sha256 == second.sha256
    pd.testing.assert_frame_equal(first.assignments, second.assignments)
    assert first.assignments["sample_id"].is_unique
    assert set(first.assignments["fold"]) == {1, 2, 3}

    for fold in (1, 2, 3):
        fold_rows = first.assignments.loc[first.assignments["fold"] == fold]
        train_groups = set(
            first.assignments.loc[first.assignments["fold"] != fold, "group_id"]
        )
        validation_groups = set(fold_rows["group_id"])
        assert train_groups.isdisjoint(validation_groups)
        assert set(fold_rows["class_label"]) == set(CLASSES)


@pytest.mark.parametrize("column", ["sample_id", "source_group"])
def test_grouped_folds_reject_empty_identifiers(column: str) -> None:
    dataset = make_synthetic_dataset()
    dataset.loc[0, column] = "   "

    with pytest.raises(ValueError, match="values must be non-empty"):
        build_grouped_fold_manifest(
            dataset,
            make_config("lightgbm"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
        )


def test_grouped_folds_reject_conflicting_labels_for_one_source() -> None:
    dataset = make_synthetic_dataset()
    dataset.loc[1, "class"] = "SN"

    with pytest.raises(ValueError, match="more than one target class"):
        build_grouped_fold_manifest(
            dataset,
            make_config("lightgbm"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
        )


def test_grouped_folds_reject_insufficient_groups_per_class() -> None:
    dataset = make_synthetic_dataset()
    excluded_groups = ["AGN-02", "AGN-03", "AGN-04", "AGN-05"]
    dataset = dataset.loc[~dataset["source_group"].isin(excluded_groups)].copy()

    with pytest.raises(ValueError, match="Not enough independent groups"):
        build_grouped_fold_manifest(
            dataset,
            make_config("lightgbm"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
        )


@pytest.mark.parametrize("model_family", ["xgboost", "lightgbm"])
def test_estimator_factory_uses_cpu_and_one_thread(model_family: str) -> None:
    estimator = build_preview6_estimator(make_config(model_family))

    assert estimator.get_params()["n_jobs"] == 1
    if model_family == "xgboost":
        assert estimator.get_params()["device"] == "cpu"
        assert estimator.get_params()["tree_method"] == "hist"
    else:
        assert estimator.get_params()["deterministic"] is True
        assert estimator.get_params()["force_col_wise"] is True
        assert estimator.get_params()["subsample_freq"] == 1



def test_research_preview_is_allowed_without_commercial_clearance() -> None:
    dataset = make_synthetic_dataset()
    config = make_config("lightgbm")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)
    manifest["use_purpose"] = "NONCOMMERCIAL_RESEARCH_PREVIEW"
    manifest["research_use_status"] = "APPROVED"
    manifest["commercial_use_status"] = "NOT_CLEARED"

    validate_training_manifest(manifest)


def test_generic_rights_approval_does_not_authorize_commercial_training() -> None:
    dataset = make_synthetic_dataset()
    config = make_config("lightgbm")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)
    manifest["use_purpose"] = "COMMERCIAL"
    manifest["research_use_status"] = "APPROVED"
    manifest["commercial_use_status"] = "NOT_CLEARED"

    with pytest.raises(TrainingGateError, match="commercial use is not approved"):
        validate_training_manifest(manifest)


def test_unresolved_research_rights_block_research_training() -> None:
    dataset = make_synthetic_dataset()
    config = make_config("lightgbm")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)
    manifest["research_use_status"] = "UNRESOLVED"

    with pytest.raises(TrainingGateError, match="research use is not approved"):
        validate_training_manifest(manifest)


def test_runner_fails_closed_without_approved_cohort() -> None:
    dataset = make_synthetic_dataset()
    config = make_config("lightgbm")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)
    manifest["research_use_status"] = "PENDING"

    runner = Preview6ExperimentRunner(config)
    with pytest.raises(TrainingGateError, match="approval is not complete"):
        runner.run_oof(
            dataset,
            feature_columns=("f1", "f2", "f3"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
            training_manifest=manifest,
        )


@pytest.mark.parametrize("model_family", ["xgboost", "lightgbm"])
def test_runner_trains_only_synthetic_fixture_and_returns_valid_oof(
    model_family: str,
) -> None:
    dataset = make_synthetic_dataset()
    config = make_config(model_family)
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)

    result = Preview6ExperimentRunner(config).run_oof(
        dataset,
        feature_columns=("f1", "f2", "f3"),
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
        training_manifest=manifest,
    )

    assert len(result.predictions) == len(dataset)
    assert result.predictions["sample_id"].is_unique
    assert len(result.fold_metrics) == config.n_splits
    probability_columns = [f"proba_{name}" for name in CLASSES]
    probabilities = result.predictions[probability_columns].to_numpy(dtype=float)
    assert np.isfinite(probabilities).all()
    assert np.all(probabilities >= 0.0)
    assert np.allclose(probabilities.sum(axis=1), 1.0, atol=1e-6)
    assert result.metadata["compute_device"] == "cpu"
    assert result.metadata["model_family"] == model_family


def test_runner_rejects_non_finite_features_without_imputation() -> None:
    dataset = make_synthetic_dataset()
    dataset.loc[0, "f1"] = np.nan
    config = make_config("lightgbm")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest_dataset = make_synthetic_dataset()
    manifest = make_training_manifest(manifest_dataset, config, folds.sha256)

    with pytest.raises(ValueError, match="must be finite"):
        Preview6ExperimentRunner(config).run_oof(
            dataset,
            feature_columns=("f1", "f2", "f3"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
            training_manifest=manifest,
        )


@pytest.mark.parametrize(
    "hash_field",
    (
        "dataset_content_sha256",
        "feature_schema_sha256",
        "taxonomy_sha256",
        "split_manifest_sha256",
    ),
)
def test_runner_rejects_hash_mismatch(hash_field: str) -> None:
    dataset = make_synthetic_dataset()
    config = make_config("lightgbm")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)
    manifest[hash_field] = "f" * 64

    with pytest.raises(TrainingGateError, match="hash does not match"):
        Preview6ExperimentRunner(config).run_oof(
            dataset,
            feature_columns=("f1", "f2", "f3"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
            training_manifest=manifest,
        )


def test_runner_rejects_calibration_or_test_data_as_oof_input() -> None:
    dataset = make_synthetic_dataset()
    config = make_config("lightgbm")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)
    manifest["dataset_role"] = "CALIBRATION"

    with pytest.raises(TrainingGateError, match="training/model-selection cohort"):
        Preview6ExperimentRunner(config).run_oof(
            dataset,
            feature_columns=("f1", "f2", "f3"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
            training_manifest=manifest,
        )


def test_model_comparison_uses_identical_grouped_folds() -> None:
    dataset = make_synthetic_dataset()
    config = make_config("xgboost")
    folds = build_grouped_fold_manifest(
        dataset,
        config,
        sample_id_column="sample_id",
        group_column="source_group",
        target_column="class",
    )
    manifest = make_training_manifest(dataset, config, folds.sha256)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = compare_preview6_models(
            dataset,
            config,
            feature_columns=("f1", "f2", "f3"),
            sample_id_column="sample_id",
            group_column="source_group",
            target_column="class",
            training_manifest=manifest,
        )

    sklearn_probability_warnings = [
        warning
        for warning in caught
        if "y_prob values do not sum to one" in str(warning.message)
    ]
    assert not sklearn_probability_warnings
    for model_result in (result.xgboost, result.lightgbm):
        probability_columns = [f"proba_{name}" for name in CLASSES]
        probabilities = model_result.predictions[probability_columns].to_numpy()
        np.testing.assert_allclose(probabilities.sum(axis=1), 1.0, rtol=0.0, atol=1e-12)

    assert (
        result.xgboost.metadata["split_manifest_sha256"]
        == result.lightgbm.metadata["split_manifest_sha256"]
    )
    assert result.xgboost.metadata["model_family"] == "xgboost"
    assert result.lightgbm.metadata["model_family"] == "lightgbm"
    assert result.paired_fold_metrics["fold"].tolist() == [1, 2, 3]
    assert "macro_f1_delta_lightgbm_minus_xgboost" in result.paired_fold_metrics
