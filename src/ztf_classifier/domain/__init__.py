"""Domain contracts for the scientific analysis platform."""

from ztf_classifier.domain.aoic import (\n    AssociationDecision,\n    AssociationResult,\n    AstrometricPosition,\n    CandidatePosition,\n    CandidateScore,\n    propagate_position,\n    score_candidates,\n)\nfrom ztf_classifier.domain.source_identity import (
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
    "AstrophysicalSourceRef",
    "CatalogEntryRef",
    "EntityKind",
    "IdentityStatus",
    "SourceAssociation",
    "SurveyObjectRef",
    "validate_source_confirmation",
]
