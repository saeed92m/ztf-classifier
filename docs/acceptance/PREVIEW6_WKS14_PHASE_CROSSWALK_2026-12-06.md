# Preview 6 — WKS-14 phase-to-evidence crosswalk

- Date: 2026-12-06
- Controlling source: Park acceptance worksheet AP-02-140503
- Original source file: 261007-091750-354.docx
- Original file SHA-256: 91fe556e2fcc97175f155180cc182d1917c3b4be13c37981167b2d4feb24294f
- Original file size: 135,689 bytes
- Source pages used: 7–8
- Status: DOCUMENTARY CROSSWALK CREATED; OWNER REVIEW AND PHASE OUTPUTS INCOMPLETE

## 1. Preservation rule

The original submitted worksheet remains unchanged. This document records its phase names, durations, budgets and planned outputs. It maps current evidence and gaps to those entries.

The month-by-month grid on page 8 has no phase start or end assignments. This crosswalk does not assign months, dates, overlaps or a replacement internal schedule.

The amounts below are copied from the worksheet. They are not actual expenditure or a revised budget.

## 2. Original four-phase plan

| Worksheet phase | Original duration | Original budget | Planned output copied from the worksheet |
|---|---:|---:|---|
| Phase 1 — Infrastructure, data and feature engineering | 2 months | 1,500 million Rials | Development environment; access to DR24 data; labelled subset; feature set |
| Phase 2 — Main model (XGBoost / LightGBM) | 1 month | 1,200 million Rials | Baseline and main model with initial evaluation |
| Phase 3 — Uncertainty, anomaly and validation | 2 months | 1,600 million Rials | Calibrated confidence, abstention rule, anomaly score and transferability |
| Phase 4 — Dashboard, documentation and commercialization preparation | 1 month | 1,200 million Rials | Live dashboard, documentation and software-registration file |
| **Total** | **6 months** | **5,500 million Rials** | |

The four phase budgets sum to the worksheet total: 1,500 + 1,200 + 1,600 + 1,200 = 5,500 million Rials.

## 3. Evidence and deviation crosswalk

### Phase 1 — Infrastructure, data and feature engineering

**Worksheet output:** development environment, DR24 access, labelled subset and feature set.

**Verified or recorded evidence**
- Public DR24 HATS ingestion and bounded source retrieval code exist.
- The previous 200-OID retrieval run returned 200/200 OIDs and completed 20/20 batches. Its QC artifact was inspected.
- ALeRCE Zenodo v1 archive acquisition and structural audit are recorded in the source audit artifact from workflow run 47588130753.
- The ALeRCE labelled table contains 123,496 rows and 15 classes.
- A source-ID audit found 5,699 namespaced external source-ID pairs that map to multiple ALeRCE OIDs.
- PR #384 adds exact numeric identifier checks against the Oh2015 source table and Gaia DR2 TAP. These checks are not yet accepted evidence.
- PR #385 adds a versioned DR24 sampler v3 and tests for partition-order invariance and exact integer handling.

**Current disposition:** PARTIAL.

**Outstanding evidence**
- Complete source-native identifier checks and inspect their result artifact.
- Establish a defensible source-group and ambiguity policy.
- Complete same-commit repeatability tests for DR24 sampler v3.
- Complete real-data QC and feature numerical reference tests.
- Approve a labelled cohort before model training.

### Phase 2 — Main model (XGBoost / LightGBM)

**Worksheet output:** baseline and main model with initial evaluation.

**Current disposition:** BLOCKED.

No XGBoost/LightGBM comparison on an approved Preview 6 cohort is accepted. Exploratory model results do not satisfy this phase. Training must wait until WKS-02 cohort, taxonomy and source-group decisions are approved.

### Phase 3 — Uncertainty, anomaly and validation

**Worksheet output:** calibrated confidence, abstention rule, anomaly score and transferability.

**Current disposition:** NOT COMPLETE.

No end-to-end DR24 model evidence currently supports these outputs. Calibration, uncertainty, abstention, scientific anomaly detection, SHAP and independent leakage-aware evaluation require separate methods and evidence. An OOD score is not a substitute for a scientific anomaly score.

### Phase 4 — Dashboard, documentation and commercialization preparation

**Worksheet output:** live dashboard, documentation and software-registration file.

**Current disposition:** PARTIAL.

Preview 5.5 and Preview 6 development infrastructure exist. The installed application has not yet demonstrated the complete accepted DR24-to-model workflow. API/batch parity, reports/exports, clean target-Windows acceptance and software-registration preparation remain incomplete.

## 4. Schedule interpretation

The worksheet states a total duration of six months. Its month grid does not identify when each phase starts or ends. Therefore:
- No calendar dates are inferred.
- No phase overlap is inferred.
- No elapsed-duration or schedule-completion percentage is reported.
- Actual completion dates must be recorded only when supported by project evidence and owner confirmation.

## 5. Acceptance disposition

WKS-14 is a documentary requirement. This crosswalk records the original plan and current evidence. It does not mean that any of the four phases is complete.

**WKS-14 status:** PARTIAL — crosswalk created; owner review and complete phase-output evidence remain outstanding.

**Preview 6 status:** NO-GO until every applicable WKS-01 through WKS-15 acceptance item has reviewed, exact-release evidence.

## 6. Source traceability

The source worksheet is preserved unchanged in the project records. Its SHA-256 and byte size are recorded at the top of this document. This public repository document does not reproduce personal contact details from the submitted form.

Relevant evidence locations:
- Full worksheet acceptance target: docs/acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md
- Current Phase Alpha source-ID audit continuation: https://github.com/saeed92m/ztf-classifier/pull/384
- Current Phase Alpha DR24 sampler v3 continuation: https://github.com/saeed92m/ztf-classifier/pull/385
