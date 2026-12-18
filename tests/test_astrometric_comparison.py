import re

import pytest

from ztf_classifier.domain.astrometry import (
    AstrometricComparisonStatus,
    AstrometricState,
    TangentPlaneCovariance,
    TangentPlaneCrossCovariance,
    compare_astrometry,
    propagate_astrometry,
)
from ztf_classifier.domain.source_identity import CatalogEntryRef


def _state(
    entry_id: str,
    *,
    ra_deg: float = 10.0,
    dec_deg: float = 20.0,
    epoch: float = 2016.0,
    epoch_scale: str = "tcb",
    position_covariance: TangentPlaneCovariance | None = None,
    pm_east: float | None = None,
    pm_north: float | None = None,
    pm_covariance: TangentPlaneCovariance | None = None,
    position_pm_cross_covariance: TangentPlaneCrossCovariance | None = None,
) -> AstrometricState:
    return AstrometricState(
        catalog_entry=CatalogEntryRef(
            catalog="Gaia",
            release="DR3",
            entry_id=entry_id,
        ),
        ra_deg=ra_deg,
        dec_deg=dec_deg,
        coordinate_frame="ICRS",
        reference_epoch_jyear=epoch,
        reference_epoch_scale=epoch_scale,
        provenance_ref=f"manifest:{entry_id}",
        position_covariance=position_covariance,
        proper_motion_east_mas_per_year=pm_east,
        proper_motion_north_mas_per_year=pm_north,
        proper_motion_covariance=pm_covariance,
        position_pm_cross_covariance=position_pm_cross_covariance,
    )


def test_tangent_plane_covariance_rejects_non_positive_semidefinite_matrix() -> None:
    with pytest.raises(ValueError, match="positive semidefinite"):
        TangentPlaneCovariance(
            east_east=1.0,
            east_north=2.0,
            north_north=1.0,
        )


def test_astrometric_state_rejects_invalid_coordinates_and_frame() -> None:
    with pytest.raises(
        ValueError,
        match=re.escape("ra_deg must be finite and in [0, 360)."),
    ):
        _state("bad-ra", ra_deg=360.0)
    with pytest.raises(ValueError, match=r"dec_deg.*[-90, 90]"):
        _state("bad-dec", dec_deg=91.0)
    with pytest.raises(ValueError, match="normalized to ICRS"):
        AstrometricState(
            catalog_entry=CatalogEntryRef("Gaia", "DR3", "bad-frame"),
            ra_deg=10.0,
            dec_deg=20.0,
            coordinate_frame="FK5",
            reference_epoch_jyear=2016.0,
            reference_epoch_scale="tcb",
            provenance_ref="manifest:bad-frame",
        )


def test_proper_motion_components_must_be_supplied_together() -> None:
    with pytest.raises(ValueError, match="supplied together"):
        _state("partial-pm", pm_east=10.0)


def test_reference_epoch_scale_must_be_supported() -> None:
    with pytest.raises(ValueError, match="supported Astropy time scale"):
        _state("invalid-time-scale", epoch_scale="local")


def test_different_time_scales_are_not_treated_as_the_same_epoch() -> None:
    state = _state("different-time-scale", epoch=2016.0, epoch_scale="tcb")
    with pytest.raises(ValueError, match="proper motion is required"):
        propagate_astrometry(state, 2016.0, "tt")


def test_epoch_change_requires_proper_motion() -> None:
    with pytest.raises(ValueError, match="proper motion is required"):
        propagate_astrometry(_state("no-pm"), 2020.0, "tcb")


def test_joint_position_motion_covariance_must_be_positive_semidefinite() -> None:
    with pytest.raises(ValueError, match="joint position/proper-motion covariance"):
        _state(
            "invalid-joint-covariance",
            pm_east=10.0,
            pm_north=5.0,
            position_covariance=TangentPlaneCovariance(1.0, 0.0, 1.0),
            pm_covariance=TangentPlaneCovariance(1.0, 0.0, 1.0),
            position_pm_cross_covariance=TangentPlaneCrossCovariance(
                2.0, 0.0, 0.0, 2.0
            ),
        )


def test_propagation_preserves_position_at_same_epoch_without_proper_motion() -> None:
    state = _state("same-epoch", ra_deg=10.0, dec_deg=20.0)
    result = propagate_astrometry(state, 2016.0, "tcb")

    assert result.ra_deg == pytest.approx(10.0)
    assert result.dec_deg == pytest.approx(20.0)
    assert result.method == "identity_at_reference_epoch"


def test_propagation_uses_proper_motion_and_records_covariance_assumptions() -> None:
    state = _state(
        "with-pm",
        ra_deg=10.0,
        dec_deg=0.0,
        pm_east=100.0,
        pm_north=0.0,
        position_covariance=TangentPlaneCovariance(4.0, 0.0, 4.0),
        pm_covariance=TangentPlaneCovariance(1.0, 0.0, 1.0),
        position_pm_cross_covariance=TangentPlaneCrossCovariance(0.0, 0.0, 0.0, 0.0),
    )
    result = propagate_astrometry(state, 2020.0, "tcb")

    east_shift_mas = (result.ra_deg - state.ra_deg) * 3_600_000.0
    assert east_shift_mas == pytest.approx(400.0, abs=0.1)
    assert result.position_covariance is not None
    assert result.position_covariance.east_east == pytest.approx(20.0)
    assert result.position_covariance.north_north == pytest.approx(20.0)
    assert any(
        "first-order local tangent-plane model" in item for item in result.assumptions
    )


def test_covariance_propagation_includes_position_motion_cross_terms() -> None:
    state = _state(
        "cross-covariance",
        pm_east=10.0,
        pm_north=5.0,
        position_covariance=TangentPlaneCovariance(4.0, 0.0, 4.0),
        pm_covariance=TangentPlaneCovariance(1.0, 0.0, 1.0),
        position_pm_cross_covariance=TangentPlaneCrossCovariance(0.1, 0.2, 0.3, 0.4),
    )
    result = propagate_astrometry(state, 2020.0, "tcb")

    assert result.position_covariance is not None
    assert result.position_covariance.east_east == pytest.approx(20.8)
    assert result.position_covariance.east_north == pytest.approx(2.0)
    assert result.position_covariance.north_north == pytest.approx(23.2)


def test_propagated_uncertainty_requires_position_motion_and_cross_covariance() -> None:
    state = _state(
        "incomplete-covariance",
        pm_east=10.0,
        pm_north=5.0,
        position_covariance=TangentPlaneCovariance(4.0, 0.0, 4.0),
        pm_covariance=TangentPlaneCovariance(1.0, 0.0, 1.0),
    )
    result = propagate_astrometry(state, 2020.0, "tcb")

    assert result.position_covariance is None
    assert any("unavailable" in item for item in result.assumptions)


def test_comparison_returns_separation_and_raw_mahalanobis_score() -> None:
    covariance = TangentPlaneCovariance(100.0, 0.0, 100.0)
    left = _state("left", dec_deg=0.0, position_covariance=covariance)
    right = _state(
        "right",
        ra_deg=10.0 + 1.0 / 3_600.0,
        dec_deg=0.0,
        position_covariance=covariance,
    )
    result = compare_astrometry(left, right, 2016.0, "tcb")

    assert result.status is AstrometricComparisonStatus.SCORED
    assert result.separation_arcsec == pytest.approx(1.0, abs=1e-5)
    assert result.mahalanobis_squared == pytest.approx(5_000.0, rel=1e-4)
    assert "not a calibrated match probability" in result.limitations[0]
    assert "does not confirm physical-source identity" in result.limitations[1]
    assert result.assumptions == ()


def test_comparison_fails_closed_when_uncertainty_is_missing() -> None:
    left = _state("left-no-error")
    right = _state("right-no-error", ra_deg=10.0001)
    result = compare_astrometry(left, right, 2016.0, "tcb")

    assert result.status is AstrometricComparisonStatus.INSUFFICIENT_UNCERTAINTY
    assert result.mahalanobis_squared is None
    assert result.separation_arcsec > 0.0


def test_comparison_does_not_invert_singular_covariance() -> None:
    covariance = TangentPlaneCovariance(0.0, 0.0, 0.0)
    left = _state("left-singular", position_covariance=covariance)
    right = _state("right-singular", position_covariance=covariance)
    result = compare_astrometry(left, right, 2016.0, "tcb")

    assert result.status is AstrometricComparisonStatus.SINGULAR_COVARIANCE
    assert result.mahalanobis_squared is None


def test_comparison_requires_motion_for_epoch_alignment() -> None:
    left = _state("left-epoch", epoch=2016.0)
    right = _state("right-epoch", epoch=2018.0)

    with pytest.raises(ValueError, match="proper motion is required"):
        compare_astrometry(left, right, 2020.0, "tcb")
