# ZTF Classifier — Handbook v3.1

**Revision date:** 2026-11-29  
**Status:** Current operational handbook  
**Repository:** https://github.com/saeed92m/ztf-classifier

## 1. Authority and scope

This handbook records the current verified project state and operating rules. GitHub is the source of truth for code, commits, workflows and release artifacts. Notion is the project knowledge base for governance, decisions, review sessions and the complete documentation index.

The active delivery objective is the Founder-approved Windows-installable laboratory prototype for the Science & Technology Park. The scope freeze dated 2026-11-24 remains active until the prototype is tested and presented to the Park and the result is recorded.

Every active task must map to one or more of the 16 gates (G1–G16) in the binding scope-freeze policy and Issue #158. The 15 worksheet claims (WKS-01–WKS-15) are tracked separately; G16 records Park presentation and handoff. A useful long-term idea is not, by itself, permission to start work.

## 2. Current verified state

Snapshot reviewed: main at `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`.

| Area | Current status | Evidence and limits |
|---|---|---|
| Software release | v1.0.1 published and immutable | Software version only; it does not prove Preview 6 acceptance |
| Scientific baseline | v0.2.0 frozen | 150 objects, 15 ALeRCE reference classes, 42 features; preserve all contracts |
| Desktop release | Preview 5 remains latest published desktop pre-release | Do not reuse its tag or assets for Preview 6 |
| Preview 6 | Draft candidate, not released | PR #329 is open and Draft |
| Engineering CI | PASS on code head 10aec8f | 822 passed, 14 skipped, 9 warnings; later evidence-doc update has fresh checks in progress |
| Windows candidate build | PASS on code head 10aec8f | Hosted self-test, WebView2 GUI smoke, install/launch/uninstall and user-data preservation passed; live DR24 smoke and publish skipped |
| Scientific validation | NOT VERIFIED | Contract tests passed; source-backed evidence jobs were skipped |
| DR24 native features | Experimental | Separate 56-slot schema; `classification_status=NOT_EVALUATED` |
| Original v0.2 production artifact | BLOCKED | Not recovered and independently authenticated in accessible repository evidence; Issue #282 |
| Distribution terms | BLOCKED | Proprietary ownership is approved; limited Park evaluation terms and third-party rights review remain open under Issue #293 |

### Latest Preview 6 code-head evidence

- PR: https://github.com/saeed92m/ztf-classifier/pull/329
- Code head: `10aec8f79aa18855f03f8f6bbcb7738259456d6e`
- CI run: https://github.com/saeed92m/ztf-classifier/actions/runs/46277853378 — eight jobs passed; 822 passed, 14 skipped, 9 warnings.
- Scientific Validation: https://github.com/saeed92m/ztf-classifier/actions/runs/46277853428 — contract passed; source-backed jobs skipped.
- CodeQL: https://github.com/saeed92m/ztf-classifier/actions/runs/46277853331
- Product Scope Audit: https://github.com/saeed92m/ztf-classifier/actions/runs/46277853342
- DR24 Workbench UI Contract: https://github.com/saeed92m/ztf-classifier/actions/runs/46277853368
- Windows Desktop Preview Build: https://github.com/saeed92m/ztf-classifier/actions/runs/46277853468 — install, launch, uninstall and user-data preservation passed; live DR24 smoke and publication skipped.
- Temporary Actions artifact: ID `15316079760`, 174,472,771 bytes; archive SHA-256 `81ae6ef9497cd8d66a5762837a5345ef3b8c789e3575f6c45dccf625a065fbad`. It is not a GitHub Release.

The latest PR head `57f773f537c10863b7b8bbd6abfc480cb13f23b9` adds only evidence-documentation corrections. Fresh exact-head checks are required.


### Current PR dependency status — 2026-11-29

| PR | Purpose | Current state | Evidence / limitation |
|---|---|---|---|
| [#329](https://github.com/saeed92m/ztf-classifier/pull/329) | Windows Preview 6 candidate | OPEN / DRAFT | Engineering CI and installer passed; scientific source-backed jobs and publication skipped |
| [#332](https://github.com/saeed92m/ztf-classifier/pull/332) | Heavy-workflow scope guard | MERGED | Merge 37431d53; CI, CodeQL and Product Scope passed; source-backed jobs skipped |
| [#333](https://github.com/saeed92m/ztf-classifier/pull/333) | DR24 metadata-probe contract | MERGED | Merge da980fa7; 805 tests passed, 14 skipped, 9 warnings; source-backed jobs skipped |
| [#335](https://github.com/saeed92m/ztf-classifier/pull/335) | Heterogeneous architecture Phase 0 | MERGED | Merge 833ea6ca; documentation only; implementation remains deferred |
| [#336](https://github.com/saeed92m/ztf-classifier/pull/336) | Handbook, roadmap and documentation sync | MERGED | Merge 8fe9c47c; 806 tests passed, 14 skipped, 9 warnings; CodeQL and Product Scope passed; source-backed scientific jobs skipped |

Do not merge or publish solely because these checks are green. Preview 6 remains blocked by scientific evidence, original model-artifact authentication, written distribution terms and clean-machine/Park acceptance. Keep the candidate Draft until its scope dependencies and applicable acceptance gates are satisfied.

 The Founder reported a positive initial installation experience; this is user-reported feedback, not an independent clean-Windows acceptance record.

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

The original schema-1.0 production artifact is not currently authenticated. A schema-1.1 lab-smoke artifact is not a substitute. See Issue #282.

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

The binding scope-freeze policy defines 16 gates (G1–G16). The worksheet claims are tracked separately as WKS-01–WKS-15.

| Gate | Required result |
|---|---|
| G1 — Scope | Every UI claim maps to a requirement and an acceptance test |
| G2 — Data | DR24 cohort, labels, identity and provenance are pinned and reconciled |
| G3 — Features | The versioned feature pipeline passes schema, numerical and regression tests |
| G4 — Baseline | The approved baseline is reproduced without changes to frozen artifacts |
| G5 — Main model | XGBoost or LightGBM evaluation passes leakage-safe tests |
| G6 — Calibration | Calibration metrics and plots are produced on a separate eligible set |
| G7 — Abstention | Risk–Coverage and selective error are measured |
| G8 — Anomaly | Anomaly results use a separate validated method and evidence |
| G9 — Explainability | SHAP output is reproducible and tied to the exact model and input |
| G10 — Transferability | Temporal and external evaluation reports are complete |
| G11 — Desktop | The full workflow runs from the installed Windows application |
| G12 — Security | Local API, WebView, file access and dependencies pass review |
| G13 — Installer | Clean Windows install, launch, restart, update/uninstall and data preservation pass |
| G14 — Reproducibility | Inputs, code, features, model, split, outputs and hashes are recorded |
| G15 — Handoff | Guides, limitations, demo script, release notes and evidence are complete |
| G16 — Park delivery | The prototype is presented and the result is recorded |

Use only these states: PASS, FAIL, BLOCKED, NOT RUN or NOT APPLICABLE. A skipped test is not PASS. A green CI workflow does not prove scientific validity. A successful installer does not prove the scientific workflow.

### Park worksheet phase alignment

The supplied worksheet AP-02-140503 gives a six-month planning estimate with four phases:

1. Infrastructure, data and feature engineering.
2. XGBoost / LightGBM core model.
3. Uncertainty, anomaly and scientific validation.
4. Dashboard, documentation and commercialization preparation.

This is the applicant's schedule estimate, not Park approval or evidence of completed work.

A staged engineering demonstration may begin with 5–10 objects to validate the complete path, followed by 30–50 objects for a repeatable product demonstration. These cohorts do not replace a labelled, leakage-aware independent evaluation set and must not be presented as a statistically validated benchmark.

## 6. Current blockers

- A real labelled cohort with pinned source revision and label provenance is not yet available.
- Source-to-DR24 association rules and ambiguous/unmatched handling are not complete.
- DR24 time, photometry, QC and feature semantics are not approved for model inference.
- The current DR24 sample is metadata-only; it cannot be used as labelled training data.
- The original frozen model artifact is not authenticated. Any replacement model requires a separate identity and complete evidence.
- Calibration, uncertainty, abstention, scientific anomaly evaluation, SHAP and independent leakage-aware evaluation remain unverified for the Park cohort.
- The same accepted pipeline is not yet proven end-to-end through desktop, API, batch, reports and exports.
- Clean-Windows user acceptance and actual Park handover remain open.
- Limited Park evaluation terms and third-party rights review remain open.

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

1. PRs #332, #333, #335 and #336 are merged. The latest Preview 6 code head passed engineering checks; the latest evidence-only update requires fresh exact-head checks.
2. Keep PR #329 Draft while scientific and Park acceptance blockers remain open.
3. Resolve a defensible labelled source and source-identity policy under the active scope freeze.
4. Pin the cohort and source-grouped split manifest before training.
5. Approve and test DR24 transformations and feature compatibility.
6. Complete model, uncertainty, anomaly and independent-evaluation evidence.
7. Connect the accepted workflow to the product interfaces.
8. Complete clean-Windows acceptance, written distribution terms and Park handover.

Do not infer completion from an issue, branch, mock screen or skipped workflow.

## 10. Progress reporting

Do not publish an overall percentage without a fixed, weighted acceptance denominator. Report each gate as PASS, PARTIAL, BLOCKED, NOT VERIFIED or NOT RUN, with its exact evidence and date.

## 11. Related documents

- [README](../README.md)
- [Project status and execution ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-11-29.md)
- [Park Preview 6 roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md)
- [Model Card](MODEL_CARD.md)
- [Data Card](DATA_CARD.md)
- [Scientific validation benchmark contract](SCIENTIFIC_VALIDATION_BENCHMARK.md)
- [Architecture v0.3](architecture/ARCHITECTURE_v0.3.md)
- [Application / Scientific Core boundary](architecture/APPLICATION_CORE_BOUNDARY.md)
- [Desktop UI framework evaluation](architecture/DESKTOP_UI_FRAMEWORK_EVALUATION.md)
- [Phase 0 architecture PR](https://github.com/saeed92m/ztf-classifier/pull/335)
- [Park delivery tracker](https://github.com/saeed92m/ztf-classifier/issues/158)


## 11. Preview 6 execution update — 2026-11-29

The latest code head of PR #329 (`10aec8f79aa18855f03f8f6bbcb7738259456d6e`) passed all eight CI jobs (822 passed, 14 skipped, 9 warnings), CodeQL, Product Scope Audit and the DR24 Workbench UI Contract. The hosted Windows build passed the frozen-app self-test, WebView2 GUI smoke, installer build, install, launch, uninstall and user-data preservation.

The live DR24 HATS smoke was skipped because `run_heavy=true` was not supplied. The build manifest records `dr24_live_smoke_status=NOT_RUN`. Scientific Validation contract checks passed, but source provenance, DR24/ALeRCE and historical-reference jobs were skipped. This is not scientific model validation.

The latest evidence-only PR #329 head is `57f773f537c10863b7b8bbd6abfc480cb13f23b9`; fresh exact-head checks are in progress. Preview 5 remains the latest published desktop pre-release. Preview 6 remains NO-GO.

The 100,000-labelled-light-curve target is from the technical project document and active scope freeze, not a literal numeric requirement in worksheet AP-02-140503. It remains active and blocked. StarEmbed and BTS remain out of scope. ALeRCE outputs remain reference-system labels, not independent astrophysical ground truth.
