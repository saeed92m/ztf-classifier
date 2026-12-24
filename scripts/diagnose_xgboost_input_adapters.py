"""Diagnose XGBoost sklearn input-adapter differences without changing the model baseline.

This script runs the frozen v0.2 cross-validation folds twice on the same
prepared feature values: once as a pandas DataFrame and once as a NumPy array.
It records diagnostics only. It does not modify models, artifacts, thresholds,
or production code.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ztf_classifier.models.classes import NUM_CLASSES, MODEL_CLASSES
from ztf_classifier.models.xgboost import XGBoostTrainingEngine

DATASET = Path("data/processed/features_v0.2.parquet")
SCHEMA = Path("reports/tables/final_feature_set_v0.2.parquet")
FOLDS = Path("reports/tables/stratified_cv_fold_assignments_v0.1.parquet")
FROZEN_OOF = Path("reports/tables/xgboost_baseline_v0.2_oof_predictions.parquet")


def _sha256_array(values: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(values)
    return hashlib.sha256(contiguous.tobytes()).hexdigest()


def _run_adapter(
    engine: XGBoostTrainingEngine,
    features: pd.DataFrame,
    target: np.ndarray,
    folds: np.ndarray,
    adapter: str,
) -> np.ndarray:
    probabilities = np.empty((len(features), NUM_CLASSES), dtype=np.float64)
    visited = np.zeros(len(features), dtype=bool)

    for fold in sorted(np.unique(folds)):
        train_indices = np.flatnonzero(folds != fold)
        valid_indices = np.flatnonzero(folds == fold)

        train_frame = features.iloc[train_indices]
        valid_frame = features.iloc[valid_indices]

        if adapter == "pandas":
            train_input: Any = train_frame
            valid_input: Any = valid_frame
        elif adapter == "numpy":
            train_input = train_frame.to_numpy(copy=True)
            valid_input = valid_frame.to_numpy(copy=True)
        else:
            raise ValueError(f"Unsupported adapter: {adapter}")

        model = engine._build_model()
        model.fit(train_input, target[train_indices])
        fold_probabilities = np.asarray(
            model.predict_proba(valid_input),
            dtype=np.float64,
        )

        if fold_probabilities.shape != (len(valid_indices), NUM_CLASSES):
            raise RuntimeError(
                f"Unexpected probability shape for fold {fold}, "
                f"adapter {adapter}: {fold_probabilities.shape}"
            )
        if not np.isfinite(fold_probabilities).all():
            raise RuntimeError(
                f"Non-finite probabilities for fold {fold}, adapter {adapter}"
            )

        probabilities[valid_indices] = fold_probabilities
        visited[valid_indices] = True

    if not visited.all():
        raise RuntimeError("The diagnostic did not populate every OOF row.")

    return probabilities


def _summarize(
    name: str,
    probabilities: np.ndarray,
    frozen_probabilities: np.ndarray,
    frozen_labels: np.ndarray,
) -> dict[str, object]:
    predicted = np.argmax(probabilities, axis=1)
    reference = np.argmax(frozen_probabilities, axis=1)
    delta = np.abs(probabilities - frozen_probabilities)
    label_rows = np.flatnonzero(predicted != frozen_labels)
    reference_label_rows = np.flatnonzero(predicted != reference)

    return {
        "adapter": name,
        "probability_sha256": _sha256_array(probabilities),
        "max_abs_delta_vs_frozen": float(delta.max()),
        "probability_cells_over_1e-6_vs_frozen": int((delta > 1e-6).sum()),
        "probability_rows_over_1e-6_vs_frozen": np.flatnonzero(
            (delta > 1e-6).any(axis=1)
        ).tolist(),
        "predicted_label_mismatch_rows_vs_frozen": label_rows.tolist(),
        "argmax_mismatch_rows_vs_frozen_probabilities": (
            reference_label_rows.tolist()
        ),
    }


def main() -> None:
    dataset = pd.read_parquet(DATASET)
    schema = pd.read_parquet(SCHEMA)
    folds_frame = pd.read_parquet(FOLDS).sort_values("row_index")
    frozen = pd.read_parquet(FROZEN_OOF).sort_values("row_index").reset_index(
        drop=True
    )

    expected_rows = np.arange(len(dataset), dtype=int)
    if not np.array_equal(
        folds_frame["row_index"].to_numpy(dtype=int),
        expected_rows,
    ):
        raise RuntimeError("Fold artifact row_index is not a complete ordered range.")
    if not np.array_equal(
        frozen["row_index"].to_numpy(dtype=int),
        expected_rows,
    ):
        raise RuntimeError("Frozen OOF row_index is not a complete ordered range.")

    folds = folds_frame["fold"].to_numpy(dtype=int)
    engine = XGBoostTrainingEngine(feature_schema_path=SCHEMA)
    features = engine.prepare_features(dataset)
    target, classes = engine.prepare_target(dataset)

    if tuple(classes) != tuple(MODEL_CLASSES):
        raise RuntimeError("Prepared target class order differs from frozen classes.")

    probability_columns = [f"proba_{name}" for name in MODEL_CLASSES]
    frozen_probabilities = frozen[probability_columns].to_numpy(dtype=np.float64)
    frozen_labels = frozen["predicted_class_index"].to_numpy(dtype=int)

    prepared_values = features.to_numpy(copy=True)
    results: dict[str, np.ndarray] = {}
    summaries: list[dict[str, object]] = []

    print(
        json.dumps(
            {
                "diagnostic": "xgboost_pandas_vs_numpy_input_adapter",
                "rows": len(dataset),
                "features": features.shape[1],
                "feature_dtypes": features.dtypes.astype(str).to_dict(),
                "prepared_feature_frame_sha256": hashlib.sha256(
                    pd.util.hash_pandas_object(
                        features,
                        index=True,
                    ).to_numpy().tobytes()
                ).hexdigest(),
                "prepared_numpy_values_sha256": _sha256_array(prepared_values),
                "fold_vector_sha256": _sha256_array(folds),
                "model_config": repr(engine._config),
                "class_order": list(classes),
            },
            sort_keys=True,
            default=str,
        )
    )

    for adapter in ("pandas", "numpy"):
        probabilities = _run_adapter(
            engine,
            features,
            target,
            folds,
            adapter,
        )
        results[adapter] = probabilities
        summaries.append(
            _summarize(
                adapter,
                probabilities,
                frozen_probabilities,
                frozen_labels,
            )
        )

    adapter_delta = np.abs(results["pandas"] - results["numpy"])
    adapter_label_rows = np.flatnonzero(
        np.argmax(results["pandas"], axis=1)
        != np.argmax(results["numpy"], axis=1)
    )

    report = {
        "adapter_comparison": {
            "max_abs_probability_delta": float(adapter_delta.max()),
            "probability_cells_over_1e-6": int((adapter_delta > 1e-6).sum()),
            "probability_rows_over_1e-6": np.flatnonzero(
                (adapter_delta > 1e-6).any(axis=1)
            ).tolist(),
            "predicted_label_mismatch_rows": adapter_label_rows.tolist(),
        },
        "against_frozen_oof": summaries,
        "diagnostic_status": "completed",
        "interpretation": (
            "Compare this report across Linux and Windows. A material "
            "DataFrame-vs-NumPy difference within one platform implicates "
            "the input-adapter path. Similar outputs within each platform, "
            "with cross-platform differences for both adapters, point away "
            "from the pandas adapter and toward native/runtime behavior."
        ),
    }
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
