from __future__ import annotations

import csv

from scripts.acquire_phase_alpha_label_source_snapshots import (
    _find_column,
    _normalise_column,
    summarise_leaves_csv,
)


def test_column_matching_ignores_punctuation_and_case():
    headers = ["ASASSN-V_ID", "Band", "Class"]
    assert _find_column(headers, ("asassn_v_id",)) == "ASASSN-V_ID"
    assert _find_column(headers, ("class_name", "class")) == "Class"
    assert _normalise_column("ASASSN-V_ID") == "asassnvid"


def test_leaves_summary_counts_rows_duplicates_and_conflicts(tmp_path):
    path = tmp_path / "labels.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["ASASSN-V_ID", "Band", "Class"])
        writer.writeheader()
        writer.writerows(
            [
                {"ASASSN-V_ID": "ASASSN-V J000001", "Band": "g", "Class": "EA"},
                {"ASASSN-V_ID": "ASASSN-V J000001", "Band": "r", "Class": "EW"},
                {"ASASSN-V_ID": "ASASSN-V J000002", "Band": "g", "Class": "RRAB"},
                {"ASASSN-V_ID": "ASASSN-V J000002", "Band": "g", "Class": "RRAB"},
            ]
        )
    result = summarise_leaves_csv(path)
    assert result["row_count"] == 4
    assert result["unique_source_ids"] == 2
    assert result["unique_source_id_band_pairs"] == 3
    assert result["conflicting_source_ids"] == 1
    assert result["exact_duplicate_rows_after_first"] == 1
    assert result["class_counts"] == {"EA": 1, "EW": 1, "RRAB": 2}


def test_leaves_summary_fails_closed_for_unknown_schema(tmp_path):
    path = tmp_path / "unknown.csv"
    path.write_text("x,y\n1,2\n", encoding="utf-8")
    try:
        summarise_leaves_csv(path)
    except ValueError as exc:
        assert "Unrecognised LEAVES label schema" in str(exc)
    else:
        raise AssertionError("unknown label schema must fail closed")
