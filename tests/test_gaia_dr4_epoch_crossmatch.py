import numpy as np
import pandas as pd

from scripts.experimental.crossmatch_gaia_dr4_epoch import (
    build_adql,
    match_sources,
    propagate_to_epoch,
)


def test_propagate_to_epoch_uses_proper_motion():
    row = {
        "ra": 100.0,
        "dec": 20.0,
        "pmra": 100.0,
        "pmdec": -50.0,
        "ref_epoch": 2016.0,
    }
    ra_2000, dec_2000, applied = propagate_to_epoch(row)
    assert applied
    assert ra_2000 < 100.0
    assert dec_2000 > 20.0


def test_propagate_to_epoch_does_not_invent_missing_motion():
    row = {
        "ra": 100.0,
        "dec": 20.0,
        "pmra": None,
        "pmdec": 10.0,
        "ref_epoch": 2016.0,
    }
    ra, dec, applied = propagate_to_epoch(row)
    assert (ra, dec, applied) == (100.0, 20.0, False)


def test_build_adql_uses_all_source_cones_and_requested_radius():
    sources = [
        {"ra_j2000_deg": 10.0, "dec_j2000_deg": 20.0},
        {"ra_j2000_deg": 30.0, "dec_j2000_deg": -5.0},
    ]
    query = build_adql(sources, 30.0)
    assert "gaiadr4.gaia_source" in query
    assert query.count("CIRCLE('ICRS'") == 2
    assert "0.008333333333" in query


def test_match_sources_keeps_multiple_candidates_as_ambiguous():
    source = {
        "source_id": "ASASSN-V TEST",
        "source_class": "EW",
        "ra_j2000_deg": 100.0,
        "dec_j2000_deg": 20.0,
    }
    gaia = pd.DataFrame(
        [
            {
                "source_id": 1001,
                "ra": 100.00001,
                "dec": 20.0,
                "ra_error": 0.2,
                "dec_error": 0.2,
                "parallax": 1.0,
                "parallax_error": 0.1,
                "pmra": 0.0,
                "pmra_error": 0.1,
                "pmdec": 0.0,
                "pmdec_error": 0.1,
                "ref_epoch": 2016.0,
                "ruwe": 1.0,
            },
            {
                "source_id": 1002,
                "ra": 100.00002,
                "dec": 20.0,
                "ra_error": 0.2,
                "dec_error": 0.2,
                "parallax": 1.1,
                "parallax_error": 0.1,
                "pmra": 0.0,
                "pmra_error": 0.1,
                "pmdec": 0.0,
                "pmdec_error": 0.1,
                "ref_epoch": 2016.0,
                "ruwe": 1.1,
            },
        ]
    )
    candidates, summary = match_sources([source], gaia, 30.0)
    assert len(candidates) == 2
    assert summary.iloc[0]["gaia_candidates_within_1_arcsec"] == 2
    assert (
        summary.iloc[0]["positional_candidate_status"]
        == "MULTIPLE_CANDIDATES_WITHIN_1_ARCSEC"
    )
    assert set(candidates["identity_status"]) == {"NOT_CONFIRMED"}
    assert "gaia_ra_j2000_deg" in candidates.columns
    assert "gaia_dec_j2000_deg" in candidates.columns
