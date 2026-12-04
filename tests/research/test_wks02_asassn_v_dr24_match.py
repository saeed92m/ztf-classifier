from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "scripts"
    / "research"
    / "wks02_asassn_v_dr24_match.py"
)
SPEC = importlib.util.spec_from_file_location("wks02_asassn_v_dr24_match", SCRIPT_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Could not load the ASASSN-V research utility.")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)

ASASSN_V_LEAF_CLASSES = MODULE.ASASSN_V_LEAF_CLASSES
angular_separation_arcsec = MODULE.angular_separation_arcsec
build_stratified_sample = MODULE.build_stratified_sample
infer_asassn_columns = MODULE.infer_asassn_columns
parse_asassn_v_identifier = MODULE.parse_asassn_v_identifier
read_asassn_v_labels = MODULE.read_asassn_v_labels
select_best_oids = MODULE.select_best_oids


def test_asassn_v_identifier_parses_standard_coordinates() -> None:
    ra, dec = parse_asassn_v_identifier("ASASSN-V J123456.78+123456.7")
    assert ra == pytest.approx(188.7365833333, abs=1e-10)
    assert dec == pytest.approx(12.5824166667, abs=1e-10)


def test_asassn_v_identifier_carries_rounded_sixty_seconds() -> None:
    ra, dec = parse_asassn_v_identifier("ASASSN-V J235960.0-125960.0")
    assert ra == pytest.approx(0.0, abs=1e-10)
    assert dec == pytest.approx(-13.0, abs=1e-10)


@pytest.mark.parametrize(
    "source_id",
    [
        "ASASSN-V J246000.0+123456.0",
        "ASASSN-V J123460.1+123456.0",
        "ASASSN-V J123456.0+916000.0",
        "ASASSN-V J123456.0+125960.1",
        "NOT-ASASSN J123456.0+123456.0",
    ],
)
def test_asassn_v_identifier_rejects_invalid_coordinates(source_id: str) -> None:
    with pytest.raises(ValueError):
        parse_asassn_v_identifier(source_id)


def test_column_inference_uses_asassn_v_rows_only() -> None:
    fieldnames = ["object", "label", "filter"]
    preview = [
        {"object": "OTHER-SOURCE-1", "label": "UNRELATED", "filter": ""},
        {"object": "ASASSN-V J123456.0+123456.0", "label": "EA", "filter": "g"},
        {"object": "OTHER-SOURCE-2", "label": "PARENT", "filter": ""},
    ]
    assert infer_asassn_columns(fieldnames, preview) == {
        "id": "object",
        "class": "label",
        "band": "filter",
    }


def test_stratified_sample_is_deterministic_and_bounded() -> None:
    eligible = [
        {
            "source_id": f"ASASSN-V J000000.{i:02d}+000000.0",
            "label_class": label,
        }
        for label in sorted(ASASSN_V_LEAF_CLASSES)
        for i in range(50)
    ]
    first = build_stratified_sample(eligible, per_class=5, max_objects=50, seed=17)
    second = build_stratified_sample(eligible, per_class=5, max_objects=50, seed=17)
    assert first == second
    assert len(first) == 50


def test_stratified_sample_rejects_exceeding_object_cap() -> None:
    eligible = [
        {"source_id": f"ASASSN-V J000000.{i:02d}+000000.0", "label_class": "EA"}
        for i in range(20)
    ]
    with pytest.raises(ValueError, match="exceeds max_objects"):
        build_stratified_sample(eligible, per_class=20, max_objects=10, seed=1)


def test_best_oid_selection_uses_nearest_then_observation_count() -> None:
    sample = [{"source_id": "ASASSN-V J000000.0+000000.0", "label_class": "EA"}]
    candidates = [
        {
            "source_id": sample[0]["source_id"],
            "dr24_oid": 10,
            "filtercode": "zg",
            "normalized_filter": "g",
            "separation_arcsec": 0.2,
            "ngoodobsrel": 50,
        },
        {
            "source_id": sample[0]["source_id"],
            "dr24_oid": 11,
            "filtercode": "zg",
            "normalized_filter": "g",
            "separation_arcsec": 0.1,
            "ngoodobsrel": 20,
        },
        {
            "source_id": sample[0]["source_id"],
            "dr24_oid": 12,
            "filtercode": "zr",
            "normalized_filter": "r",
            "separation_arcsec": 0.3,
            "ngoodobsrel": 60,
        },
    ]
    selected, per_source, summary = select_best_oids(sample, candidates)
    assert {row["dr24_oid"] for row in selected} == {11, 12}
    assert per_source[0]["match_status"] == "BOTH_BANDS"
    assert summary["identity_confirmed"] is False


def test_shared_oid_candidate_excludes_source_selection() -> None:
    sample = [
        {"source_id": "ASASSN-V J000000.0+000000.0", "label_class": "EA"},
        {"source_id": "ASASSN-V J000001.0+000000.0", "label_class": "EW"},
    ]
    candidates = [
        {
            "source_id": item["source_id"],
            "dr24_oid": 10,
            "filtercode": "zg",
            "normalized_filter": "g",
            "separation_arcsec": 0.1,
            "ngoodobsrel": 10,
        }
        for item in sample
    ]
    selected, per_source, summary = select_best_oids(sample, candidates)
    assert selected == []
    assert all(item["match_status"] == "SHARED_OID_CANDIDATE" for item in per_source)
    assert summary["shared_primary_oids"] == 1


def test_reader_discards_non_asassn_rows_before_class_and_band_analysis(
    tmp_path,
) -> None:
    path = tmp_path / "labels.csv"
    path.write_text(
        "ID,Class,Band\nOTHER-SOURCE-1,invalid,\nASASSN-V J123456.0+123456.0,EA,g\n",
        encoding="utf-8",
    )

    eligible, stats = read_asassn_v_labels(path)

    assert len(eligible) == 1
    assert eligible[0]["label_class"] == "EA"
    assert stats["asassn_v_row_count"] == 1
    assert stats["eligible_ids"] == 1
    assert stats["blank_asassn_v_rows"] == 0

def test_angular_separation_is_stable_for_sub_arcsecond_offsets() -> None:
    separation = angular_separation_arcsec(10.0, 0.0, 10.0 + 0.01 / 3600.0, 0.0)
    assert separation == pytest.approx(0.01, abs=1e-8)


def test_angular_separation_handles_right_ascension_wraparound() -> None:
    separation = angular_separation_arcsec(359.999999, 0.0, 0.000001, 0.0)
    assert separation == pytest.approx(0.0072, abs=1e-9)


def test_angular_separation_is_zero_for_identical_coordinates() -> None:
    assert angular_separation_arcsec(123.456, -45.678, 123.456, -45.678) == 0.0

