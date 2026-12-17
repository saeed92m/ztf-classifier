# ZTF Classifier — Handbook v3.2

**Revision date:** 2026-12-17  
**Status:** Current operational handbook; the dated v3.1 body below is retained as historical guidance unless superseded by this addendum.  
**Repository:** https://github.com/saeed92m/ztf-classifier

> ## Current verified execution status — 2026-12-17
>
> - Main commit: `48190b507bfb53b9d47104ae93ff874d9d17dff9`.
> - Preview 6: **NO-GO** for Park acceptance and stable release. The controlling source is unchanged worksheet AP-02-140503; all 15 internal WKS claims remain in scope.
> - Latest desktop release remains `desktop-v0.1.0-preview.5` (2026-11-27). Package v1.0.1 is a separate immutable Python release.
> - PR #421 and #422 are merged. Their changes fix the diagnostic zero-`magerr` case and clarify raw acquisition versus feature-QC scope. They do not approve a production QC policy or model.
> - Post-merge Product Scope Audit, CodeQL and DR24 Batch Workbench UI Contract passed. Main CI format, lint, lifecycle, Test Suite, Runtime Smoke Tests and Build & Verify Package passed; Dependency Audit also passed; all eight jobs in main CI run 50013512270 completed successfully. Scientific Validation contract passed; three source-backed jobs were skipped.
> - No accepted labelled cohort exists for Preview 6. WKS-05 is blocked. WKS-06–WKS-10 are not verified end to end. DR24-native 56-slot features remain experimental and separate from frozen v0.2.0 42-feature schema.
> - The exact installed Windows candidate has not passed owner clean-machine acceptance. Written Park evaluation terms and third-party rights review remain open under Issue #293.
> - No WKS claim is marked PASS. See [Preview 6 readiness audit — 2026-12-17](acceptance/PREVIEW6_READINESS_AUDIT_2026-12-17.md) for the full claim matrix, issue/PR state, evidence IDs and next actions.
>
> ### Current execution rules
>
> 1. Do not change the v0.2.0 baseline, class order, feature schema or scientific thresholds.
> 2. Do not treat skipped source-backed jobs as PASS.
> 3. Do not call DR24 source reachability, feature extraction, OOD or synthetic tests a validated classifier.
> 4. Do not merge research PRs or publish a Preview 6 release without exact-head evidence and a reviewed diff.
> 5. Preserve Preview 5.5 UI/UX. Keep the delivery Windows-first; defer broad platform, CIN, RAG, GPU/NPU and multi-survey work.
> 6. The current bounded product path is a DR24 acquisition/QC/feature/provenance demonstrator. Classification remains `NOT_EVALUATED` until a lawful, approved cohort and validated model exist.
>
> ### CPVS discrepancy
>
> Issue #170 was reopened on 2026-12-17 under the current project directive, which supersedes the earlier `not_planned` closure. The discrepancy remains an active scientific-validation blocker; its root cause is NOT PROVEN. The historical counts (781,602 parent rows; 730,184 published IDs; 741,786 candidates; 11,602 candidate-only IDs; zero published-only IDs) are not reverified in this checkpoint. Re-derive them from pinned source artifacts, trace complete object IDs, run the fixed 100-object and 1,000-object diagnostics, and calculate false positives/false negatives against an explicit published-membership definition. Keep this track distinct from the immediate Windows DR24 demo; do not modify selectors, thresholds, or the frozen v0.2.0 baseline to force agreement.
>
> ### Evidence links
>
> - [Main commit](https://github.com/saeed92m/ztf-classifier/commit/48190b507bfb53b9d47104ae93ff874d9d17dff9)
> - [PR #421](https://github.com/saeed92m/ztf-classifier/pull/421) and [PR #422](https://github.com/saeed92m/ztf-classifier/pull/422)
> - [Main CI](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512270)
> - [Scientific Validation](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512235)
>
> ---
>
> The remainder of this handbook retains the v3.1 operating baseline and historical status snapshot. Use the 2026-12-17 addendum and readiness audit whenever they differ from older dates or PR states.
>
## 1. Authority and scope

This handbook records the current verified project state and operating rules. GitHub is the source of truth for code, commits, workflows and release artifacts. Notion is the project knowledge base for governance, decisions, review sessions and the complete documentation index.

The active delivery objective is the Founder-approved Windows-installable laboratory prototype for the Science & Technology Park. The scope freeze dated 2026-11-24 remains active until the prototype is tested and presented to the Park and the result is recorded.

Every active task must map to an acceptance gate G1–G11 in Issue #158 and the scope-freeze policy. A useful long-term idea is not, by itself, permission to start work.

## 2. Historical implementation snapshot — 2026-11-29 (superseded by this addendum)

Snapshot reviewed: main at `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`.

| Area | Current status | Evidence and limits |
|---|---|---|
| Software release | v1.0.1 published and immutable | Software version only; it does not prove Preview 6 acceptance |
| Scientific baseline | v0.2.0 frozen | 150 objects, 15 ALeRCE reference classes, 42 features; preserve all contracts |
| Desktop release | Preview 5 remains latest published desktop pre-release | Do not reuse its tag or assets for Preview 6 |
| Preview 6 | Draft candidate, not released | PR #329 is open and Draft |
| Engineering CI | PASS on recorded PR #329 head | 815 passed, 14 skipped, 9 warnings |
| Windows candidate build | PASS on recorded PR #329 head | Installer, install/launch/uninstall, checksum and temporary artifact upload passed |
| Scientific validation | NOT VERIFIED | Contract tests passed; source-backed evidence jobs were skipped |
| DR24 native features | Experimental | Separate 56-slot schema; `classification_status=NOT_EVALUATED` |
| Original v0.2 production artifact | BLOCKED | Not recovered and independently authenticated in accessible repository evidence; Issue #282 |
| Distribution terms | BLOCKED | Proprietary ownership is approved; limited Park evaluation terms and third-party rights review remain open under Issue #293 |

### Exact Preview 6 candidate evidence

- PR: https://github.com/saeed92m/ztf-classifier/pull/329
- Head: `63ff730da562abd87220198b933f4251b44bc232`
- CI run: https://github.com/saeed92m/ztf-classifier/actions/runs/46252817328
- Scientific Validation: https://github.com/saeed92m/ztf-classifier/actions/runs/46252817392
- CodeQL: https://github.com/saeed92m/ztf-classifier/actions/runs/46252817342
- Product Scope Audit: https://github.com/saeed92m/ztf-classifier/actions/runs/46252817371
- DR24 Workbench UI Contract: https://github.com/saeed92m/ztf-classifier/actions/runs/46252817332
- Windows Desktop Preview Build: https://github.com/saeed92m/ztf-classifier/actions/runs/46252817407
- Temporary Actions artifact: ID `15307310501`, SHA-256 `88e1a54a760686adfc73640b3c04f665bb9c516ff9a1aa6a1cd071cdf43ba357`. It expires 2026-12-13 and is not a GitHub Release.

The Windows workflow's publication job was skipped. The artifact and successful installer smoke do not establish clean-machine acceptance or Park handover.


### Historical PR dependency snapshot — 2026-11-29

| PR | Purpose | Current state | Evidence / limitation |
|---|---|---|---|
| [#329](https://github.com/saeed92m/ztf-classifier/pull/329) | Windows Preview 6 candidate | OPEN / DRAFT | Engineering CI and installer passed; scientific source-backed jobs and publication skipped |
| [#332](https://github.com/saeed92m/ztf-classifier/pull/332) | Heavy-workflow scope guard | MERGED | Merge 37431d53; CI, CodeQL and Product Scope passed; source-backed jobs skipped |
| [#333](https://github.com/saeed92m/ztf-classifier/pull/333) | DR24 metadata-probe contract | MERGED | Merge da980fa7; 805 tests passed, 14 skipped, 9 warnings; source-backed jobs skipped |
| [#335](https://github.com/saeed92m/ztf-classifier/pull/335) | Heterogeneous architecture Phase 0 | MERGED | Merge 833ea6ca; documentation only; implementation remains deferred |
| [#336](https://github.com/saeed92m/ztf-classifier/pull/336) | Handbook, roadmap and documentation sync | OPEN / DRAFT | Head bf4f682d; 799 tests passed, 14 skipped, 9 warnings; all eight CI jobs, CodeQL and Product Scope passed; scientific source-backed jobs skipped |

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

The release must satisfy the eleven gates recorded in the scope-freeze policy:

| Gate | Required evidence |
|---|---|
| G1 Scope | Trace each worksheet claim to a feature, test and output |
| G2 Build | Windows installer, version, commit, dependency lock and checksum |
| G3 Clean install | Install on clean Windows without requiring Python, pip, Git or terminal use |
| G4 Launch | Launch, restart and clear failure behavior |
| G5 User workflow | Complete the primary workflow through the application UI |
| G6 Data and provenance | Show source, version, run ID, data state and exclusion reasons |
| G7 Scientific claims | Show only claims whose scientific gates passed |
| G8 Reproducibility | Repeat a pinned run and compare outputs |
| G9 QA | Windows test report, defects, limitations and rejected cases |
| G10 Handover | User guide, release notes, demo script and delivery package |
| G11 Park delivery | Evidence of actual delivery and recorded Park feedback |

A release build alone does not pass these gates.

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

1. PR #332 and PR #333 are merged; verify their behavior in the next Preview 6 candidate run.
2. PR #335 Phase 0 design is merged; keep runtime implementation deferred.
3. Complete final review and safe merge of the documentation sync PR #336.
4. Reconcile PR #329 with the merged safety and metadata-probe contracts.
4. Pin a defensible labelled cohort and source association policy.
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
