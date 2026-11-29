"""Versioned, fail-closed status for Park acceptance worksheet AP-02-140503."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

PARK_WORKSHEET_STATUS: dict[str, Any] = {
    "schema_version": "1.0",
    "source_document": "AP-02-140503",
    "snapshot_date": "2026-11-29",
    "overall_status": "BLOCKED",
    "release_decision": "NO_GO",
    "status_policy": (
        "A claim is PASS only after its complete acceptance evidence is available. "
        "Partial implementation, synthetic tests and green CI do not establish acceptance."
    ),
    "claims": [
        {
            "claim_id": "WKS-01",
            "title": "Public ZTF DR24 light-curve ingestion",
            "source_sections": ["2-4", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "Bounded raw DR24 retrieval and pinned-OID smoke tests exist on earlier "
                "candidate heads. The current exact-head live smoke is NOT RUN. No labelled "
                "cohort is connected to the DR24 records."
            ),
            "next_action": (
                "Run the authorized source smoke on the release candidate and preserve "
                "query, payload hashes, missing-ID states and source identity."
            ),
        },
        {
            "claim_id": "WKS-02",
            "title": "Traceable data management and labelled public data",
            "source_sections": ["2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "The 150-object DR24 sample contains metadata only. ALeRCE outputs are "
                "reference-system predictions, not independent ground truth. A labelled "
                "DR24 cohort and source-to-object association are not available."
            ),
            "next_action": (
                "Obtain an approved labelled cohort. Pin its source, taxonomy, object IDs, "
                "association method, ambiguous/unmatched records, splits and hashes."
            ),
        },
        {
            "claim_id": "WKS-03",
            "title": "Preprocessing and quality control for irregular light curves",
            "source_sections": ["2-6", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "The strict_clean and likely_usable policies have unit, API and browser "
                "coverage. They remain experimental. The production time, photometry, QC "
                "and exclusion contracts are not approved."
            ),
            "next_action": (
                "Define and approve time/photometry semantics, QC thresholds, missingness "
                "rules and a retained exclusion/failure ledger."
            ),
        },
        {
            "claim_id": "WKS-04",
            "title": "Scientific feature engineering",
            "source_sections": ["2-6", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "An experimental 56-slot DR24-native schema exists. Synthetic numerical "
                "tests pass, but independent astronomical reference validation is pending. "
                "This schema is not the frozen 42-feature v0.2 contract."
            ),
            "next_action": (
                "Freeze a versioned feature contract and validate every feature against "
                "independent numerical references and source-backed light curves."
            ),
        },
        {
            "claim_id": "WKS-05",
            "title": "XGBoost and LightGBM classification and initial evaluation",
            "source_sections": ["2-6", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "No validated DR24-trained classifier or comparative XGBoost/LightGBM "
                "evaluation is available. The original production baseline artifact has "
                "not been authenticated or recovered."
            ),
            "next_action": (
                "Authenticate the historical baseline or define a separately versioned "
                "model. Train and evaluate it on a pinned labelled cohort with object-level "
                "and time-aware splits."
            ),
        },
        {
            "claim_id": "WKS-06",
            "title": "Calibrated confidence and uncertainty",
            "source_sections": ["2-4", "2-6", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "Calibration components exist in the v0.2 software contracts. No accepted "
                "DR24 model, held-out calibration set or DR24 calibration metrics exist."
            ),
            "next_action": (
                "Fit calibration only on a separate eligible calibration split. Record "
                "reliability plots, calibration metrics and model/data hashes."
            ),
        },
        {
            "claim_id": "WKS-07",
            "title": "Abstention when evidence is insufficient",
            "source_sections": ["2-4", "2-6", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "No operational DR24 abstention rule or measured coverage-risk trade-off "
                "has passed end-to-end validation."
            ),
            "next_action": (
                "Define a versioned abstention policy and evaluate risk versus coverage "
                "on held-out and out-of-domain cases."
            ),
        },
        {
            "claim_id": "WKS-08",
            "title": "Scientific anomaly detection",
            "source_sections": ["2-4", "2-6", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "Scientific anomaly evidence remains not_evaluated. Classifier confidence "
                "and OOD scores are not substitutes for a distinct anomaly method."
            ),
            "next_action": (
                "Implement a separate anomaly method and validate it against a declared "
                "anomaly evaluation design."
            ),
        },
        {
            "claim_id": "WKS-09",
            "title": "Explainability, including SHAP evaluation",
            "source_sections": ["2-6", "2-7", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "No reproducible SHAP evidence tied to an accepted model and its exact "
                "input population is available."
            ),
            "next_action": (
                "Generate per-object and cohort SHAP outputs for the accepted model. Add "
                "sanity, stability and limitation checks."
            ),
        },
        {
            "claim_id": "WKS-10",
            "title": "Independent, leakage-aware scientific evaluation",
            "source_sections": ["2-6", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "No source-backed independent or temporal evaluation report with "
                "object-level split isolation, class-wise metrics and complete provenance "
                "is available."
            ),
            "next_action": (
                "Predeclare physical-source identity splits. Evaluate on independent data "
                "and publish metrics, leakage checks and limitations."
            ),
        },
        {
            "claim_id": "WKS-11",
            "title": "Installable application and analytical dashboard",
            "source_sections": ["2-5", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "The Founder reports that Preview 6 installed and the initial experience "
                "was good. Hosted Windows install/launch/uninstall checks passed. The "
                "dashboard does not yet execute the accepted scientific workflow, and "
                "clean-machine acceptance is pending."
            ),
            "next_action": (
                "Run the complete accepted workflow on a clean Windows system, including "
                "restart, update/uninstall, data preservation and visible failure states."
            ),
        },
        {
            "claim_id": "WKS-12",
            "title": "API and batch processing",
            "source_sections": ["2-5", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "Raw multi-OID retrieval and an experimental single-OID feature endpoint "
                "exist. A validated DR24 batch-to-model path is not available."
            ),
            "next_action": (
                "Connect API and batch execution to the same validated feature/model "
                "pipeline. Verify deterministic outputs, provenance and error contracts."
            ),
        },
        {
            "claim_id": "WKS-13",
            "title": "Scientific reports and exports",
            "source_sections": ["2-5", "2-10"],
            "status": "BLOCKED",
            "evidence_summary": (
                "Raw JSON/QC export and report infrastructure exist. Reports do not yet "
                "contain accepted model, uncertainty, anomaly and explainability outputs."
            ),
            "next_action": (
                "Generate reproducible reports and exports from persisted accepted results, "
                "including model/data provenance and limitations."
            ),
        },
        {
            "claim_id": "WKS-14",
            "title": "Completion of the four delivery phases",
            "source_sections": ["4-1"],
            "status": "BLOCKED",
            "evidence_summary": (
                "The four phases and their durations are defined in the worksheet. Their "
                "required outputs do not have complete acceptance evidence."
            ),
            "next_action": (
                "Close each phase only when its required artifacts and acceptance evidence "
                "are recorded."
            ),
        },
        {
            "claim_id": "WKS-15",
            "title": "Documentation and commercialization preparation",
            "source_sections": ["4-1"],
            "status": "BLOCKED",
            "evidence_summary": (
                "Preview 6 Quick Start and User Manual documents exist. Written Park "
                "evaluation/distribution terms and complete software-registration "
                "preparation remain outstanding."
            ),
            "next_action": (
                "Complete user/developer documentation, limitations, reproducibility "
                "records, written distribution terms and software-registration preparation."
            ),
        },
    ],
    "phases": [
        {
            "phase_id": "PHASE-1",
            "title": "Infrastructure, data and feature engineering",
            "status": "BLOCKED",
            "evidence_summary": (
                "DR24 metadata access and experimental features exist. A labelled cohort, "
                "production QC contract and accepted feature set are missing."
            ),
            "next_action": (
                "Deliver a traceable labelled cohort, approved preprocessing/QC and "
                "independently validated features."
            ),
        },
        {
            "phase_id": "PHASE-2",
            "title": "Main XGBoost/LightGBM model",
            "status": "BLOCKED",
            "evidence_summary": (
                "No accepted training cohort, authenticated baseline reproduction or "
                "comparative model evaluation is available."
            ),
            "next_action": (
                "Produce separately versioned model artifacts, split manifests and "
                "reproducible evaluation reports."
            ),
        },
        {
            "phase_id": "PHASE-3",
            "title": "Uncertainty, anomaly and scientific validation",
            "status": "BLOCKED",
            "evidence_summary": (
                "Calibration, abstention, distinct anomaly detection, SHAP and independent "
                "transfer evaluation are not accepted end-to-end."
            ),
            "next_action": (
                "Complete held-out calibration, risk-coverage, anomaly evaluation, SHAP "
                "checks and independent temporal/external validation."
            ),
        },
        {
            "phase_id": "PHASE-4",
            "title": "Dashboard, documentation and commercialization preparation",
            "status": "BLOCKED",
            "evidence_summary": (
                "Preview 6 is installable, but it does not run the accepted scientific "
                "workflow. Clean Windows acceptance and written distribution terms remain."
            ),
            "next_action": (
                "Integrate validated outputs into the desktop/API/batch/report workflow "
                "and complete handoff and Park acceptance."
            ),
        },
    ],
}


def get_park_acceptance_status() -> dict[str, Any]:
    """Return a copy of the current worksheet acceptance status snapshot."""
    return deepcopy(PARK_WORKSHEET_STATUS)
