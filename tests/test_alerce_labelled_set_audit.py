from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest


SCRIPT_PATH = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "research"
    / "audit_alerce_labelled_set.py"
)
SPEC = importlib.util.spec_from_file_location("alerce_label_audit", SCRIPT_PATH)
assert SPEC is not None
assert SPEC.loader is not None
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


def test_audit_reports_duplicate_ids_conflicts_and_source_counts(tmp_path):
    csv_path = tmp_path / "labels.csv"
    csv_path.write_text(
        "oid,class,catalog\n"
        "ZTF001,AGN,Oh2015\n"
        "ZTF001,QSO,MILLIQUAS\n"
        "ZTF002,SNIa,TNS\n"
        "ZTF003,,TNS\n"
        ",LPV,CRTS\n",
        encoding="utf-8",
    )
    output = tmp_path / "audit"

    summary = AUDIT.audit_csv(csv_path, output)

    assert summary["row_count"] == 5
    assert summary["unique_nonempty_ids"] == 3
    assert summary["duplicate_id_groups"] == 1
    assert summary["duplicate_id_rows_beyond_first"] == 1
    assert summary["conflicting_label_id_groups"] == 1
    assert summary["missing_id_rows"] == 1
    assert summary["missing_label_rows"] == 1
    assert summary["source_provenance_columns"] == ["catalog"]
    assert summary["rows_with_any_source_field"] == 5
    assert summary["source_field_status"] == "PRESENT_FOR_ALL_ROWS"
    assert summary["cohort_approval"] == "NOT_APPROVED"
    assert summary["class_counts"] == {
        "AGN": 1,
        "LPV": 1,
        "QSO": 1,
        "SNIa": 1,
    }
    assert (output / "duplicate_ids.csv").exists()
    assert (output / "conflicting_labels.csv").exists()
    assert (output / "audit.json").exists()


def test_audit_preserves_string_identifiers_and_reports_no_source_field(tmp_path):
    csv_path = tmp_path / "labels.csv"
    csv_path.write_text(
        "oid,class\n00123,SNIa\n00456,SNII\n",
        encoding="utf-8",
    )

    summary = AUDIT.audit_csv(csv_path, tmp_path / "audit")

    assert summary["unique_nonempty_ids"] == 2
    assert summary["source_provenance_columns"] == []
    assert summary["source_field_status"] == "NOT_PRESENT"
    assert summary["row_integrity_status"] == (
        "NO_DUPLICATE_OR_MISSING_ID_LABELS_DETECTED"
    )


def test_audit_rejects_ambiguous_identifier_columns(tmp_path):
    csv_path = tmp_path / "labels.csv"
    csv_path.write_text(
        "oid,object_id,class\nZTF001,ZTF001,SNIa\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Cannot select one id column"):
        AUDIT.audit_csv(csv_path, tmp_path / "audit")


def test_audit_accepts_explicit_columns_when_header_is_ambiguous(tmp_path):
    csv_path = tmp_path / "labels.csv"
    csv_path.write_text(
        "oid,object_id,class,class_name\nZTF001,ZTF001,SNIa,SNIa\n",
        encoding="utf-8",
    )

    summary = AUDIT.audit_csv(
        csv_path,
        tmp_path / "audit",
        id_column="oid",
        label_column="class",
    )

    assert summary["selected_id_column"] == "oid"
    assert summary["selected_label_column"] == "class"
