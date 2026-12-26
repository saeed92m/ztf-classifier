# Preview 6 — WKS-14 submitted phase-to-evidence crosswalk

- Date: 2026-12-06
- Controlling source: submitted Park worksheet `AP-02-140503`, file `261007-091750-354.docx`
- Worksheet item: WKS-14
- Status: **PARTIAL — documentary crosswalk drafted; owner review remains open**
- Scope: documentary mapping only. This file does not create a replacement project schedule.

## 1. Source preservation and schedule limitation

The submitted worksheet remains the controlling source. Do not edit or replace it.

The worksheet records four implementation phases with a total duration of six months and a total budget of 5,500 million Rials. Its month-by-month grid has 12 columns, but the four phase rows contain no month assignments. The grid does not state whether phases overlap or whether one phase must finish before the next begins.

Therefore:
- preserve the blank month grid;
- do not infer start or end months;
- do not assign calendar dates or phase overlaps;
- use only the phase names, durations, budgets and outputs written in the submitted phase table.

The four submitted worksheet phases are not the same as the project's internal scientific stage name, Phase Alpha.

## 2. Submitted phase register

| Submitted phase | Worksheet duration | Worksheet budget | Stated worksheet output |
|---|---:|---:|---|
| Phase 1 — Infrastructure, data and feature engineering | 2 months | 1,500 million Rials | Development environment; DR24 data access; labelled subset; feature set |
| Phase 2 — Main model (XGBoost / LightGBM) | 1 month | 1,200 million Rials | Baseline and main model with initial evaluation |
| Phase 3 — Uncertainty, anomaly and validation | 2 months | 1,600 million Rials | Calibrated confidence; abstention rule; anomaly score; transferability report |
| Phase 4 — Dashboard, documentation and commercialization preparation | 1 month | 1,200 million Rials | Live dashboard; documentation; software-registration package |
| **Total** | **6 months** | **5,500 million Rials** | **As stated in the submitted worksheet** |

## 3. Evidence and deviation mapping

### Submitted Phase 1 — Infrastructure, data and feature engineering

**Evidence available**
- The repository contains a versioned application and documented data workflows. The published v1.0.1 baseline remains immutable.
- PR #376 records a source-backed DR24 diagnostic retrieval: 129/129 OIDs, 13/13 batches and 52,347 raw epoch rows.
- PR #376 includes a separate experimental 56-slot DR24 feature schema. An independent audit compared 5,522 basic/cadence values across 251 eligible OID-policy rows and found zero mismatches. An independent periodogram comparison covered 18 OID-policy runs and found zero mismatches in five checked fields.
- The DR24 feature pilot is filter-specific and has approximately 52.8% null values. Its 129 OIDs map to 41 catalogue source IDs. No physical-source grouping or approved model cohort has been established.
- The ALeRCE source audit is structurally informative, but its source identity and identifier-fidelity review remains open. Training approval remains NOT_GRANTED.

**Deviation and current status**
- DR24 access and diagnostic feature extraction have evidence.
- The worksheet's accepted labelled subset is not yet demonstrated. A training-ready cohort, source identity adjudication, inclusion/exclusion ledger and leakage-safe group split remain incomplete.
- Phase 1 output is therefore **PARTIAL**, not complete.

### Submitted Phase 2 — Main model (XGBoost / LightGBM)

**Evidence available**
- The frozen v0.2.0 benchmark and model are historical baseline assets. They are not a replacement for a Preview 6 model trained on the accepted Preview 6 cohort.
- An experimental seven-class model comparison exists in a separate research PR. Its dataset and taxonomy do not establish the worksheet's full Preview 6 model claim.
- No accepted labelled Preview 6 cohort or source-group split is available.

**Deviation and current status**
- No Preview 6 XGBoost/LightGBM model has been accepted.
- No training run has been approved on the current diagnostic DR24 pilot.
- Phase 2 is **BLOCKED** pending WKS-02 approval and the WKS-05 training/evaluation evidence.

### Submitted Phase 3 — Uncertainty, anomaly and validation

**Evidence available**
- Experimental calibration, conformal coverage, OOD and SHAP investigations exist in research records. They do not constitute acceptance evidence for the installed Preview 6 workflow.
- No validated Preview 6 calibration artifact, approved abstention policy, separately accepted anomaly method or independent transferability report has been demonstrated.
- The independent feature checks described above validate only the explicitly tested outputs. They do not validate model performance or the uncertainty/anomaly claims.

**Deviation and current status**
- The worksheet outputs for calibrated confidence, abstention, anomaly score and transferability are not accepted.
- Phase 3 is **BLOCKED / NOT VERIFIED** against the worksheet outputs.

### Submitted Phase 4 — Dashboard, documentation and commercialization preparation

**Evidence available**
- Preview 5.5 is the latest published desktop pre-release. Preview 6 remains under development.
- The repository contains existing user and developer documentation. The full Preview 6 installed-app workflow, API/batch parity, traceable reports and exports, and clean-machine demonstration have not all passed acceptance.
- A Windows desktop runtime/install/uninstall smoke workflow is running on the current WKS-02 branch. Its result is not yet available at the time of this crosswalk.
- The worksheet requires documentation and a software-registration package. A complete Preview 6 package and a reviewed commercialization/licensing record have not been accepted.

**Deviation and current status**
- Some application and documentation assets exist, but the Preview 6 acceptance demonstration and complete delivery evidence are missing.
- Phase 4 is **PARTIAL / NOT VERIFIED**.

## 4. WKS-14 conclusion

WKS-14 is documentary-only. This crosswalk records the exact four submitted phases, their durations, budgets and outputs. It maps current evidence and deviations without assigning months or changing the submitted worksheet.

**Current WKS-14 status: PARTIAL.** The documentary crosswalk is drafted. Owner review remains open. The status does not imply completion of the four submitted phases or acceptance of Preview 6.

## 5. Traceability references

- [Official Preview 6 full worksheet acceptance target](PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md)
- [PR #376 — DR24 native feature diagnostic and independent numerical audit](https://github.com/saeed92m/ztf-classifier/pull/376)
- [PR #363 — ALeRCE source and WKS-02 evidence audit](https://github.com/saeed92m/ztf-classifier/pull/363)
- [PR #380 — DR24 spatial-sample repeatability investigation](https://github.com/saeed92m/ztf-classifier/pull/380)
- [Phase Alpha claim/evidence matrix](../scientific/PHASE_ALPHA_CLAIM_EVIDENCE_MATRIX.md)
