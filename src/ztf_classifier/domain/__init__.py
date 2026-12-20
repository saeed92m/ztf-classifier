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
    "AssociationResult",
    "AstrometricPosition",
    "CandidatePosition",
    "CandidateScore",
    "propagate_position",
    "score_candidates",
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
