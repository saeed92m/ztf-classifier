from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from scripts.research.audit_scope_training_set import audit_parquet, classify_columns


def test_classify_columns_is_conservative() -> None:
    result = classify_columns(["source_id", "objectid", "class_ontological", "phenomenology_label", "partition", "ra"])
    assert result["identifier_candidates"] == ["objectid", "source_id"]
    assert result["label_candidates"] == ["class_ontological", "phenomenology_label"]
    assert result["split_candidates"] == ["partition"]


def test_audit_reports_repeated_ids_and_cross_split_overlap(tmp_path: Path) -> None:
    path = tmp_path / "fixture.parquet"
    pq.write_table(pa.table({
        "source_id": ["A", "A", "B", "C"],
        "class_ontological": ["AGN", "AGN", "QSO", "CV"],
        "split": ["train", "test", "train", "test"],
        "band": ["g", "r", "g", "r"],
    }), path)
    result = audit_parquet(path)
    identity = result["identifier_audits"]["source_id"]
    assert result["row_count"] == 4
    assert identity["unique_non_null_values"] == 3
    assert identity["repeated_values"] == 1
    assert identity["published_split_overlap_unique_ids"] == 1
    assert result["label_value_counts"]["class_ontological"] == {"AGN": 2, "CV": 1, "QSO": 1}
    assert "source_id" not in result["candidate_fields"]["provenance_candidates"]


def test_no_split_column_is_not_reported_as_leakage_pass(tmp_path: Path) -> None:
    path = tmp_path / "fixture.parquet"
    pq.write_table(pa.table({"source_id": ["A", "A", "B"], "label": ["AGN", "AGN", "QSO"]}), path)
    result = audit_parquet(path)
    identity = result["identifier_audits"]["source_id"]
    assert identity["published_split_overlap_unique_ids"] is None
    assert identity["published_split_overlap_status"] == "NO_SPLIT_COLUMN_IN_FILE"
