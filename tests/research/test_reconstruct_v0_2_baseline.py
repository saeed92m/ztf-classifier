from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SCRIPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "scripts"
    / "research"
    / "reconstruct_v0_2_baseline.py"
)
SPEC = importlib.util.spec_from_file_location("reconstruct_v0_2_baseline", SCRIPT_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Could not load the baseline reconstruction utility.")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def test_validate_frozen_dataset_contract_accepts_exact_shape_and_order() -> None:
    features = [f"feature_{index:02d}" for index in range(42)]
    dataset = pd.DataFrame(
        {
            "oid": [f"oid_{index:03d}" for index in range(150)],
            "class": [label for label in MODULE.MODEL_CLASSES for _ in range(10)],
            **{name: np.zeros(150) for name in features},
        }
    )
    schema = pd.DataFrame(
        {"feature_order": range(42), "feature": features}
    )
    class_counts = {label: 10 for label in MODULE.MODEL_CLASSES}
    dataset_manifest = {
        "artifact_sha256": MODULE.EXPECTED_DATASET_SHA256,
        "dataset_version": "benchmark_v0.2",
        "object_count": 150,
        "feature_count": 42,
        "class_count": 15,
        "feature_columns": features,
        "class_counts": class_counts,
    }
    reproducibility_manifest = {
        "feature_schema": {"sha256": MODULE.EXPECTED_FEATURE_SCHEMA_SHA256},
        "dataset": {"sha256": MODULE.EXPECTED_DATASET_SHA256},
    }

    names = MODULE.validate_frozen_dataset_contract(
        dataset,
        schema,
        dataset_manifest,
        reproducibility_manifest,
        dataset_sha256=MODULE.EXPECTED_DATASET_SHA256,
        feature_schema_sha256=MODULE.EXPECTED_FEATURE_SCHEMA_SHA256,
    )

    assert names == features


def test_validate_frozen_dataset_contract_rejects_wrong_dataset_hash() -> None:
    with pytest.raises(MODULE.BaselineReconstructionError, match="dataset SHA-256"):
        MODULE.validate_frozen_dataset_contract(
            pd.DataFrame(),
            pd.DataFrame(),
            {},
            {},
            dataset_sha256="0" * 64,
            feature_schema_sha256=MODULE.EXPECTED_FEATURE_SCHEMA_SHA256,
        )


def test_compare_oof_predictions_accepts_exact_probabilities() -> None:
    probability_columns = [f"proba_{name}" for name in MODULE.MODEL_CLASSES]
    probabilities = np.full((150, 15), 1 / 15, dtype=np.float64)
    frame = pd.DataFrame(
        {
            "row_index": np.arange(150),
            "true_class_index": np.arange(150) % 15,
            "predicted_class_index": np.zeros(150, dtype=int),
            "fold": (np.arange(150) % 5) + 1,
            **{
                name: probabilities[:, index]
                for index, name in enumerate(probability_columns)
            },
        }
    )

    dataset = pd.DataFrame({"oid": [f"oid_{index:03d}" for index in range(150)]})
    result = MODULE.compare_oof_predictions(frame, frame.copy(), dataset)

    assert result["matches"] is True
    assert result["max_abs_probability_difference"] == 0.0


def test_compare_oof_predictions_rejects_probability_mismatch() -> None:
    probability_columns = [f"proba_{name}" for name in MODULE.MODEL_CLASSES]
    probabilities = np.full((150, 15), 1 / 15, dtype=np.float64)
    generated = pd.DataFrame(
        {
            "row_index": np.arange(150),
            "true_class_index": np.arange(150) % 15,
            "predicted_class_index": np.zeros(150, dtype=int),
            "fold": (np.arange(150) % 5) + 1,
            **{
                name: probabilities[:, index]
                for index, name in enumerate(probability_columns)
            },
        }
    )
    stored = generated.copy()
    stored.loc[0, probability_columns[0]] += 1e-4

    with pytest.raises(MODULE.BaselineReconstructionError, match="probabilities differ"):
        MODULE.compare_oof_predictions(
            generated,
            stored,
            pd.DataFrame({"oid": [f"oid_{index:03d}" for index in range(150)]}),
        )

def test_compare_oof_predictions_aligns_by_oid_when_reference_order_differs() -> None:
    probability_columns = [f"proba_{name}" for name in MODULE.MODEL_CLASSES]
    probabilities = np.full((150, 15), 1 / 15, dtype=np.float64)
    dataset = pd.DataFrame(
        {"oid": [f"oid_{index:03d}" for index in range(150)]}
    )
    generated = pd.DataFrame(
        {
            "row_index": np.arange(150),
            "oid": dataset["oid"],
            "true_class_index": np.arange(150) % 15,
            "predicted_class_index": np.zeros(150, dtype=int),
            "fold": (np.arange(150) % 5) + 1,
            **{
                name: probabilities[:, index]
                for index, name in enumerate(probability_columns)
            },
        }
    )
    stored = generated.iloc[::-1].reset_index(drop=True)
    stored["row_index"] = np.arange(150)

    result = MODULE.compare_oof_predictions(generated, stored, dataset)

    assert result["matches"] is True
    assert result["alignment_key"] == "oid"

