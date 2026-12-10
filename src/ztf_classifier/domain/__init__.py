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
    "AssociationEvidence",
    "AssociationStatus",
    "AstrometricComparison",
    "AstrometricComparisonStatus",
    "AstrometricState",
    "AstrophysicalSourceRef",
    "CatalogEntryRef",
    "EntityKind",
    "IdentityStatus",
    "PropagatedAstrometry",
    "SourceAssociation",
    "SurveyObjectRef",
    "TangentPlaneCovariance",
    "TangentPlaneCrossCovariance",
    "compare_astrometry",
    "propagate_astrometry",
    "validate_source_confirmation",
]
