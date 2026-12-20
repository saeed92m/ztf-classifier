from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from scripts.research.audit_scope_training_set import (
    SCOPE_LABEL_COLUMNS,
    audit_parquet,
    classify_columns,
)


def test_classify_columns_recognizes_exact_scope_schema() -> None:
    result = classify_columns(
        [
            "ztf_id",
            "obj_id",
            "Gaia_EDR3___id",
            "AllWISE___id",
            "PS1_DR1___id",
            "filter",
            "variable",
            "YSO",
            "split",
        ]
    )
    assert result["row_identifier_fields"] == ["ztf_id"]
    assert result["physical_source_identifier_fields"] == ["obj_id"]
    assert result["external_catalog_identifier_fields"] == [
        "AllWISE___id",
        "Gaia_EDR3___id",
        "PS1_DR1___id",
    ]
    assert result["label_candidates"] == ["YSO", "variable"]
    assert result["split_candidates"] == ["split"]
    assert result["band_candidates"] == ["filter"]


def test_scope_taxonomy_schema_contains_53_published_label_fields() -> None:
    assert len(SCOPE_LABEL_COLUMNS) == 53
    result = classify_columns(["obj_id", *SCOPE_LABEL_COLUMNS])
    assert len(result["label_candidates"]) == 53
    assert result["missing_expected_label_fields"] == []


def test_audit_groups_lightcurves_by_obj_id_and_profiles_multilabels(
    tmp_path: Path,
) -> None:
    path = tmp_path / "fixture.parquet"
    pq.write_table(
        pa.table(
            {
                "ztf_id": [101, 102, 103, 104],
                "obj_id": ["A", "A", "B", "C"],
                "filter": [1, 2, 1, 1],
                "Gaia_EDR3___id": [77, 77, 88, 88],
                "variable": [1.0, 1.0, 0.0, 0.0],
                "YSO": [0.0, 0.0, 0.2, 0.2],
                "ra": [10.0, 10.0, 20.0, 20.0],
                "dec": [5.0, 5.0, 6.0, 6.0],
            }
        ),
        path,
    )

    result = audit_parquet(path)
    identity = result["physical_source_group_audit"]

    assert result["row_count"] == 4
    assert result["schema_column_count"] == 8
    assert identity["unique_obj_ids"] == 3
    assert identity["obj_ids_with_multiple_lightcurve_rows"] == 1
    assert identity["max_lightcurve_rows_per_obj_id"] == 2
    assert identity["distinct_filter_count_per_obj_id_histogram"] == {"1": 2, "2": 1}
    assert identity["obj_id_filter_pairs_with_multiple_rows"] == 0
    assert (
        identity["external_catalog_identifier_diagnostics"]["by_namespace"][
            "Gaia_EDR3___id"
        ]["shared_external_identifier_count"]
        == 1
    )
    assert result["label_value_profiles"]["variable"]["fractional_rows"] == 0
    assert result["label_value_profiles"]["YSO"]["fractional_rows"] == 2
    assert (
        result["label_value_profiles"]["variable"][
            "objects_with_label_value_variation_across_lightcurves"
        ]
        == 0
    )
    assert result["published_split_audit"]["status"] == "NOT_MEASURABLE_FROM_PARQUET"
    assert result["published_split_risk"]["status"] == "EXPECTED_NOT_OBSERVED"
    assert result["published_split_risk"]["train_rows"] == 2
    assert result["published_split_risk"]["validation_rows"] == 1
    assert result["published_split_risk"]["test_rows"] == 1
    assert (
        result["published_split_risk"][
            "expected_obj_id_groups_spanning_multiple_partitions"
        ]
        > 0
    )
    assert (
        result["object_level_label_profiles"]["variable"]["objects_with_score_gt_0_5"]
        == 1
    )
    assert (
        result["object_level_label_profiles"]["YSO"]["objects_with_fractional_score"]
        == 2
    )
    assert (
        result["object_level_label_summary"]["objects_with_any_label_score_gt_0_5"]
        == 1
    )
    assert result["variable_nonvariable_relation"]["status"] == "NOT_AVAILABLE"
    assert (
        result["label_provenance"]["status"]
        == "NO_PER_ASSERTION_PROVENANCE_FIELD_DETECTED"
    )


def test_audit_does_not_emit_raw_identifier_values(tmp_path: Path) -> None:
    path = tmp_path / "fixture.parquet"
    pq.write_table(
        pa.table(
            {
                "ztf_id": [1001, 1002],
                "obj_id": ["ZTFJ-secret-a", "ZTFJ-secret-b"],
                "filter": [1, 2],
                "variable": [1.0, 0.0],
            }
        ),
        path,
    )
    result = audit_parquet(path)
    rendered = str(result)
    assert "ZTFJ-secret-a" not in rendered
    assert "ZTFJ-secret-b" not in rendered
