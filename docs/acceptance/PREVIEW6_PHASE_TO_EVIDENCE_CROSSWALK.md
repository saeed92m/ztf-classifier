# Preview 6 — Submitted Phase-to-Evidence Crosswalk

- Worksheet: AP-02-140503
- Basis: original submitted worksheet, sections 4-1 and 4-2
- Status: **DRAFT — OWNER REVIEW REQUIRED**
- Purpose: map the submitted six-month plan to available evidence and gaps. This does not certify phase completion, actual expenditure or Park acceptance.

## Submitted schedule (preserved)

| Submitted phase | Duration | Planned budget (million IRR) | Submitted output |
|---|---:|---:|---|
| Phase 1 — Infrastructure, data and feature engineering | 2 months | 1,500 | Development environment, DR24 data access, labelled subset and feature set |
| Phase 2 — Main model (XGBoost / LightGBM) | 1 month | 1,200 | Baseline and main model with initial evaluation |
| Phase 3 — Uncertainty, anomaly and validation | 2 months | 1,600 | Calibrated confidence, abstention rule, anomaly score and transferability report |
| Phase 4 — Dashboard, documentation and commercialisation preparation | 1 month | 1,200 | Live dashboard, documentation and software-registration dossier |
| **Total** | **6 months** | **5,500** | **Prototype suitable for presentation, subject to acceptance evidence** |

These are submitted planned budgets, not verified expenses. No invoice or accounting evidence was reviewed. Section 4-2's month grid is blank; no dates, overlap or phase start/end assignments are inferred.

## Evidence mapping

| Phase | Verified evidence available | Missing evidence / deviation | Assessment |
|---|---|---|---|
| Phase 1 | CPU-first development environment; hosted Windows installer and GUI smoke; bounded live DR24 acquisition for three OIDs and 417 epochs with matching payload hashes; DR24-native feature extraction and input/output hashes; 200-OID checkpoint diagnostic from a separate revision. | Current-main Windows artifact and clean target-machine test; representative source-backed DR24 full-lightcurve sample; atomic source snapshot; broad QC accounting; independent numerical feature validation; approved labelled subset and source identity. | **PARTIAL** |
| Phase 2 | Frozen v0.2.0 benchmark configuration documents 150 objects, 15 reference classes and 42 features. | Original serialized v0.2.0 production model not found in public tag/release; no approved Preview 6 labelled cohort; no accepted XGBoost/LightGBM comparison, trained artifact or installed inference path. ALeRCE labels remain weak/reference labels. | **BLOCKED** |
| Phase 3 | Existing historical calibration, conformal and OOD components/contracts. | No accepted model-bound calibrator, evaluated uncertainty, abstention policy, separately evaluated anomaly method, model-bound SHAP or leakage-aware independent transferability report. | **BLOCKED** |
| Phase 4 | Workbench, API and batch infrastructure; hosted Windows build/install/launch/uninstall evidence; User Manual and Quick Start PDF generation. | Current-main Windows installer and clean Park-machine acceptance; GUI/API/batch parity for a validated model; scientific prediction/anomaly/explanation reports; API/developer/support documents; distribution terms, signing and commercialization/permit evidence. | **PARTIAL** |

## Acceptance and accounting controls

1. This crosswalk supports WKS-14; it does not replace WKS-01–WKS-15.
2. The original worksheet remains unchanged. This table is an internal evidence map.
3. A passing build is not scientific model validation.
4. ALeRCE labels are not independent astrophysical ground truth.
5. Do not train on an unapproved cohort or change the frozen v0.2.0 baseline silently.
6. Do not claim actual expenditure, phase completion dates or funding commitments without accounting/contract evidence.
7. The current six-month plan remains the submitted 2+1+2+1 schedule. The blank month grid must stay blank unless the Project Owner supplies actual dates.

## Owner review required

Review the reported evidence, deviations, planned-versus-actual budget distinction and the missing documentation. Park acceptance remains a separate decision.
