from __future__ import annotations

import io
import tarfile
from pathlib import Path

import pytest

from scripts.audit_alerce_reference_dataset import (
    EXPECTED_MEMBERS,
    audit_archive,
    audit_rows,
)


def test_audit_rows_counts_unique_ids_and_duplicate_label_conflicts():
    rows = [
        {"oid": "1001", "class": "AGN", "catalog": "SIMBAD"},
        {"oid": "1002", "class": "SNIa", "catalog": "TNS"},
        {"oid": "1002", "class": "SNII", "catalog": "TNS"},
        {"oid": "", "class": "AGN", "catalog": ""},
    ]
    result = audit_rows(rows, ["oid", "class", "catalog"])

    assert result["row_count"] == 4
    assert result["unique_nonempty_object_ids"] == 2
    assert result["null_object_id_rows"] == 1
    assert result["duplicate_object_id_groups"] == 1
    assert result["duplicate_object_id_excess_rows"] == 1
    assert result["conflicting_label_object_ids"] == 1
    assert result["null_label_rows"] == 0
    assert result["class_counts"] == {"AGN": 2, "SNIa": 1, "SNII": 1}
    assert result["non_numeric_object_id_rows"] == 0


def test_audit_rows_preserves_source_native_taxonomy_without_mapping():
    result = audit_rows(
        [{"oid": "123", "class": "SOURCE_NATIVE_LABEL"}],
        ["oid", "class"],
    )

    assert result["observed_class_count"] == 1
    assert result["class_counts"] == {"SOURCE_NATIVE_LABEL": 1}


def test_audit_rows_reads_published_alerce_label_column():
    result = audit_rows(
        [
            {"oid": "123", "classALeRCE": "AGN"},
            {"oid": "456", "classALeRCE": "SNIa"},
        ],
        ["oid", "classALeRCE"],
    )

    assert result["label_column"] == "classALeRCE"
    assert result["class_counts"] == {"AGN": 1, "SNIa": 1}


def test_audit_rows_fails_closed_when_required_columns_are_missing():
    with pytest.raises(ValueError, match="Required columns missing"):
        audit_rows([{"source_id": "1", "label": "AGN"}], ["source_id", "label"])


def _write_member(archive: tarfile.TarFile, name: str, payload: bytes) -> None:
    info = tarfile.TarInfo(name)
    info.size = len(payload)
    archive.addfile(info, io.BytesIO(payload))


def test_audit_archive_streams_labelled_csv_and_records_hash(tmp_path: Path):
    archive_path = tmp_path / "fixture.tar.gz"
    labelled = b"oid,class,catalog\n123,AGN,SIMBAD\n456,SNIa,TNS\n"
    with tarfile.open(archive_path, "w:gz") as archive:
        _write_member(
            archive,
            "dataset/labeled_set_lc_classifier_SanchezSaez_2020.csv",
            labelled,
        )
        _write_member(
            archive,
            "dataset/features_for_lc_classifier_20200609.csv",
            b"oid,feature\n123,0.1\n789,0.2\n",
        )
        _write_member(
            archive,
            "dataset/ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv",
            b"oid,prediction\n999,AGN\n",
        )

    result = audit_archive(archive_path)

    assert set(result["archive_members"]) == EXPECTED_MEMBERS
    assert result["labelled_set"]["row_count"] == 2
    assert result["labelled_set"]["unique_nonempty_object_ids"] == 2
    assert (
        result["other_archive_csvs"]["features_for_lc_classifier_20200609.csv"][
            "row_count"
        ]
        == 2
    )
    assert (
        result["identifier_crosswalks"]["labelled_to_features"]["intersection_ids"]
        == 1
    )
    assert (
        result["identifier_crosswalks"]["labelled_to_features"][
            "left_ids_missing_from_right"
        ]
        == 1
    )
    assert (
        result["identifier_crosswalks"]["labelled_to_unlabeled_outputs"][
            "intersection_ids"
        ]
        == 0
    )
    assert result["archive"]["actual_md5"]
    assert result["archive"]["sha256"]
    assert result["archive"]["md5_match"] is False
    assert result["disposition"] == "FAIL_ARCHIVE_HASH"
    assert result["scientific_interpretation"]["training_approval"] == "NOT_GRANTED"
    assert result["license"] == "CC BY 4.0"
    assert result["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
    assert result["license_evidence"]["record_version"] == "v1"
    assert "not invalid" in result["object_id_format_note"]
