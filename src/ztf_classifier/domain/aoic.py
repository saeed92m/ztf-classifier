"""Conservative astrometric association primitives for AOIC.

This module scores positional candidates. It does not assert physical identity.
Automatic decisions are limited to PROBABLE, AMBIGUOUS, UNMATCHED and
REJECTED. CONFIRMED requires an external, independently reviewed evidence path.
All angles are degrees at the API boundary, mas for astrometric uncertainties,
and arcsec for returned separations and covariance.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum
from math import cos, exp, isfinite, pi, radians, sqrt


class AssociationDecision(str, Enum):
    PROBABLE = "probable"
    AMBIGUOUS = "ambiguous"
    UNMATCHED = "unmatched"
    REJECTED = "rejected"


@dataclass(frozen=True)
class AstrometricPosition:
    ra_deg: float
    dec_deg: float
    epoch_jyear: float | None
    position_sigma_mas: float
    pm_ra_cosdec_mas_yr: float = 0.0
    pm_dec_mas_yr: float = 0.0
    pm_ra_sigma_mas_yr: float = 0.0
    pm_dec_sigma_mas_yr: float = 0.0
    proper_motion_available: bool = False

    def __post_init__(self) -> None:
        numeric = (
            self.ra_deg,
            self.dec_deg,
            self.position_sigma_mas,
            self.pm_ra_cosdec_mas_yr,
            self.pm_dec_mas_yr,
            self.pm_ra_sigma_mas_yr,
            self.pm_dec_sigma_mas_yr,
        )
        if not all(isfinite(value) for value in numeric):
            raise ValueError("astrometric values must be finite.")
        if self.epoch_jyear is not None and not isfinite(self.epoch_jyear):
            raise ValueError("astrometric reference epoch must be finite or unknown.")
        if not 0.0 <= self.ra_deg < 360.0:
            raise ValueError("ra_deg must be in [0, 360).")
        if not -90.0 <= self.dec_deg <= 90.0:
            raise ValueError("dec_deg must be in [-90, 90].")
        if not isinstance(self.proper_motion_available, bool):
            raise TypeError("proper_motion_available must be boolean.")
        if (
            min(
                self.position_sigma_mas,
                self.pm_ra_sigma_mas_yr,
                self.pm_dec_sigma_mas_yr,
            )
            < 0
        ):
            raise ValueError("astrometric uncertainties cannot be negative.")


@dataclass(frozen=True)
class CandidatePosition:
    candidate_id: str
    position: AstrometricPosition
    local_density_per_arcsec2: float

    def __post_init__(self) -> None:
        if not self.candidate_id.strip():
            raise ValueError("candidate_id is required.")
        if (
            not isfinite(self.local_density_per_arcsec2)
            or self.local_density_per_arcsec2 <= 0
        ):
            raise ValueError("local source density must be finite and positive.")


@dataclass(frozen=True)
class CandidateScore:
    candidate_id: str
    separation_arcsec: float
    chi2: float
    likelihood_ratio: float
    posterior_probability: float


@dataclass(frozen=True)
class AssociationResult:
    decision: AssociationDecision
    candidates: tuple[CandidateScore, ...]
    reason: str
    method: str = "epoch_propagated_diagonal_covariance_likelihood_ratio"
    method_version: str = "0.1.0"
    calibration_status: str = "UNCALIBRATED"
    physical_identity_confirmed: bool = False


def propagate_position(
    position: AstrometricPosition, target_epoch_jyear: float
) -> AstrometricPosition:
    """Propagate a 5-parameter linear position in the local tangent plane.

    This is a first-order propagation. It does not apply parallax, radial
    velocity, perspective acceleration, or a full Gaia covariance matrix.
    Callers must use it only when those effects are negligible or covered by
    a conservative uncertainty budget.
    """
    if not isfinite(target_epoch_jyear):
        raise ValueError("target epoch must be finite.")
    if position.epoch_jyear is None:
        raise ValueError(
            "astrometric reference epoch is unknown; refusing position propagation."
        )
    dt = target_epoch_jyear - position.epoch_jyear
    if abs(dt) > 1e-12 and not position.proper_motion_available:
        raise ValueError(
            "proper motion is unavailable; refusing unsupported epoch propagation."
        )
    cos_dec = cos(radians(position.dec_deg))
    if abs(cos_dec) < 1e-8 and position.pm_ra_cosdec_mas_yr != 0:
        raise ValueError("RA propagation is ill-conditioned at the pole.")
    delta_dec_deg = position.pm_dec_mas_yr * dt / 3_600_000.0
    delta_ra_deg = (
        position.pm_ra_cosdec_mas_yr * dt / (3_600_000.0 * cos_dec)
        if abs(cos_dec) >= 1e-8
        else 0.0
    )
    dec = position.dec_deg + delta_dec_deg
    if not -90.0 <= dec <= 90.0:
        raise ValueError("linear propagation crossed a celestial pole.")
    return AstrometricPosition(
        ra_deg=(position.ra_deg + delta_ra_deg) % 360.0,
        dec_deg=dec,
        epoch_jyear=target_epoch_jyear,
        position_sigma_mas=sqrt(
            position.position_sigma_mas**2
            + (abs(dt) * position.pm_ra_sigma_mas_yr) ** 2
            + (abs(dt) * position.pm_dec_sigma_mas_yr) ** 2
        ),
        pm_ra_cosdec_mas_yr=position.pm_ra_cosdec_mas_yr,
        pm_dec_mas_yr=position.pm_dec_mas_yr,
        pm_ra_sigma_mas_yr=position.pm_ra_sigma_mas_yr,
        pm_dec_sigma_mas_yr=position.pm_dec_sigma_mas_yr,
        proper_motion_available=position.proper_motion_available,
    )


def _tangent_offsets_arcsec(
    ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float
) -> tuple[float, float]:
    dra = (ra2_deg - ra1_deg + 180.0) % 360.0 - 180.0
    mean_dec = radians((dec1_deg + dec2_deg) / 2.0)
    east = dra * cos(mean_dec) * 3600.0
    north = (dec2_deg - dec1_deg) * 3600.0
    return east, north


def score_candidates(
    source: AstrometricPosition,
    candidates: Iterable[CandidatePosition],
    *,
    target_epoch_jyear: float,
    counterpart_prior: float = 0.9,
    min_posterior: float = 0.99,
    min_odds_over_second: float = 20.0,
    max_chi2: float = 25.0,
) -> AssociationResult:
    """Rank all candidates with a positional LR and explicit background density.

    The posterior is a candidate-ranking statistic, not calibrated truth.
    Thresholds are policy parameters and remain UNCALIBRATED until controls
    establish empirical false-match and false-nonmatch rates.
    """
    for name, value in (
        ("counterpart_prior", counterpart_prior),
        ("min_posterior", min_posterior),
    ):
        if not isfinite(value) or not 0.0 < value < 1.0:
            raise ValueError(f"{name} must be strictly between zero and one.")
    if not isfinite(min_odds_over_second) or min_odds_over_second <= 1:
        raise ValueError("min_odds_over_second must be greater than one.")
    if not isfinite(max_chi2) or max_chi2 <= 0:
        raise ValueError("max_chi2 must be positive and finite.")

    propagated = propagate_position(source, target_epoch_jyear)
    raw: list[tuple[str, float, float, float]] = []
    seen: set[str] = set()
    for candidate in candidates:
        if candidate.candidate_id in seen:
            raise ValueError("candidate IDs must be unique.")
        seen.add(candidate.candidate_id)
        candidate_pos = propagate_position(candidate.position, target_epoch_jyear)
        east, north = _tangent_offsets_arcsec(
            propagated.ra_deg,
            propagated.dec_deg,
            candidate_pos.ra_deg,
            candidate_pos.dec_deg,
        )
        source_sigma = propagated.position_sigma_mas / 1000.0
        candidate_sigma = candidate_pos.position_sigma_mas / 1000.0
        variance = source_sigma**2 + candidate_sigma**2
        if variance <= 0:
            raise ValueError("combined positional variance must be positive.")
        chi2 = (east * east + north * north) / variance
        separation = sqrt(east * east + north * north)
        # Isotropic 2-D Gaussian positional density divided by local
        # background density. Units cancel because both are per arcsec^2.
        positional_density = exp(-0.5 * chi2) / (2.0 * pi * variance)
        likelihood_ratio = positional_density / candidate.local_density_per_arcsec2
        raw.append((candidate.candidate_id, separation, chi2, likelihood_ratio))

    if not raw:
        return AssociationResult(
            AssociationDecision.UNMATCHED, (), "no positional candidates supplied"
        )
    denominator = sum(item[3] for item in raw) + (
        (1.0 - counterpart_prior) / counterpart_prior
    )
    scored = tuple(
        CandidateScore(
            candidate_id=item[0],
            separation_arcsec=item[1],
            chi2=item[2],
            likelihood_ratio=item[3],
            posterior_probability=item[3] / denominator,
        )
        for item in sorted(raw, key=lambda value: value[3], reverse=True)
    )
    best = scored[0]
    second_probability = scored[1].posterior_probability if len(scored) > 1 else 0.0
    odds_over_second = (
        float("inf")
        if second_probability == 0
        else best.posterior_probability / second_probability
    )
    if best.chi2 > max_chi2:
        decision = AssociationDecision.REJECTED
        reason = "best candidate exceeds the configured positional chi-square limit"
    elif (
        best.posterior_probability >= min_posterior
        and odds_over_second >= min_odds_over_second
    ):
        decision = AssociationDecision.PROBABLE
        reason = (
            "unique positional candidate passes provisional score thresholds; "
            "independent identity evidence is still required"
        )
    else:
        decision = AssociationDecision.AMBIGUOUS
        reason = (
            "candidate evidence does not meet the provisional uniqueness thresholds"
        )

    return AssociationResult(decision, scored, reason)
