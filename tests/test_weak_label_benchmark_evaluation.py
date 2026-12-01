from pathlib import Path

import numpy as np
import pytest

from scripts.research.evaluate_weak_label_benchmark import (
    load_benchmark,
    score_fold,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_frozen_weak_label_benchmark_manifest_and_hash() -> None:
    frame, features, classes, metadata = load_benchmark(PROJECT_ROOT)

    assert len(frame) == 150
    assert len(features) == 42
    assert len(classes) == 15
    assert metadata["dataset_version"] == "benchmark_v0.2"
    assert metadata["dataset_sha256"] == (
        "53bbe20bf18bbf955d80563200b06dcc20f9aab94edc5553259a54e1ff7e00f5"
    )
    assert metadata["class_counts"] == {name: 10 for name in classes}
    assert metadata["source_summary"]["raw_cache_directory_present"] is False
    assert metadata["source_summary"]["input_manifest_file_present"] is False


def test_score_fold_uses_fixed_multiclass_probability_order() -> None:
    y_true = np.array([0, 1, 2])
    probabilities = np.array(
        [
            [0.8, 0.1, 0.1],
            [0.2, 0.7, 0.1],
            [0.1, 0.2, 0.7],
        ]
    )

    scores = score_fold(y_true, probabilities, n_classes=3)

    assert scores["accuracy"] == 1.0
    assert scores["balanced_accuracy"] == 1.0
    assert scores["macro_f1"] == 1.0
    assert scores["log_loss"] > 0.0
    assert scores["multiclass_brier"] > 0.0


def test_score_fold_rejects_probabilities_that_do_not_sum_to_one() -> None:
    y_true = np.array([0, 1])
    probabilities = np.array([[0.8, 0.1], [0.2, 0.2]])

    with pytest.raises(ValueError, match="do not sum to one"):
        score_fold(y_true, probabilities, n_classes=2)



def test_score_fold_uses_sampled_predictions_for_uniform_baseline() -> None:
    y_true = np.array([0, 1, 2, 0])
    probabilities = np.full((4, 3), 1.0 / 3.0)
    predictions = np.array([1, 2, 0, 1])

    scores = score_fold(
        y_true,
        probabilities,
        n_classes=3,
        predictions=predictions,
    )

    assert scores["accuracy"] == 0.0
    assert scores["macro_f1"] == 0.0
