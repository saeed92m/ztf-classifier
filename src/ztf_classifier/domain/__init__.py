"""Domain contracts for the scientific analysis platform."""

from ztf_classifier.domain.aoic import (
    AssociationDecision,
    AssociationResult,
    AstrometricPosition,
    CandidatePosition,
    CandidateScore,
    propagate_position,
    score_candidates,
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
    "AssociationDecision",
    "AssociationEvidence",
    "AssociationResult",
    "AssociationStatus",
    "AstrometricPosition",
    "AstrophysicalSourceRef",
    "CandidatePosition",
    "CandidateScore",
    "CatalogEntryRef",
    "EntityKind",
    "IdentityStatus",
    "SourceAssociation",
    "SurveyObjectRef",
    "propagate_position",
    "score_candidates",
    "validate_source_confirmation",
]
