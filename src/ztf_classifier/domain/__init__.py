"""Domain contracts for the scientific analysis platform."""

from ztf_classifier.domain.astrometry import (
    AstrometricComparison,
    AstrometricComparisonStatus,
    AstrometricState,
    PropagatedAstrometry,
    TangentPlaneCovariance,
    TangentPlaneCrossCovariance,
    compare_astrometry,
    propagate_astrometry,
)

from ztf_classifier.domain.source_identity import (
    AssociationEvidence,
    AssociationStatus,
    AstrophysicalSourceRef,
    CatalogEntryRef,
    EntityKind,
    IdentityStatus,
    SourceAssociation,
    SurveyObjectRef,
    validate_source_confirmation,
)

__all__ = [
    "AstrometricComparison",
    "AstrometricComparisonStatus",
    "AstrometricState",
    "PropagatedAstrometry",
    "TangentPlaneCovariance",
    "TangentPlaneCrossCovariance",
    "compare_astrometry",
    "propagate_astrometry",
    "AssociationEvidence",
    "AssociationStatus",
    "AstrophysicalSourceRef",
    "CatalogEntryRef",
    "EntityKind",
    "IdentityStatus",
    "SourceAssociation",
    "SurveyObjectRef",
    "validate_source_confirmation",
]
