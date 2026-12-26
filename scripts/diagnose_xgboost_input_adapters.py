"""Diagnose XGBoost sklearn input-adapter differences without changing the model baseline.

This script runs the frozen v0.2 cross-validation folds twice on the same
prepared feature values: once as a pandas DataFrame and once as a NumPy array.
It records diagnostics only. It does not modify models, artifacts, thresholds,
or production code.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from xgboost import XGBClassifier

from ztf_classifier.models.classes import NUM_CLASSES, MODEL_CLASSES
from ztf_classifier.models.config import ModelConfig
from ztf_classifier.models.xgboost import XGBoostTrainingEngine

DATASET = Path("data/processed/features_v0.2.parquet")
SCHEMA = Path("reports/tables/final_feature_set_v0.2.parquet")
FOLDS = Path("reports/tables/stratified_cv_fold_assignments_v0.1.parquet")
FROZEN_OOF = Path("reports/tables/xgboost_baseline_v0.2_oof_predictions.parquet")


def _sha256_array(values: np.ndarray) -> str:
    contiguous = np.ascontiguousarray(values)
    return hashlib.sha256(contiguous.tobytes()).hexdigest()



def _normalized_tree_hashes(model: Any, feature_names: list[str]) -> list[str]:
    """Hash prediction-relevant tree structure without adapter-specific names."""
    name_to_index = {name: index for index, name in enumerate(feature_names)}
    hashes: list[str] = []

    for raw_tree in model.get_booster().get_dump(
        dump_format="json",
        with_stats=False,
    ):
        tree = json.loads(raw_tree)

        def normalize(node: dict[str, Any]) -> None:
            split_name = node.get("split")
            if split_name is not None:
                if split_name in name_to_index:
                    split_index = name_to_index[split_name]
                else:
                    match = re.fullmatch(r"f([0-9]+)", split_name)
                    if match is None:
                        raise RuntimeError(
                            f"Unrecognized XGBoost split feature name: {split_name}"
                        )
                    split_index = int(match.group(1))
                node["split_index"] = split_index
                del node["split"]
            for child in node.get("children", []):
                normalize(child)

        normalize(tree)
        canonical = json.dumps(
            tree,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        hashes.append(hashlib.sha256(canonical).hexdigest())

    return hashes


def _run_adapter(
    engine: XGBoostTrainingEngine,
    features: pd.DataFrame,
    target: np.ndarray,
    folds: np.ndarray,
    adapter: str,
    model_kwargs: dict[str, object] | None = None,
) -> tuple[np.ndarray, dict[str, list[str]]]:
    probabilities = np.empty((len(features), NUM_CLASSES), dtype=np.float64)
    visited = np.zeros(len(features), dtype=bool)
    tree_hashes_by_fold: dict[str, list[str]] = {}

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

        model = (
            XGBClassifier(**model_kwargs)
            if model_kwargs is not None
            else engine._build_model()
        )
        model.fit(train_input, target[train_indices])
        if adapter == "pandas":
            tree_hashes_by_fold[str(int(fold))] = _normalized_tree_hashes(
                model,
                list(features.columns),
            )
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

    return probabilities, tree_hashes_by_fold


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
    pandas_tree_hashes_by_fold: dict[str, list[str]] = {}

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
        probabilities, tree_hashes = _run_adapter(
            engine,
            features,
            target,
            folds,
            adapter,
        )
        if adapter == "pandas":
            pandas_tree_hashes_by_fold = tree_hashes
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
        "pandas_tree_hashes_by_fold": {
            fold: {
                "tree_count": len(tree_hashes),
                "aggregate_sha256": hashlib.sha256(
                    "".join(tree_hashes).encode("ascii")
                ).hexdigest(),
                "tree_sha256": tree_hashes,
            }
            for fold, tree_hashes in pandas_tree_hashes_by_fold.items()
        },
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

    # Diagnostic only: determine whether the platform discrepancy is specific
    # to XGBoost's approximate histogram builder. Never use this configuration
    # for production training or alter the frozen v0.2 baseline.
    exact_model_kwargs = dict(vars(engine._config.xgboost))
    exact_model_kwargs["tree_method"] = "exact"
    exact_probabilities, _ = _run_adapter(
        engine,
        features,
        target,
        folds,
        "numpy",
        model_kwargs=exact_model_kwargs,
    )
    exact_summary = _summarize(
        "numpy_exact_tree_method",
        exact_probabilities,
        frozen_probabilities,
        frozen_labels,
    )
    print(
        json.dumps(
            {
                "diagnostic": "xgboost_exact_tree_method",
                "diagnostic_only": True,
                "tree_method": "exact",
                "production_tree_method_unchanged": "hist",
                "baseline_model_config": repr(engine._config),
                "diagnostic_model_kwargs": exact_model_kwargs,
                "against_frozen_oof": exact_summary,
            },
            sort_keys=True,
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    main()
