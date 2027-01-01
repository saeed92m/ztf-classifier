import pandas as pd
import pytest

from scripts.experimental.crossmatch_gaia_dr4_epoch import (
    astrometric_covariance_to_epoch,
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
    assert "g.ra_pmra_corr" in query
    assert "g.dec_pmdec_corr" in query
    assert "g.pmra_pmdec_corr" in query
    assert query.count("CIRCLE('ICRS'") == 2
    assert "0.008333333333" in query


def test_astrometric_covariance_propagates_full_gaia_covariance_block():
    row = {
        "ra_error": 0.2,
        "dec_error": 0.3,
        "ra_dec_corr": 0.5,
        "pmra": 10.0,
        "pmra_error": 0.4,
        "pmdec": -5.0,
        "pmdec_error": 0.5,
        "ra_pmra_corr": 0.1,
        "ra_pmdec_corr": 0.2,
        "dec_pmra_corr": 0.3,
        "dec_pmdec_corr": 0.4,
        "pmra_pmdec_corr": 0.25,
        "ref_epoch": 2016.0,
    }
    result = astrometric_covariance_to_epoch(row, target_epoch=2000.0)

    assert result["status"] == "COMPLETE"
    propagated = result["propagated_position_covariance"]
    assert propagated[0, 0] == pytest.approx(
        0.04 + 256 * 0.16 + 2 * -16 * 0.2 * 0.4 * 0.1
    )
    assert propagated[1, 1] == pytest.approx(
        0.09 + 256 * 0.25 + 2 * -16 * 0.3 * 0.5 * 0.4
    )


def test_astrometric_covariance_is_incomplete_when_correlation_terms_are_missing():
    row = {
        "ra_error": 0.2,
        "dec_error": 0.3,
        "ra_dec_corr": 0.0,
        "pmra": 10.0,
        "pmra_error": 0.4,
        "pmdec": -5.0,
        "pmdec_error": 0.5,
        "ra_pmra_corr": None,
        "ra_pmdec_corr": 0.0,
        "dec_pmra_corr": 0.0,
        "dec_pmdec_corr": 0.0,
        "pmra_pmdec_corr": 0.0,
        "ref_epoch": 2016.0,
    }
    result = astrometric_covariance_to_epoch(row, target_epoch=2000.0)

    assert result == {"status": "INCOMPLETE"}


def test_astrometric_covariance_rejects_invalid_correlation_coefficients():
    row = {
        "ra_error": 0.2,
        "dec_error": 0.3,
        "ra_dec_corr": 1.5,
        "pmra": 10.0,
        "pmra_error": 0.4,
        "pmdec": -5.0,
        "pmdec_error": 0.5,
        "ra_pmra_corr": 0.0,
        "ra_pmdec_corr": 0.0,
        "dec_pmra_corr": 0.0,
        "dec_pmdec_corr": 0.0,
        "pmra_pmdec_corr": 0.0,
        "ref_epoch": 2016.0,
    }
    result = astrometric_covariance_to_epoch(row, target_epoch=2000.0)

    assert result == {"status": "INVALID"}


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
                "ra_dec_corr": 0.0,
                "ra_pmra_corr": 0.0,
                "ra_pmdec_corr": 0.0,
                "dec_pmra_corr": 0.0,
                "dec_pmdec_corr": 0.0,
                "pmra_pmdec_corr": 0.0,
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
                "ra_dec_corr": 0.0,
                "ra_pmra_corr": 0.0,
                "ra_pmdec_corr": 0.0,
                "dec_pmra_corr": 0.0,
                "dec_pmdec_corr": 0.0,
                "pmra_pmdec_corr": 0.0,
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


def test_three_way_association_preserves_positional_only_status():
    from scripts.experimental.crossmatch_gaia_dr4_epoch import (
        build_three_way_association,
    )

    candidate_frame = pd.DataFrame(
        [
            {
                "source_id": "ASASSN-V TEST",
                "source_class": "EW",
                "dr24_oid": 123456,
                "dr24_ra_deg": 100.0001,
                "dr24_dec_deg": 20.0,
                "filtercode": "zg",
                "separation_arcsec": 0.5,
                "ngoodobsrel": 25,
            }
        ]
    )
    gaia_candidates = pd.DataFrame(
        [
            {
                "source_id": "ASASSN-V TEST",
                "gaia_source_id": 999,
                "gaia_ra_j2000_deg": 100.0,
                "gaia_dec_j2000_deg": 20.0,
                "separation_after_propagation_to_j2000_arcsec": 0.4,
            }
        ]
    )
    gaia_summary = pd.DataFrame(
        [
            {
                "source_id": "ASASSN-V TEST",
                "gaia_candidates_within_1_arcsec": 1,
                "positional_candidate_status": "SINGLE_CANDIDATE_WITHIN_1_ARCSEC",
            }
        ]
    )
    triad, summary = build_three_way_association(
        candidate_frame,
        gaia_candidates,
        gaia_summary,
        expected_oid_rows=1,
        expected_source_count=1,
    )
    assert len(triad) == 1
    assert triad.iloc[0]["three_way_positional_status"] == (
        "THREE_WAY_POSITIONAL_CONSISTENCY_WITHIN_1_ARCSEC"
    )
    assert not bool(triad.iloc[0]["physical_identity_confirmed"])
    assert summary.iloc[0]["dr24_oids_within_1_arcsec_of_gaia_j2000"] == 1


def test_three_way_association_does_not_resolve_multiple_gaia_matches():
    from scripts.experimental.crossmatch_gaia_dr4_epoch import (
        build_three_way_association,
    )

    candidate_frame = pd.DataFrame(
        [
            {
                "source_id": "ASASSN-V TEST",
                "source_class": "EW",
                "dr24_oid": 123456,
                "dr24_ra_deg": 100.0001,
                "dr24_dec_deg": 20.0,
                "filtercode": "zr",
                "separation_arcsec": 0.5,
                "ngoodobsrel": 25,
            }
        ]
    )
    gaia_candidates = pd.DataFrame(
        [
            {
                "source_id": "ASASSN-V TEST",
                "gaia_source_id": 999,
                "gaia_ra_j2000_deg": 100.0,
                "gaia_dec_j2000_deg": 20.0,
                "separation_after_propagation_to_j2000_arcsec": 0.4,
            },
            {
                "source_id": "ASASSN-V TEST",
                "gaia_source_id": 1000,
                "gaia_ra_j2000_deg": 100.00001,
                "gaia_dec_j2000_deg": 20.0,
                "separation_after_propagation_to_j2000_arcsec": 0.5,
            },
        ]
    )
    gaia_summary = pd.DataFrame(
        [
            {
                "source_id": "ASASSN-V TEST",
                "gaia_candidates_within_1_arcsec": 2,
                "positional_candidate_status": "MULTIPLE_CANDIDATES_WITHIN_1_ARCSEC",
            }
        ]
    )
    triad, _ = build_three_way_association(
        candidate_frame,
        gaia_candidates,
        gaia_summary,
        expected_oid_rows=1,
        expected_source_count=1,
    )
    assert triad.iloc[0]["three_way_positional_status"] == (
        "AMBIGUOUS_MULTIPLE_GAIA_CANDIDATES"
    )
    assert not bool(triad.iloc[0]["physical_identity_confirmed"])
