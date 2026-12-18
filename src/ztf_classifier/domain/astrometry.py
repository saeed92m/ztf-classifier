"""Epoch- and uncertainty-aware astrometric comparison contracts.

This module produces positional evidence only. It never confirms, merges, or
rejects astrophysical source identity.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import hypot, isfinite

import astropy.units as u
import numpy as np
from astropy.coordinates import SkyCoord
from astropy.time import Time

from ztf_classifier.domain.source_identity import CatalogEntryRef

_VALID_TIME_SCALES = {"tai", "tcb", "tcg", "tdb", "tt", "ut1", "utc"}


@dataclass(frozen=True)
class TangentPlaneCovariance:
    """Symmetric 2x2 covariance in the local east/north tangent plane.

    Diagonal and off-diagonal terms are in mas^2. The same value object is
    also used for proper-motion covariance, in (mas/year)^2.
    """

    east_east: float
    east_north: float
    north_north: float

    def __post_init__(self) -> None:
        values = (self.east_east, self.east_north, self.north_north)
        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
            for value in values
        ):
            raise ValueError("covariance terms must be finite numbers.")
        if self.east_east < 0 or self.north_north < 0:
            raise ValueError("covariance variances must be non-negative.")
        determinant = self.east_east * self.north_north - self.east_north**2
        tolerance = (
            max(
                1.0,
                abs(self.east_east * self.north_north),
                self.east_north**2,
            )
            * 1e-12
        )
        if determinant < -tolerance:
            raise ValueError("covariance matrix must be positive semidefinite.")


@dataclass(frozen=True)
class TangentPlaneCrossCovariance:
    """Position/proper-motion cross-covariance in mas^2/year.

    Values are ordered as east-east, east-north, north-east, north-north.
    This matrix is not symmetric in general.
    """

    east_east: float
    east_north: float
    north_east: float
    north_north: float

    def __post_init__(self) -> None:
        values = (
            self.east_east,
            self.east_north,
            self.north_east,
            self.north_north,
        )
        if any(
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not isfinite(value)
            for value in values
        ):
            raise ValueError("cross-covariance terms must be finite numbers.")


@dataclass(frozen=True)
class AstrometricState:
    """One catalogue astrometric solution with explicit epoch and provenance."""

    catalog_entry: CatalogEntryRef
    ra_deg: float
    dec_deg: float
    coordinate_frame: str
    reference_epoch_jyear: float
    reference_epoch_scale: str
    provenance_ref: str
    position_covariance: TangentPlaneCovariance | None = None
    proper_motion_east_mas_per_year: float | None = None
    proper_motion_north_mas_per_year: float | None = None
    proper_motion_covariance: TangentPlaneCovariance | None = None
    position_pm_cross_covariance: TangentPlaneCrossCovariance | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.catalog_entry, CatalogEntryRef):
            raise TypeError("catalog_entry must be a CatalogEntryRef.")
        if self.position_covariance is not None and not isinstance(
            self.position_covariance, TangentPlaneCovariance
        ):
            raise TypeError("position_covariance must be a TangentPlaneCovariance.")
        if self.proper_motion_covariance is not None and not isinstance(
            self.proper_motion_covariance, TangentPlaneCovariance
        ):
            raise TypeError(
                "proper_motion_covariance must be a TangentPlaneCovariance."
            )
        if (
            isinstance(self.ra_deg, bool)
            or not isinstance(self.ra_deg, (int, float))
            or not isfinite(self.ra_deg)
            or not 0.0 <= self.ra_deg < 360.0
        ):
            raise ValueError("ra_deg must be finite and in [0, 360).")
        if (
            isinstance(self.dec_deg, bool)
            or not isinstance(self.dec_deg, (int, float))
            or not isfinite(self.dec_deg)
            or not -90.0 <= self.dec_deg <= 90.0
        ):
            raise ValueError("dec_deg must be finite and in [-90, 90].")
        if self.coordinate_frame != "ICRS":
            raise ValueError("coordinate_frame must be explicitly normalized to ICRS.")
        if (
            isinstance(self.reference_epoch_jyear, bool)
            or not isinstance(self.reference_epoch_jyear, (int, float))
            or not isfinite(self.reference_epoch_jyear)
        ):
            raise ValueError("reference_epoch_jyear must be finite.")
        if (
            not isinstance(self.reference_epoch_scale, str)
            or self.reference_epoch_scale.lower() not in _VALID_TIME_SCALES
        ):
            raise ValueError(
                "reference_epoch_scale must be a supported Astropy time scale."
            )
        if not isinstance(self.provenance_ref, str) or not self.provenance_ref.strip():
            raise ValueError("provenance_ref must be a non-empty string.")

        pm_values = (
            self.proper_motion_east_mas_per_year,
            self.proper_motion_north_mas_per_year,
        )
        if self.position_pm_cross_covariance is not None:
            if not isinstance(
                self.position_pm_cross_covariance, TangentPlaneCrossCovariance
            ):
                raise TypeError(
                    "position_pm_cross_covariance must be a "
                    "TangentPlaneCrossCovariance."
                )
            if (
                self.position_covariance is None
                or self.proper_motion_covariance is None
                or pm_values[0] is None
            ):
                raise ValueError(
                    "position/proper-motion cross-covariance requires position "
                    "and proper-motion covariance and proper-motion components."
                )
            position = self.position_covariance
            motion = self.proper_motion_covariance
            cross = self.position_pm_cross_covariance
            joint_covariance = np.array(
                [
                    [
                        position.east_east,
                        position.east_north,
                        cross.east_east,
                        cross.east_north,
                    ],
                    [
                        position.east_north,
                        position.north_north,
                        cross.north_east,
                        cross.north_north,
                    ],
                    [
                        cross.east_east,
                        cross.north_east,
                        motion.east_east,
                        motion.east_north,
                    ],
                    [
                        cross.east_north,
                        cross.north_north,
                        motion.east_north,
                        motion.north_north,
                    ],
                ],
                dtype=float,
            )
            eigenvalues = np.linalg.eigvalsh(joint_covariance)
            tolerance = max(1.0, float(np.max(np.abs(eigenvalues)))) * 1e-10
            if float(np.min(eigenvalues)) < -tolerance:
                raise ValueError(
                    "joint position/proper-motion covariance must be "
                    "positive semidefinite."
                )
        if (pm_values[0] is None) != (pm_values[1] is None):
            raise ValueError("both proper-motion components must be supplied together.")
        if any(
            value is not None
            and (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not isfinite(value)
            )
            for value in pm_values
        ):
            raise ValueError("proper-motion components must be finite numbers.")
        if self.proper_motion_covariance is not None and pm_values[0] is None:
            raise ValueError(
                "proper-motion covariance requires proper-motion components."
            )


class AstrometricComparisonStatus(str, Enum):
    """Availability of a raw positional comparison score."""

    SCORED = "scored"
    INSUFFICIENT_UNCERTAINTY = "insufficient_uncertainty"
    SINGULAR_COVARIANCE = "singular_covariance"


@dataclass(frozen=True)
class PropagatedAstrometry:
    """Astrometric state propagated to one explicitly requested epoch."""

    catalog_entry: CatalogEntryRef
    target_epoch_jyear: float
    target_epoch_scale: str
    ra_deg: float
    dec_deg: float
    position_covariance: TangentPlaneCovariance | None
    method: str
    assumptions: tuple[str, ...]


@dataclass(frozen=True)
class AstrometricComparison:
    """Raw positional evidence; not a match probability or identity decision."""

    left_entry: CatalogEntryRef
    right_entry: CatalogEntryRef
    target_epoch_jyear: float
    target_epoch_scale: str
    separation_arcsec: float
    mahalanobis_squared: float | None
    status: AstrometricComparisonStatus
    method_version: str = "tangent-plane-mahalanobis-v1"
    limitations: tuple[str, ...] = (
        "A positional score is not a calibrated match probability.",
        "A positional score does not confirm physical-source identity.",
        "The covariance comparison uses a local tangent-plane approximation.",
        "Covariance bases are not rotated for widely separated coordinates.",
        "Parallax, radial velocity and perspective acceleration are not modelled.",
    )
    assumptions: tuple[str, ...] = ()


def propagate_astrometry(
    state: AstrometricState,
    target_epoch_jyear: float,
    target_epoch_scale: str,
) -> PropagatedAstrometry:
    """Propagate an ICRS position to a requested Julian year.

    Mean coordinates use Astropy space motion. Covariance is propagated only
    when position, proper-motion and position/proper-motion cross-covariance
    inputs are all available. The covariance model is first-order in the local
    tangent plane.
    """
    if (
        isinstance(target_epoch_jyear, bool)
        or not isinstance(target_epoch_jyear, (int, float))
        or not isfinite(target_epoch_jyear)
    ):
        raise ValueError("target_epoch_jyear must be finite.")

    if (
        not isinstance(target_epoch_scale, str)
        or target_epoch_scale.lower() not in _VALID_TIME_SCALES
    ):
        raise ValueError("target_epoch_scale must be a supported Astropy time scale.")

    reference_time = Time(
        state.reference_epoch_jyear,
        format="jyear",
        scale=state.reference_epoch_scale.lower(),
    )
    target_time = Time(
        target_epoch_jyear,
        format="jyear",
        scale=target_epoch_scale.lower(),
    )
    delta_years = float((target_time - reference_time).to_value(u.yr))
    if abs(delta_years) < 1e-12:
        return PropagatedAstrometry(
            catalog_entry=state.catalog_entry,
            target_epoch_jyear=float(target_epoch_jyear),
            target_epoch_scale=target_epoch_scale.lower(),
            ra_deg=float(state.ra_deg),
            dec_deg=float(state.dec_deg),
            position_covariance=state.position_covariance,
            method="identity_at_reference_epoch",
            assumptions=(),
        )

    if state.proper_motion_east_mas_per_year is None:
        raise ValueError(
            "proper motion is required when propagating between different epochs."
        )

    coordinate = SkyCoord(
        ra=state.ra_deg * u.deg,
        dec=state.dec_deg * u.deg,
        frame="icrs",
        obstime=reference_time,
        pm_ra_cosdec=state.proper_motion_east_mas_per_year * u.mas / u.yr,
        pm_dec=state.proper_motion_north_mas_per_year * u.mas / u.yr,
    )
    propagated = coordinate.apply_space_motion(new_obstime=target_time)

    covariance = None
    assumptions: list[str] = []
    if (
        state.position_covariance is not None
        and state.proper_motion_covariance is not None
        and state.position_pm_cross_covariance is not None
    ):
        position = state.position_covariance
        motion = state.proper_motion_covariance
        cross = state.position_pm_cross_covariance
        covariance = TangentPlaneCovariance(
            east_east=(
                position.east_east
                + 2.0 * delta_years * cross.east_east
                + delta_years**2 * motion.east_east
            ),
            east_north=(
                position.east_north
                + delta_years * (cross.east_north + cross.north_east)
                + delta_years**2 * motion.east_north
            ),
            north_north=(
                position.north_north
                + 2.0 * delta_years * cross.north_north
                + delta_years**2 * motion.north_north
            ),
        )
        assumptions.append(
            "Covariance propagation uses a first-order local tangent-plane model."
        )
    else:
        assumptions.append(
            "Propagated positional covariance is unavailable because the full "
            "position, proper-motion and cross-covariance inputs were not supplied."
        )

    return PropagatedAstrometry(
        catalog_entry=state.catalog_entry,
        target_epoch_jyear=float(target_epoch_jyear),
        target_epoch_scale=target_epoch_scale.lower(),
        ra_deg=float(propagated.ra.to_value(u.deg) % 360.0),
        dec_deg=float(propagated.dec.to_value(u.deg)),
        position_covariance=covariance,
        method="astropy_space_motion_icrs_v1",
        assumptions=tuple(assumptions),
    )


def compare_astrometry(
    left: AstrometricState,
    right: AstrometricState,
    target_epoch_jyear: float,
    target_epoch_scale: str,
) -> AstrometricComparison:
    """Compare two positions at one epoch without deciding source identity."""
    left_at_epoch = propagate_astrometry(left, target_epoch_jyear, target_epoch_scale)
    right_at_epoch = propagate_astrometry(right, target_epoch_jyear, target_epoch_scale)

    left_coordinate = SkyCoord(
        ra=left_at_epoch.ra_deg * u.deg,
        dec=left_at_epoch.dec_deg * u.deg,
        frame="icrs",
    )
    right_coordinate = SkyCoord(
        ra=right_at_epoch.ra_deg * u.deg,
        dec=right_at_epoch.dec_deg * u.deg,
        frame="icrs",
    )
    east, north = left_coordinate.spherical_offsets_to(right_coordinate)
    east_mas = float(east.to_value(u.mas))
    north_mas = float(north.to_value(u.mas))
    separation_arcsec = hypot(east_mas, north_mas) / 1000.0

    assumptions = tuple(
        dict.fromkeys(left_at_epoch.assumptions + right_at_epoch.assumptions)
    )
    left_covariance = left_at_epoch.position_covariance
    right_covariance = right_at_epoch.position_covariance
    if left_covariance is None or right_covariance is None:
        return AstrometricComparison(
            left_entry=left.catalog_entry,
            right_entry=right.catalog_entry,
            target_epoch_jyear=float(target_epoch_jyear),
            target_epoch_scale=target_epoch_scale.lower(),
            separation_arcsec=separation_arcsec,
            mahalanobis_squared=None,
            status=AstrometricComparisonStatus.INSUFFICIENT_UNCERTAINTY,
            assumptions=assumptions,
        )

    east_east = left_covariance.east_east + right_covariance.east_east
    east_north = left_covariance.east_north + right_covariance.east_north
    north_north = left_covariance.north_north + right_covariance.north_north
    determinant = east_east * north_north - east_north**2
    if determinant <= 0.0:
        return AstrometricComparison(
            left_entry=left.catalog_entry,
            right_entry=right.catalog_entry,
            target_epoch_jyear=float(target_epoch_jyear),
            target_epoch_scale=target_epoch_scale.lower(),
            separation_arcsec=separation_arcsec,
            mahalanobis_squared=None,
            status=AstrometricComparisonStatus.SINGULAR_COVARIANCE,
            assumptions=assumptions,
        )

    mahalanobis_squared = (
        north_north * east_mas**2
        - 2.0 * east_north * east_mas * north_mas
        + east_east * north_mas**2
    ) / determinant
    if not isfinite(mahalanobis_squared) or mahalanobis_squared < -1e-10:
        raise ValueError("astrometric comparison produced an invalid quadratic form.")

    return AstrometricComparison(
        left_entry=left.catalog_entry,
        right_entry=right.catalog_entry,
        target_epoch_jyear=float(target_epoch_jyear),
        target_epoch_scale=target_epoch_scale.lower(),
        separation_arcsec=separation_arcsec,
        mahalanobis_squared=max(0.0, mahalanobis_squared),
        status=AstrometricComparisonStatus.SCORED,
        assumptions=assumptions,
    )
