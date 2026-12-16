# Preview 6 — Submitted Phase-to-Evidence Crosswalk

- Worksheet: AP-02-140503
- Basis: the original submitted worksheet, section 4-1 and section 4-2
- Status: **DRAFT — OWNER REVIEW REQUIRED**
- Purpose: map each submitted phase to verified project evidence and recorded gaps. This document does not certify phase completion, actual expenditure, or Park acceptance.

## Source schedule (preserved)

| Submitted phase | Duration | Planned budget (million IRR) | Submitted output |
|---|---:|---:|---|
| Phase 1 — Infrastructure, data and feature engineering | 2 months | 1,500 | Development environment, DR24 data access, labelled subset and feature set |
| Phase 2 — Main model (XGBoost / LightGBM) | 1 month | 1,200 | Baseline and main model with initial evaluation |
| Phase 3 — Uncertainty, anomaly and validation | 2 months | 1,600 | Calibrated confidence, abstention rule, anomaly score and transferability report |
| Phase 4 — Dashboard, documentation and commercialisation preparation | 1 month | 1,200 | Live dashboard, documentation and software-registration dossier |
| **Total** | **6 months** | **5,500** | **Prototype suitable for presentation, subject to acceptance evidence** |

The amounts above are the submitted planned budget. They are not verified actual expenditure. No payment, invoice, or accounting evidence was reviewed for this crosswalk.

Section 4-2 contains a blank month-by-month grid. This crosswalk does not assign start/end months, overlap, or phase dates.

## Evidence and deviation mapping

| Phase | Verified evidence available | Missing evidence / deviation | Current assessment |
|---|---|---|---|
| Phase 1 | Windows runtime and desktop environment checks passed. Same-main-commit bounded DR24 smoke retrieved 3 pinned OIDs and 417 epochs; payload hashes matched. A separate bounded acquisition restored 20/20 checkpoints for 200 OIDs and 21,365 epoch rows. DR24-native feature extraction ran for 3 OIDs and recorded input/output hashes. | The 200-OID acquisition is a bounded diagnostic, not full installed-product ingestion. The live snapshot is not atomic across batch reads. No rights-approved, identity-adjudicated labelled subset is approved. The feature extractor has not passed broad independent numerical reference validation. | **PARTIAL** |
| Phase 2 | The frozen v0.2.0 benchmark configuration and feature schema are documented. The historical benchmark has 150 objects, 15 ALeRCE reference classes and 42 features. | The serialized production XGBoost model is not present in the inspected public v0.2.0 tag/release. No approved Preview 6 labelled cohort exists. No reproducible XGBoost/LightGBM comparison and no accepted installed inference workflow are evidenced. Do not silently retrain or substitute model weights. | **BLOCKED** |
| Phase 3 | Existing historical calibration components and validation contracts are present in the repository. | They do not establish calibration for an accepted Preview 6 model. No accepted calibration artifact, evaluated abstention policy, distinct anomaly method, model-bound SHAP evidence, or independent leakage-aware transferability report is available. Source-backed scientific validation jobs were skipped in the latest PR run. | **BLOCKED** |
| Phase 4 | Workbench, API and batch infrastructure exist. The hosted Windows build passed frozen self-test, WebView2 GUI smoke, installer build, silent install/launch/uninstall and user-data preservation. User Manual and Quick Start PDFs were generated. | The latest PR Windows run did not upload an artifact because upload is skipped for pull-request events. The available main-commit installer is unsigned and predates the revised Park brief. Clean target-machine acceptance, complete scientific end-to-end workflow, full API/developer documentation, rights/licensing decisions and software-registration evidence remain open. | **PARTIAL** |

## Acceptance and accounting controls

1. These assessments map to the Preview 6 worksheet ledger. They do not replace WKS-01–WKS-15.
2. Engineering build success does not prove scientific model validity.
3. ALeRCE labels remain reference/weak labels, not independent astrophysical ground truth.
4. No model training may use an unapproved or rights-unclear cohort.
5. The v0.2.0 scientific baseline must remain unchanged unless a separately versioned and validated change is approved.
6. No actual expenditure or phase completion date is asserted without accounting records and dated evidence.
7. The original submitted worksheet remains unchanged. Any scope exception requires the recorded owner decision and Park acceptance where applicable.

## Review required

The Project Owner should review the evidence mapping, the reported deviations, and the distinction between planned budget and actual expenditure. Park acceptance remains a separate decision by the Park.
