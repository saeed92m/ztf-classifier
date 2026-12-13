"""Canonical external sources used by the active scientific-validation product gate. Retired research sources are not registered here.

This module contains source metadata and acquisition contracts only. A landing
page is never silently treated as a benchmark artifact.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationSource:
    """Versioned description of an external scientific-validation source."""

    source_id: str
    name: str
    source_type: str
    version: str
    url: str
    provenance_role: str
    acquisition: str
    acquisition_url: str | None = None
    expected_md5: str | None = None
    immutable_evidence_required: bool = True


SOURCES: tuple[ValidationSource, ...] = (
    ValidationSource(
        source_id="star_embed_ztf_40k",
        name="StarEmbed ZTF_40k",
        source_type="dataset",
        version="2026-05 dataset snapshot",
        url="https://huggingface.co/datasets/StarEmbed/ZTF_40k",
        provenance_role="ground_truth",
        acquisition="Acquire all five source Parquet artifacts from a content-addressed Hugging Face revision; record the resolved revision, exact URLs, sizes, and SHA-256 hashes.",
    ),
    ValidationSource(
        source_id="ztf_dr24_source_subset",
        name="ZTF Data Release 24",
        source_type="survey_release",
        version="DR24 (2026-01-22)",
        url="https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/",
        provenance_role="metadata_probe",
        acquisition=(
            "Fetch bounded DR24 Objects Table metadata only. Record release metadata, "
            "object IDs, query parameters, and returned-artifact hashes. This source "
            "subset contains no class labels and is not a training or evaluation cohort."
        ),
    ),
    ValidationSource(
        source_id="alerce_reference",
        name="ALeRCE ZTF reference system",
        source_type="reference_system",
        version="live service; pin response manifest per run",
        url="https://tap.alerce.online/tap",
        provenance_role="reference_system",
        acquisition="Query the ALeRCE TAP service through an explicit query manifest; store query text, retrieval timestamp, response hashes, and schema metadata.",
    ),
)


def get_source(source_id: str) -> ValidationSource:
    """Return a canonical source descriptor or raise KeyError."""
    for source in SOURCES:
        if source.source_id == source_id:
            return source
    raise KeyError(source_id)


def source_ids() -> tuple[str, ...]:
    """Return source identifiers in stable order."""
    return tuple(source.source_id for source in SOURCES)
