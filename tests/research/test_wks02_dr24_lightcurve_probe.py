from __future__ import annotations

import pandas as pd

from scripts.research.wks02_dr24_lightcurve_probe import (
    DR24_LIGHTCURVES_HATS,
    canonical_lightcurve_sha256,
    select_probe_candidates,
    summarize_lightcurve,
)


def _candidate(
    source_id: str,
    oid: int,
    separation: float,
    *,
    ngoodobsrel: int = 20,
    filtercode: str = "zg",
) -> dict[str, object]:
    return {
        "source_id": source_id,
        "source_class": "EA",
        "source_bands": "g",
        "source_ra_j2000_deg": 10.0,
        "source_dec_j2000_deg": 20.0,
        "dr24_oid": oid,
        "dr24_ra_deg": 10.0,
        "dr24_dec_deg": 20.0,
        "ngoodobsrel": ngoodobsrel,
        "filtercode": filtercode,
        "separation_arcsec": separation,
        "within_1_arcsec": separation <= 1.0,
    }


def test_probe_selection_prioritizes_distinct_match_states_and_sources() -> None:
    candidates = pd.DataFrame(
        [
            _candidate("single", 101, 0.1),
            _candidate("one_plus", 201, 0.2),
            _candidate("one_plus", 202, 2.0),
            _candidate("multiple", 301, 0.1),
            _candidate("multiple", 302, 0.2),
            _candidate("multiple", 303, 0.3),
            _candidate("no_quality", 401, 0.1, ngoodobsrel=0),
        ]
    )
    per_source = [
        {
            "source_id": "single",
            "candidate_status": "SINGLE_CANDIDATE_WITHIN_1_ARCSEC",
        },
        {
            "source_id": "one_plus",
            "candidate_status": "ONE_WITHIN_1_PLUS_OTHERS_WITHIN_10_ARCSEC",
        },
        {
            "source_id": "multiple",
            "candidate_status": "MULTIPLE_CANDIDATES_WITHIN_1_ARCSEC",
        },
    ]

    selected = select_probe_candidates(candidates, per_source, max_oids=4)

    assert [int(item["dr24_oid"]) for item in selected] == [101, 201, 301, 302]
    assert len({item["source_id"] for item in selected[:3]}) == 3
    assert 401 not in [int(item["dr24_oid"]) for item in selected]


def test_same_filter_pair_mode_selects_two_oids_per_source() -> None:
    candidates = pd.DataFrame(
        [
            _candidate("source-a", 101, 0.1, filtercode="zg"),
            _candidate("source-a", 102, 0.2, filtercode="zg"),
            _candidate("source-a", 103, 0.3, filtercode="zr"),
            _candidate("source-b", 201, 0.1, filtercode="zr"),
            _candidate("source-b", 202, 0.2, filtercode="zr"),
            _candidate("source-c", 301, 0.1, filtercode="zg"),
            _candidate("source-d", 401, 0.1, filtercode="zi"),
            _candidate("source-d", 402, 0.2, filtercode="zi"),
        ]
    )

    selected = select_probe_candidates(
        candidates,
        [],
        max_oids=10,
        selection_mode="same_filter_pairs",
    )

    by_source: dict[str, list[dict[str, object]]] = {}
    for item in selected:
        by_source.setdefault(str(item["source_id"]), []).append(item)

    assert len(selected) == 4
    assert set(by_source) == {"source-a", "source-b"}
    assert all(len(items) == 2 for items in by_source.values())
    assert all(
        len({str(item["filtercode"]) for item in items}) == 1
        for items in by_source.values()
    )
    assert [int(item["dr24_oid"]) for item in selected] == [101, 102, 201, 202]


def test_probe_selection_excludes_i_band_candidates() -> None:
    candidates = pd.DataFrame(
        [
            _candidate("g_source", 501, 0.1, filtercode="zg"),
            _candidate("r_source", 502, 0.2, filtercode="zr"),
            _candidate("i_source", 503, 0.1, filtercode="zi"),
        ]
    )
    per_source = [
        {
            "source_id": "g_source",
            "candidate_status": "SINGLE_CANDIDATE_WITHIN_1_ARCSEC",
        },
        {
            "source_id": "r_source",
            "candidate_status": "SINGLE_CANDIDATE_WITHIN_1_ARCSEC",
        },
        {
            "source_id": "i_source",
            "candidate_status": "SINGLE_CANDIDATE_WITHIN_1_ARCSEC",
        },
    ]

    selected = select_probe_candidates(candidates, per_source, max_oids=10)

    assert [int(item["dr24_oid"]) for item in selected] == [501, 502]
    assert {str(item["filtercode"]) for item in selected} == {"zg", "zr"}


def test_probe_selection_enforces_hard_maximum() -> None:
    source_ids = [f"source-{index:02d}" for index in range(20)]
    candidates = pd.DataFrame(
        [
            _candidate(source_id, 1000 + index, 0.1 + index / 1000)
            for index, source_id in enumerate(source_ids)
        ]
    )
    per_source = [
        {
            "source_id": source_id,
            "candidate_status": "SINGLE_CANDIDATE_WITHIN_1_ARCSEC",
        }
        for source_id in source_ids
    ]

    selected = select_probe_candidates(candidates, per_source, max_oids=10)

    assert len(selected) == 10
    assert len({int(item["dr24_oid"]) for item in selected}) == 10


def test_canonical_lightcurve_hash_is_independent_of_row_order() -> None:
    lightcurve = pd.DataFrame(
        {
            "hmjd": [3.0, 1.0, 2.0],
            "mag": [15.3, 15.1, 15.2],
            "magerr": [0.03, 0.01, 0.02],
            "clrcoeff": [0.0, 0.0, 0.0],
            "catflags": [0, 0, 1],
        }
    )

    forward = canonical_lightcurve_sha256(lightcurve)
    reverse = canonical_lightcurve_sha256(lightcurve.iloc[::-1].reset_index(drop=True))

    assert forward == reverse


def test_lightcurve_summary_preserves_raw_epoch_counts_and_qc() -> None:
    lightcurve = pd.DataFrame(
        {
            "hmjd": [1.0, 2.0, float("nan"), 4.0],
            "mag": [15.0, 15.1, 15.2, 15.3],
            "magerr": [0.1, 0.0, 0.1, 0.2],
            "clrcoeff": [0.0, 0.0, 0.0, 0.0],
            "catflags": [0, 0, 0, 32768],
        }
    )

    summary = summarize_lightcurve(lightcurve, nepochs=4)

    assert summary["retrieved_epoch_count"] == 4
    assert summary["nepoch_count_matches_metadata"] is True
    assert summary["finite_hmjd_count"] == 3
    assert summary["positive_finite_magerr_count"] == 3
    assert summary["catflags_zero_count"] == 3
    assert summary["good_epoch_count"] == 1
    assert len(summary["raw_lightcurve_sha256"]) == 64


def test_lightcurves_catalog_uses_hats_collection_root() -> None:
    assert DR24_LIGHTCURVES_HATS.endswith("/lc/hats")
    assert not DR24_LIGHTCURVES_HATS.endswith("/ztf_dr24_lc-hats")
