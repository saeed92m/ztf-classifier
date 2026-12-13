## Owner scope lock — 2026-12-13

Preview 6 acceptance is controlled only by AP-02-140503 and its internal WKS-01–WKS-15 mapping. CPVS catalogue-membership reconstruction is not a Preview 6 WKS claim or product-release gate. Its separate scientific root-cause investigation remains active under [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170); root cause is NOT_PROVEN. Keep CPVS out of the DR24 product path, training cohort, and production selector until source-backed evidence supports a decision. The submitted 10-page worksheet remains unchanged. Preserve the v0.2.0 baseline, published Preview 5 and the Preview 5.5 release artifact. The unreleased Preview 6 branch removes only the retired dashboard panel under this explicit Owner directive; no broader UI/UX redesign is included. See [the binding scope record](acceptance/PREVIEW6_OWNER_SCOPE_LOCK_2026-12-13.md).

# ZTF Classifier — Handbook v3.2

**Revision date:** 2026-12-13  
**Status:** Current operational handbook  
**Repository:** https://github.com/saeed92m/ztf-classifier

## 1. Authority and scope

This handbook records the current verified project state and operating rules. GitHub is the source of truth for code, commits, workflows and release artifacts. Notion is the project knowledge base for governance, decisions, review sessions and the complete documentation index.

The active delivery objective is the Founder-approved Windows-installable prototype for the Science & Technology Park, accepted only against worksheet AP-02-140503 (internal WKS-01–WKS-15). The scope freeze dated 2026-11-24 remains active until the prototype is tested and presented to the Park and the result is recorded.

Every active task must map to one or more worksheet claims WKS-01–WKS-15 in Issue #158 and the current owner scope lock. A useful long-term idea is not, by itself, permission to start work.

## 2. Current verified state

Snapshot reviewed: main at `57802a32b3390d39984fd112013b6ef8b0e63fbf`. The current detailed claim-by-claim status is in [the 2026-12-13 execution ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-13.md).

| Area | Current status | Evidence and limits |
|---|---|---|
| Python package | v1.0.1 published | Package release only; it does not prove Preview 6 acceptance |
| Desktop release | Preview 5 remains the latest public desktop pre-release | Preview 5.5 is the owner-accepted UI/UX baseline, not a public release |
| Scientific baseline | v0.2.0 frozen | 150 objects, 15 ALeRCE reference classes, 42 features, historical cutoff 59447.224132; preserve all contracts |
| Preview 6 | NO-GO; not released | Acceptance is controlled only by AP-02-140503, internally mapped to WKS-01–WKS-15 |
| WKS-01 | PARTIAL | PR #402 validated the deterministic sample definition; its live DR24 retrieval job was skipped. Separate run [48894577747](https://github.com/saeed92m/ztf-classifier/actions/runs/48894577747) returned 200/200 OIDs and 21,365 epochs on a different commit; see the [artifact audit](scientific/evidence/DR24_200_OID_FULL_LIGHTCURVE_QC_ARTIFACT_AUDIT_2026-12-13.md). |
| WKS-02 | BLOCKED | No approved, pinned, rights-reviewed labelled cohort with complete provenance and leakage-safe splits |
| WKS-03/WKS-04 | PARTIAL | A separate 200-OID diagnostic QC run covered 21,365 rows; it found no structural mismatches or invalid photometry, but performed no filtering and used a different commit. PR #408 improves provenance separation; PR #409 records unresolved cross-runtime numerical differences. See the [artifact audit](scientific/evidence/DR24_200_OID_FULL_LIGHTCURVE_QC_ARTIFACT_AUDIT_2026-12-13.md). |
| WKS-05 | BLOCKED | No accepted DR24-trained XGBoost/LightGBM comparison on an approved cohort |
| WKS-06–WKS-10 | NOT VERIFIED | Calibration, abstention, distinct anomaly detection, SHAP and independent evaluation are not demonstrated end to end |
| WKS-11 | PARTIAL | PR #406 passed hosted Windows build and install/launch/uninstall smoke; publication was skipped and owner clean-machine acceptance is not recorded |
| WKS-12/WKS-13 | PARTIAL | API, batch, report and export components exist; parity with the accepted scientific workflow is not evidenced |
| WKS-14 | DOCUMENTARY — INCOMPLETE | The four worksheet phases and submitted durations need evidence mapping; do not invent dates for the blank month grid |
| WKS-15 | PARTIAL | Documentation exists; rights, limited Park evaluation terms and commercialization/handover evidence remain incomplete |

### Exact current engineering evidence

- [PR #402](https://github.com/saeed92m/ztf-classifier/pull/402): CI, deterministic sample-definition validation, Scientific Validation, CodeQL, Product Scope and UI Contract passed. In [run 48974341079](https://github.com/saeed92m/ztf-classifier/actions/runs/48974341079), the live sample-build and DR24-retrieval job was SKIPPED.
- [PR #406](https://github.com/saeed92m/ztf-classifier/pull/406): CI, Scientific Validation, CodeQL, Product Scope and Windows build passed. Hosted install/launch/uninstall smoke passed. Artifact ID 16631892922 has SHA-256 `6b29b80e0013a07e850c7f1b356caeaf948369c2fe0b0a813433e68b52a8492e`; the publication job was SKIPPED.
- [PR #408](https://github.com/saeed92m/ztf-classifier/pull/408): all recorded checks passed; raw acquisition and feature-QC provenance are separated. PR remains Draft and unmerged.
- [PR #409](https://github.com/saeed92m/ztf-classifier/pull/409): CI, Scientific Validation, CodeQL and Product Scope passed. The cross-runtime numerical difference is documented; its root cause remains unknown. PR remains Draft and unmerged.
- [PR #410](https://github.com/saeed92m/ztf-classifier/pull/410): owner scope and documentation synchronization remains Draft and unmerged. Recheck all latest-head workflows before treating it as complete.
- [PRs #388 and #389](https://github.com/saeed92m/ztf-classifier/pulls): WKS-02 source identity/provenance and rights work remains Draft.

A successful hosted build is not clean-machine owner acceptance. A skipped source-backed job is NOT RUN / NOT VERIFIED, never PASS. No listed PR has changed main.



## 3. Frozen scientific baseline

The following baseline is protected:

- Baseline release: v0.2.0.
- Benchmark: 150 objects, 15 classes, 10 objects per class.
- Label source: ALeRCE reference labels; not independent astrophysical ground truth.
- Feature schema: 42 features, frozen order and semantics.
- Model identity: `baseline_v0.2`.
- Historical cutoff: 59447.224132.
- Existing artifact and provenance contracts remain unchanged.

Never modify the baseline, taxonomy, class order, feature semantics, model configuration or acceptance thresholds to make a test pass. A new model must have a new identity, data lineage, feature schema and evaluation protocol.

The original schema-1.0 production artifact is not currently authenticated. Recovery is deferred until after Preview 6 under closed Issue #282. It is not a separate worksheet acceptance gate. A schema-1.1 lab-smoke artifact is not a substitute.

## 4. Data and scientific evidence rules

1. Preserve source-native values and metadata.
2. Keep survey object identifiers separate from astrophysical source identity.
3. Preserve confirmed, ambiguous and unmatched association states.
4. Do not silently combine filters, fields, quadrants or different surveys.
5. Keep raw observations, normalized observations, features, predictions and scientific conclusions as distinct records.
6. Treat ALeRCE output as a reference-system result, not independent ground truth.
7. The current DR24 Objects Table probe is metadata-only. It is not a labelled light-curve cohort.
8. The DR24-native feature endpoint is experimental and does not produce a validated classification.
9. Do not treat OOD as scientific anomaly evidence.
10. A successful CI workflow does not establish scientific validation when source-backed jobs are skipped.

Every scientific result must identify source, version, query or object selection, input hash, transformation, feature schema, model identity, software commit, execution parameters and validation status.

## 5. Park acceptance gates

The unchanged worksheet AP-02-140503 is the only acceptance source. WKS-01–WKS-15 are internal traceability aliases; they are not additional requirements or numeric thresholds.

| ID | Worksheet claim | Acceptance evidence |
|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | Real source-backed retrieval, native identifiers, source/query/version metadata, hashes and explicit missing/empty/failure states |
| WKS-02 | Traceable data management and labelled public data | Pinned public source, rights, taxonomy, label provenance, source identity, processing/exclusion records and leakage-safe splits |
| WKS-03 | Preprocessing and quality control | Versioned time/photometry semantics, QC policy, missingness/exclusion ledger and tests |
| WKS-04 | Scientific feature engineering | Versioned schema, reproducible extraction, numerical validation and provenance |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | Trained model, source-group-aware splits, class metrics, comparison and model/data/feature manifests |
| WKS-06 | Calibrated confidence and uncertainty | Calibration on a separate split, reliability metrics and versioned uncertainty output |
| WKS-07 | Abstention | Explicit abstention rule and measured coverage/risk trade-off |
| WKS-08 | Anomaly detection | Distinct anomaly method and declared evaluation; OOD is not a substitute |
| WKS-09 | Explainability / SHAP | Reproducible explanations on the accepted model and data, with stability checks and limitations |
| WKS-10 | Independent scientific evaluation | Independent data, object/source leakage controls, class-wise metrics and provenance |
| WKS-11 | Installable application and dashboard | Windows installation and actual execution of the accepted workflow, with user-visible failure states |
| WKS-12 | API and batch processing | Same validated pipeline, deterministic outputs and provenance across API and batch paths |
| WKS-13 | Reports and exports | Reproducible reports and machine-readable outputs from persisted analysis results |
| WKS-14 | Four phases and six-month delivery plan | Documentary mapping of the four submitted phases, durations, budgets, outputs and actual deviations |
| WKS-15 | Documentation and commercialization preparation | User/developer documents, limitations, reproducibility, packaging and preparation status |

WKS-01–WKS-13 and WKS-15 require working product behavior and inspectable evidence tied to the exact release commit. WKS-14 is documentary only. Do not invent dates or fill the blank month grid.

The worksheet's four phases are:
1. Infrastructure, data and feature engineering.
2. Core XGBoost / LightGBM model.
3. Uncertainty, anomaly and scientific validation.
4. Dashboard, documentation and commercialization preparation.

The six-month duration is the applicant's submitted estimate. It is not evidence of elapsed time, completed outputs or Park approval. Sample sizes used in engineering tests are test design only; they do not create an additional acceptance threshold.

See the [current WKS evidence ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-13.md) for verified status and evidence.


## 6. Current blockers

- WKS-01: the exact-head source-backed DR24 retrieval and checkpoint/restore evidence is not complete.
- WKS-02: no approved labelled cohort with pinned source revision, rights, label provenance, source identity and leakage-safe splits.
- WKS-03/WKS-04: production QC and numerical feature semantics are not approved. Cross-runtime feature-output differences remain unexplained; do not change algorithms or tolerances without a reproducible cause.
- WKS-05: no accepted DR24-trained XGBoost/LightGBM comparison on an approved cohort.
- WKS-06–WKS-10: calibration, abstention, distinct anomaly detection, SHAP and independent leakage-aware evaluation are not verified for the Park cohort.
- WKS-11–WKS-13: the same accepted scientific workflow is not yet proven end to end through the installed desktop application, API, batch, reports and exports.
- WKS-14: the four-phase documentary crosswalk is incomplete.
- WKS-15: limited Park evaluation terms, third-party rights review and complete handover/commercialization evidence remain open under Issue #293.
- Preview 6 remains NO-GO until all applicable worksheet claims pass with exact-release evidence and the clean Windows owner test is recorded.

Original v0.2.0 artifact recovery is deferred post-Preview 6 under closed Issue #282. It is not a current acceptance blocker. Preserve the v0.2.0 baseline unchanged.


### Workbench UX regression checklist

A prior screenshot audit identified areas that must be re-tested on the latest Preview 6 candidate before they are reported as current defects:

- Workspace state and create/open guidance are explicit before retrieval.
- Network, HTTP, timeout, empty-result, invalid-schema and source failures have distinct messages.
- Raw JSON download remains disabled until a successful retrieval exists.
- Raw acquisition export is separate from the scientific analysis report.
- Provenance records successful and failed retrieval attempts.
- The quick guide explains workspace setup and states that diagnostic QC, feature output, classification, OOD and physical-source identity are different concepts.
- Settings expose app/backend versions, data and workspace paths, database state, connectivity, cache and diagnostic logs.
- Uninstall behavior for user data and workspaces is documented.
- The supplied Software.jpeg reference shows v1.1.0 and DEMO rows. Treat it as a visual reference only until tied to a verified build and runtime logs. The displayed version must match the installed build; synthetic rows and metrics must be marked; inference and health states must reflect actual runs and probes.

These are regression checks from historical screenshots. Do not mark them as current defects until reproduced on the latest build.

## 7. Engineering and release rules

- Keep ordinary CI bounded and offline.
- Run heavy source acquisition only through the approved opt-in workflow.
- Preserve exact-head evidence and record skipped jobs explicitly.
- Keep Draft PRs until review and all required checks are complete.
- Do not merge a PR merely because its checks are green.
- Do not publish Preview 6 until all applicable acceptance gates and distribution terms are verified.
- Keep Preview 5 and v0.2.0 immutable.
- Do not upload scientific datasets, secrets or private artifacts to Git.

The repository declares Python `>=3.11.5,<3.12`. Python remains the primary implementation language and CPU execution remains the required reference path.

## 8. Long-term architecture direction — deferred

The owner-approved Phase 0 architecture work was merged through PR #335. It defines a Python-primary, CPU-complete architecture, a provider-neutral compute contract and a regression plan. Runtime implementation remains deferred.

Phase 0 is documentation/design only. Its exact-head engineering checks passed, but the R0–R10 runtime regressions were not implemented or run. It does not authorize implementation of GPU, NPU, hybrid scheduling, native-language modules, Qt/QML migration or cross-platform packaging.

The active Park scope freeze takes precedence. Continue the long-term architecture only after Park delivery or a new written scope decision.

## 9. Operating sequence

1. Complete PR #410 review and verify all latest-head workflows. Keep it Draft and unmerged until its changes and checks are complete.
2. Run source-backed DR24 retrieval and checkpoint/restore tests on the exact candidate commit. Record the sample, source revision, query, payloads, hashes and exclusions.
3. Complete WKS-02 source-rights, label-provenance, identity and split review. Do not train on an unapproved cohort.
4. Validate WKS-03/WKS-04 time, photometry, QC and feature semantics against independent numerical references. Preserve algorithms and tolerances until a reproducible cause is established.
5. Train and compare XGBoost and LightGBM on the approved cohort as a separately identified model. Preserve v0.2.0.
6. Complete WKS-06–WKS-10: calibration, abstention, distinct anomaly evaluation, SHAP and independent leakage-aware evaluation.
7. Integrate the accepted workflow through desktop, API, batch, reports and exports. Verify exact-release provenance.
8. Complete WKS-14/WKS-15 documentation, clean-Windows owner acceptance, distribution authorization and Park handover.

Do not infer completion from an issue, branch, mock screen, hosted installer smoke or skipped workflow. Use the [2026-12-13 status ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-13.md) for the current evidence.


## 10. Progress reporting

Do not publish an overall percentage without a fixed, weighted acceptance denominator. Report each gate as PASS, PARTIAL, BLOCKED, NOT VERIFIED or NOT RUN, with its exact evidence and date.

## 11. Related documents

- [README](../README.md)
- [Project status and execution ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-13.md)
- [Park Preview 6 roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md)
- [Model Card](MODEL_CARD.md)
- [Data Card](DATA_CARD.md)
- [Scientific validation benchmark contract](SCIENTIFIC_VALIDATION_BENCHMARK.md)
- [Architecture v0.3](architecture/ARCHITECTURE_v0.3.md)
- [Application / Scientific Core boundary](architecture/APPLICATION_CORE_BOUNDARY.md)
- [Desktop UI framework evaluation](architecture/DESKTOP_UI_FRAMEWORK_EVALUATION.md)
- [Phase 0 architecture PR](https://github.com/saeed92m/ztf-classifier/pull/335)
- [Park delivery tracker](https://github.com/saeed92m/ztf-classifier/issues/158)
