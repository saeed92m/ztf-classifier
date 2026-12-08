"""Canonical external sources used by the scientific-validation product gate.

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
    license_name: str | None = None
    terms_url: str | None = None
    allowed_use: str | None = None
    attribution: str | None = None
    rights_notes: str | None = None


SOURCES: tuple[ValidationSource, ...] = (
    ValidationSource(
        source_id="star_embed_ztf_40k",
        name="StarEmbed ZTF_40k",
        source_type="dataset",
        version="2026-05 dataset snapshot",
        url="https://huggingface.co/datasets/StarEmbed/ZTF_40k",
        provenance_role="catalogue_labels",
        acquisition="Acquire all five Parquet artifacts from the pinned Hugging Face revision; verify the five recorded SHA-256 hashes, preserve publisher splits, and use only the separately audited group-safe derivative for experiments.",
        license_name="MIT (publisher dataset-card declaration)",
        terms_url="https://huggingface.co/datasets/StarEmbed/ZTF_40k",
        allowed_use="Non-commercial research and model experiments on the published dataset under its declared MIT licence; retain citation and dataset attribution. Do not describe catalogue-derived labels as spectroscopic ground truth.",
        attribution="Cite Li et al., StarEmbed: Benchmarking Time Series Foundation Models on Astronomical Observations of Variable Stars, arXiv:2510.06200; identify the StarEmbed/ZTF_40k dataset.",
        rights_notes="The published paper describes ZTF DR23, while a public preparation script refers to DR14. This is an unresolved scientific lineage discrepancy, not evidence that the publisher's MIT declaration is absent. Preserve the discrepancy in provenance and do not claim an independently verified upstream generation chain.",
    ),
    ValidationSource(
        source_id="leaves_dr1",
        name="LEAVES DR1",
        source_type="labelled_benchmark_dataset",
        version="DR1 (NADC record published 2024-08-03)",
        url="https://nadc.china-vo.org/res/r100962/?lang=en",
        acquisition_url="https://nadc.china-vo.org/res/file_upload/download?id=47413",
        provenance_role="catalogue_labels",
        acquisition="Acquire the published label and light-curve files from the NADC record; pin exact bytes, file hashes, row grain, source-ID namespace, label hierarchy, and component lineage before constructing a cohort.",
        license_name="CC BY 4.0 (NADC LEAVES record); Gaia DR3 variability-derived components additionally carry CC BY-NC 3.0 IGO terms as displayed by Gaia@AIP",
        terms_url="https://nadc.china-vo.org/res/r100962/?lang=en",
        allowed_use="Non-commercial research, training experiments, and internal evaluation with attribution and change notices. Preserve component-level source provenance. Do not commercially redistribute Gaia-derived components under the NC terms.",
        attribution="Cite LEAVES DR1, DOI 10.12149/100962, and the contributing source catalogues where applicable; retain CC BY 4.0 attribution and CC BY-NC 3.0 IGO notice for Gaia-derived components.",
        rights_notes="The NADC record is public and lists CC BY 4.0. The Gaia DR3 variability-classifier table separately lists CC BY-NC 3.0 IGO. Both are compatible with this project's declared non-commercial research prototype when their notices and source lineage are preserved. Commercial use is not approved by this decision.",
    ),
    ValidationSource(
        source_id="ztf_dr24_source_subset",
        name="ZTF Data Release 24",
        source_type="survey_release",
        version="DR24 (2026-01-22)",
        url="https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/",
        provenance_role="raw_observations",
        acquisition=(
            "Acquire source-native DR24 light curves from the official IRSA public release. "
            "Record release, program ID, query, OIDs, schema, retrieval timestamp, and "
            "raw-payload hashes. Preserve HMJD, magnitude, uncertainty, colour coefficient, "
            "and quality flags without silent transformation."
        ),
        license_name="IRSA-hosted public data: most public datasets have no usage restrictions; DR24 includes released Public and Private Survey products",
        terms_url="https://irsa.ipac.caltech.edu/data_use_terms.html",
        allowed_use="Use the released DR24 products for non-commercial research and model development. Preserve survey-program provenance and the official ZTF acknowledgement. Do not treat raw observations as class labels.",
        attribution="Include the official ZTF acknowledgement and cite Masci et al. 2018 and the DR24 release documentation.",
        rights_notes="DR24 contains Public Survey and Private Survey products. The DR24 release notes specify that private products are included after the proprietary period; retain program ID and release eligibility in every acquisition manifest. IRSA states most public hosted data have no usage restrictions.",
    ),
    ValidationSource(
        source_id="gaia_dr4_astrometry",
        name="Gaia Data Release 4",
        source_type="astrometric_catalogue",
        version="DR4 (released 2026-12-02)",
        url="https://gea.esac.esa.int/archive/documentation/GDR4/index.html",
        provenance_role="identity_evidence",
        acquisition="Query the official ESA Gaia Archive. Pin the DR4 table, ADQL text, retrieval timestamp, returned source IDs, schema and response hashes. Use astrometric columns only for the declared identity-evidence workflow.",
        license_name="Gaia DR4 data are open and free to use with ESA/Gaia/DPAC credit; retain table-specific licence metadata",
        terms_url="https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/",
        allowed_use="Non-commercial astrometric cross-match and identity-evidence research with the required acknowledgement and citations.",
        attribution="Include the official ESA/Gaia/DPAC acknowledgement and cite the Gaia mission and Gaia DR4 release papers.",
        rights_notes="Use the official ESA archive for this workflow. Some Gaia@AIP table metadata display CC BY-NC 3.0 IGO; record table-specific terms for any AIP-hosted product. A positional match remains identity evidence, not proof of physical identity.",
    ),
    ValidationSource(
        source_id="alerce_reference",
        name="ALeRCE ZTF reference system",
        source_type="reference_system",
        version="live service; pin response manifest per run",
        url="https://tap.alerce.online/tap",
        provenance_role="reference_system",
        acquisition="Query the ALeRCE TAP service through an explicit query manifest; store query text, retrieval timestamp, response hashes, and schema metadata. Keep returned classes as reference predictions, not independent truth labels.",
        license_name="No explicit dataset licence identified in the inspected public TAP access documentation",
        terms_url="https://science.alerce.online/services/accessing-data-tap/",
        allowed_use="Reference agreement, historical reproduction, and drift monitoring only. Do not promote ALeRCE predictions to independent ground truth or redistribute bulk label exports under an assumed licence.",
        attribution="Cite the ALeRCE platform and the relevant classifier/catalogue papers when reporting reference comparisons.",
        rights_notes="Public TAP access documents the query interface, not a blanket data redistribution licence. This does not block the existing frozen v0.2.0 benchmark; its ALeRCE-derived labels remain explicitly reference labels.",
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
