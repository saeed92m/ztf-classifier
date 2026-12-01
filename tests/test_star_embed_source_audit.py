from __future__ import annotations

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from ztf_classifier.validation.star_embed_audit import audit_parquet_files


def _band(offset: float) -> dict:
    return {
        "target": [15.1 + offset + index / 100 for index in range(20)],
        "past_feat_dynamic_real": [0.01] * 20,
        "feat_dynamic_real": [0.0] + [1.0] * 19,
        "mjd": [60000.0 + index for index in range(20)],
        "length": 20,
    }


def _row(source_id: str, label: str) -> dict:
    return {
        "sourceid": source_id,
        "bands_data": {"g": _band(0.0), "r": _band(0.1), "i": None},
        "period": 0.5,
        "class_str": label,
        "ra": 120.0,
        "dec": 20.0,
    }


def _write(path: Path, rows: list[dict]) -> None:
    payload = rows if rows else [_row("CSS_EMPTY_SCHEMA", "EW")]
    table = pa.Table.from_pylist(payload)
    if not rows:
        table = table.slice(0, 0)
    pq.write_table(table, path)


def test_star_embed_audit_accepts_disjoint_splits_and_taxonomies(
    tmp_path: Path,
) -> None:
    id_labels = ["EW", "EA", "RRab", "RRc", "RRd", "RS CVn", "LPV"]
    first_train_rows = [
        _row(f"CSS_{i}", label) for i, label in enumerate(id_labels[:4])
    ]
    _write(tmp_path / "train-00000-of-00002.parquet", first_train_rows)
    second_train_rows = [
        _row(f"CSS_{i}", label) for i, label in enumerate(id_labels[4:], 4)
    ]
    _write(tmp_path / "train-00001-of-00002.parquet", second_train_rows)
    _write(tmp_path / "validation-00000-of-00001.parquet", [_row("CSS_VAL", "EW")])
    _write(tmp_path / "test-00000-of-00001.parquet", [_row("CSS_TEST", "EA")])
    ood_labels = [
        "Beta_Lyrae", "Blazhko", "ACEP", "Cep-II", "HADS",
        "LADS", "ELL", "Hump", "PCEB", "EA_UP",
    ]
    anomaly_rows = [
        _row(f"CSS_OOD_{index}", label) for index, label in enumerate(ood_labels)
    ]
    _write(tmp_path / "anom-00000-of-00001.parquet", anomaly_rows)

    result = audit_parquet_files(tmp_path, expected_total_rows=19)

    assert result["status"] == "PASS"
    assert result["total_rows"] == 19
    assert result["unique_source_ids"] == 19
    assert result["in_distribution_classes"] == sorted(id_labels)
    assert result["anomaly_classes"] == sorted(ood_labels)
    assert result["cross_split_duplicate_source_ids"] == 0
    train_g_time = result["time_range_by_split_band"]["train"]["g"]
    assert train_g_time["mjd_min"] == 60000.0
    assert train_g_time["mjd_max"] == 60019.0
    assert train_g_time["epochs_after_dr14_public_cutoff"] == 7 * 20
    assert train_g_time["mjd_order"]["ascending_rows"] == 7
    assert train_g_time["delta_t_alignment_candidates"]["offset1_signed"]["compared_pairs"] == 7 * 19
    assert train_g_time["delta_t_alignment_candidates"]["offset1_signed"]["mismatch_pairs"] == 0
    assert train_g_time["delta_t_alignment_candidates"]["offset0_signed"]["mismatch_pairs"] == 7
    assert result["time_semantics"]["source_release_status"] == "CONFLICTING_PUBLIC_EVIDENCE"
    assert result["time_semantics"]["dr14_public_cutoff_exceeded_by_any_source_epoch"] is True


def test_star_embed_audit_fails_on_source_id_leakage(tmp_path: Path) -> None:
    _write(tmp_path / "train-00000-of-00002.parquet", [_row("CSS_DUP", "EW")])
    _write(tmp_path / "train-00001-of-00002.parquet", [])
    _write(tmp_path / "validation-00000-of-00001.parquet", [_row("CSS_DUP", "EA")])
    _write(tmp_path / "test-00000-of-00001.parquet", [_row("CSS_TEST", "RRab")])
    _write(tmp_path / "anom-00000-of-00001.parquet", [_row("CSS_OOD", "Blazhko")])

    result = audit_parquet_files(tmp_path, expected_total_rows=3)

    assert result["status"] == "FAIL"
    assert any("sourceid leakage across splits" in item for item in result["errors"])


def test_star_embed_audit_fails_on_unknown_label(tmp_path: Path) -> None:
    _write(tmp_path / "train-00000-of-00002.parquet", [_row("CSS_1", "UNKNOWN")])
    _write(tmp_path / "train-00001-of-00002.parquet", [])
    _write(tmp_path / "validation-00000-of-00001.parquet", [_row("CSS_VAL", "EW")])
    _write(tmp_path / "test-00000-of-00001.parquet", [_row("CSS_TEST", "EA")])
    _write(tmp_path / "anom-00000-of-00001.parquet", [_row("CSS_OOD", "Blazhko")])

    result = audit_parquet_files(tmp_path, expected_total_rows=4)

    assert result["status"] == "FAIL"
    assert any("unexpected in-distribution label" in item for item in result["errors"])


def test_group_safe_candidate_excludes_duplicate_ids_and_incomplete_gr_curves(
    tmp_path: Path,
) -> None:
    id_labels = ["EW", "EA", "RRab", "RRc", "RRd", "RS CVn", "LPV"]
    train_rows = [_row(f"CSS_TRAIN_{label}", label) for label in id_labels]
    train_rows.extend([_row("CSS_DUP", "EW"), _row("CSS_DUP", "EW")])
    train_rows[0]["bands_data"]["g"]["past_feat_dynamic_real"][0] = 0.0
    missing_r = _row("CSS_MISSING_R", "EA")
    missing_r["bands_data"]["r"] = None
    train_rows.append(missing_r)
    _write(tmp_path / "train-00000-of-00002.parquet", train_rows[:5])
    _write(tmp_path / "train-00001-of-00002.parquet", train_rows[5:])
    _write(
        tmp_path / "validation-00000-of-00001.parquet",
        [_row(f"CSS_VAL_{label}", label) for label in id_labels],
    )
    _write(
        tmp_path / "test-00000-of-00001.parquet",
        [_row(f"CSS_TEST_{label}", label) for label in id_labels],
    )
    ood_labels = [
        "Beta_Lyrae", "Blazhko", "ACEP", "Cep-II", "HADS",
        "LADS", "ELL", "Hump", "PCEB", "EA_UP",
    ]
    _write(
        tmp_path / "anom-00000-of-00001.parquet",
        [_row(f"CSS_OOD_{index}", label) for index, label in enumerate(ood_labels)],
    )

    result = audit_parquet_files(tmp_path, expected_total_rows=34)
    candidate = result["curated_candidate"]

    assert result["status"] == "FAIL"
    assert candidate["status"] == "READY_FOR_FEATURE_ADAPTER"
    assert candidate["eligible_rows_by_split"]["train"] == 7
    assert candidate["eligible_rows_by_split"]["validation"] == 7
    assert candidate["eligible_rows_by_split"]["test"] == 7
    assert candidate["eligible_rows_by_split"]["anom"] == 10
    assert candidate["exclusion_counts"]["duplicate_source_ids"] == 1
    assert candidate["exclusion_counts"]["missing_or_invalid_g_r_source_ids"] == 1
    assert candidate["missing_in_distribution_classes_by_split"] == {
        "train": [],
        "validation": [],
        "test": [],
    }
    assert candidate["missing_ood_classes_in_anom"] == []
    assert candidate["minimum_total_valid_observations"] == 32
    assert result["paper_count_comparison"]["reference"] == "arXiv:2510.06200, Table 1"
    assert result["time_semantics"]["compatibility"] == "NOT_EQUIVALENT"
    assert result["time_semantics"]["model_transfer_to_dr24"] == "NOT_VERIFIED"
    assert "quality_exclusions_after_paper_band_presence_by_split" in result[
        "paper_count_comparison"
    ]
    ea_coverage = candidate["class_band_coverage_by_split"]["train"]["EA"]
    assert ea_coverage["source_rows"] == 2
    assert ea_coverage["g_valid_rows"] == 2
    assert ea_coverage["r_valid_rows"] == 1
    assert ea_coverage["both_valid_rows"] == 1
    ew_coverage = candidate["class_band_coverage_by_split"]["train"]["EW"]
    assert ew_coverage["invalid_g_error_points"] == 1
    assert ew_coverage["both_valid_rows"] == 3
    assert ew_coverage["raw_observations"] == 120
