# ZTF Classifier — Project Status & Execution Ledger

**Snapshot date:** 2026-11-29  
**Reviewed default branch:** `main`  
**Reviewed main commit:** `18fa1a822b159463c0e551b337415dfd139009ba`

## 1. Executive status

**Overall disposition: NOT READY FOR PARK PRESENTATION.**

The active objective is a Windows-installable laboratory prototype that demonstrates the approved Park worksheet workflow end to end. Preview 6 is still a Draft candidate. Preview 5 remains the latest published desktop pre-release. The v0.2.0 scientific baseline remains frozen.

No whole-project percentage is reported. The project has no approved weighted denominator that would make such a percentage reproducible.

## 2. Verified repository and PR state

| Item | Verified state | Evidence |
|---|---|---|
| Main branch | `18fa1a822b159463c0e551b337415dfd139009ba` | GitHub commit |
| PR #329 — Preview 6 candidate | OPEN / DRAFT | Head `63ff730da562abd87220198b933f4251b44bc232` |
| PR #332 — heavy-workflow scope guard | OPEN / READY FOR REVIEW | Head `438c1170038e9ef28af5bfdedf9c3f6560574592`; CI, CodeQL and Product Scope Audit passed; scientific contract passed, source-backed jobs skipped |
| PR #333 — metadata probe contract correction | OPEN / DRAFT | Head `cd1b3a25c412aff5dc5c0d268b87ecf343316372`; 805 tests passed, 14 skipped, 9 warnings; format/lint/lifecycle/runtime smoke/CodeQL/Product Scope/scientific contract passed; package build and CI gate pending |
| PR #335 — heterogeneous architecture Phase 0 | OPEN / READY FOR REVIEW | Head `8b5cdfff77b76cee4cbabd4445b1c81154437156`; engineering CI, CodeQL and Product Scope Audit passed; scientific source-backed jobs skipped |
| PR #336 — documentation synchronization | OPEN / DRAFT | Head `649e457ac7ba3c9473cffcee8dbfd36dd0ff2783`; 14 files; all 8 CI jobs, CodeQL and Product Scope Audit passed; scientific source-backed jobs skipped; further documentation clarification is being checked |

### PR #329 exact-head evidence

- CI run 46252817328: all eight jobs succeeded.
- Test Suite: 815 passed, 14 skipped, 9 warnings.
- CodeQL run 46252817342: success.
- Product Scope Audit run 46252817371: success.
- DR24 Batch Workbench UI Contract run 46252817332: success.
- Scientific Validation run 46252817392: benchmark/lifecycle contract passed; source-backed acquisition and reference jobs were skipped.
- Windows Desktop Preview Build run 46252817407: Windows runtime, installer, install/launch/uninstall, checksum and artifact-upload job succeeded. Publication job was skipped.
- Temporary artifact ID 15307310501; SHA-256 `88e1a54a760686adfc73640b3c04f665bb9c516ff9a1aa6a1cd071cdf43ba357`; expiry 2026-12-13.

This is candidate build evidence. It is not a GitHub Release, Park acceptance or scientific validation.

### PR #332 exact-head evidence

- Head: `438c1170038e9ef28af5bfdedf9c3f6560574592`.
- CI run 46247932420: all eight jobs succeeded.
- CodeQL run 46247932396: success.
- Product Scope Audit run 46247932458: success.
- Scientific Validation contract/lifecycle check passed; source-backed jobs were skipped.
- PR remains open and Draft. It is a required safety dependency for PR #329.

### PR #333 status

- Current head: `913a1243f3a4b5770635f631b2aa5c9082606339`.
- The PR makes the DR24 Objects Table sample explicitly metadata-only; it does not create labels or a labelled cohort.
- Automated review found that a malformed non-object `class_mapping` raised `TypeError`, which escaped the fail-closed gate and CLI handlers.
- Corrective commit changes malformed manifest container errors to `ValueError` and adds regression tests for parser, release-gate BLOCKED reporting, and CLI exit code 2 without traceback.
- Exact-head CI, CodeQL, Product Scope Audit and Scientific Validation contract checks are running. Do not mark the PR ready until they complete and review re-runs.

### PR #335 Phase 0 status

- Branch: `docs/phase0-heterogeneous-architecture-20261129`.
- Current head: `8b5cdfff77b76cee4cbabd4445b1c81154437156`.
- CI run 46270854192: all eight engineering jobs passed.
- CodeQL run 46270854107 and Product Scope Audit run 46270854061: passed.
- Scientific Validation run 46270854046: benchmark/lifecycle contract validation passed; all source-backed jobs were skipped.
- Automated review approved the documentation-only design with no findings.
- R0–R10 remain a design-level regression plan, not executed runtime tests.
- PR is open and Ready for Review. No implementation is authorized.

### PR #336 documentation synchronization status

- Branch: `docs/park-preview6-documentation-sync-20261129`.
- Current head: `8113f86e9b60aedd43d72713ab14e0c1a423153b`.
- Changed files: 14 (13 documentation files and one lifecycle record).
- CI run 46272118614: all eight jobs passed, including format, lint, lifecycle, test suite, runtime smoke, package verification, dependency audit and final CI gate.
- CodeQL run 46272118387 and Product Scope Audit run 46272118574: passed.
- Scientific Validation run 46272118582: contract tests passed; all source-backed benchmark/provenance jobs were skipped.
- Automated review approved the documentation-only changes with no findings.
- PR is open and Ready for Review. It is not merged.

## 3. Current product and scientific state

| Capability | State | Interpretation |
|---|---|---|
| Frozen v0.2.0 benchmark | PRESERVED | 150 objects, 15 ALeRCE reference classes, 42 features |
| Original v0.2 production artifact | BLOCKED | Not recovered and independently authenticated; Issue #282 |
| DR24 native acquisition | PARTIAL | Bounded source-native acquisition and UI evidence exist |
| DR24 feature path | EXPERIMENTAL | Separate 56-slot schema; one OID; no classifier inference |
| DR24 classification | NOT EVALUATED | Do not show a model class as if it were produced |
| Labelled Park cohort | BLOCKED | Current 150-row metadata probe contains no labels |
| Source identity | NOT VERIFIED | OID and physical-source identity remain distinct |
| Time/photometry/QC mapping | NOT VERIFIED | No approved model-ready transformation |
| Calibration/uncertainty/abstention | NOT VERIFIED for Park cohort | Requires held-out labelled data |
| Scientific anomaly | NOT EVALUATED | Keep separate from OOD |
| SHAP | NOT VERIFIED for Park cohort | Requires accepted model and data |
| Independent evaluation | NOT VERIFIED | Requires pinned labels, source association and leakage-safe splits |
| Windows installer build | PASS on candidate head | Does not equal clean-machine acceptance |
| Park handover | NOT STARTED | No accepted release and recorded Park result |
| Supplied visual UI reference | DESIGN REFERENCE ONLY | Shows v1.1.0 and DEMO rows; not evidence of current runtime version, live inference or health state |

## 4. Data-source interpretation

- The DR24 Objects Table probe contains metadata fields only. It is not a light-curve label set.
- ALeRCE outputs are reference-system results, not independent astrophysical ground truth.
- StarEmbed and BTS are candidate datasets with different scientific domains and taxonomies. They must be assessed separately; do not merge them into one label space without an explicit scientific mapping and evaluation.
- The technical dossier's 100,000-light-curve target is separate from the wording of worksheet AP-02-140503. Issue #158 nevertheless lists it as an active Park prototype acceptance output. It remains in-scope and BLOCKED; the difference in source wording does not waive the target.

## 5. Distribution and security

- Repository package metadata declares proprietary licensing.
- The owner approved proprietary ownership and a limited Park evaluation/demo direction.
- The limited written evaluation terms and third-party rights review remain open under Issue #293.
- Do not publish or distribute a new binary under unreviewed terms.
- Do not treat public repository visibility as an open-source license.

## 6. Scope and protected baselines

The Founder-approved scope freeze remains active. Only work that directly completes a Park acceptance gate G1–G11 or removes a verified blocker may enter the active plan.

Protected:
- Scientific baseline v0.2.0.
- Preview 5 release and assets.
- Frozen feature schema, class order, model identity and historical protocol.
- Existing source and provenance evidence.

Deferred:
- Broad platform expansion.
- macOS/Linux desktop packaging.
- GPU/NPU and hybrid scheduling.
- Native C++/Fortran/Rust implementation.
- Qt/QML migration.
- Independent runtime implementation of the Cosmic Intelligence Network.

Phase 0 heterogeneous-computing documents are a planning record only. Implementation requires a later written scope decision.

## 6A. Worksheet and staged-cohort alignment

The supplied worksheet AP-02-140503 contains a six-month applicant planning estimate with four phases: infrastructure/data/features; XGBoost/LightGBM model; uncertainty/anomaly/validation; dashboard/documentation/commercialization preparation. This is not a Park-approved schedule or proof of elapsed progress.

The earlier execution plan proposes 5–10 objects for an engineering end-to-end smoke cohort, then 30–50 objects for a repeatable product demonstration. These small cohorts do not establish independent model performance. The 100,000-light-curve target originates in the technical dossier rather than the worksheet wording, but Issue #158 makes it an active Park acceptance output; it remains BLOCKED.

## 7. Next actions

1. Review and merge PR #332 only through the repository's normal owner-controlled process; it protects the active scope freeze.
2. Run and review exact-head checks for PR #333. Confirm that metadata-only input cannot enter a labelled benchmark.
3. Rebase or reconcile PR #329 with the approved scope guard and metadata-probe contract.
4. Pin a defensible labelled source and verify license, source identity, label semantics and source-grouped splits.
5. Approve versioned DR24 time, photometry, QC and feature mappings before model integration.
6. Recover and authenticate the original v0.2 artifact, or obtain a separate owner-approved decision for a new model with distinct lineage.
7. Complete the worksheet's model comparison, calibration, uncertainty, abstention, anomaly, SHAP and independent evaluation evidence.
8. Connect the accepted pipeline to desktop, API, batch, reports and exports.
9. Complete clean-Windows acceptance, limited evaluation terms and Park handover.

## 8. Evidence links

- [Issue #158 — Park delivery](https://github.com/saeed92m/ztf-classifier/issues/158)
- [Issue #253 — DR24 acquisition integration](https://github.com/saeed92m/ztf-classifier/issues/253)
- [Issue #282 — original model artifact](https://github.com/saeed92m/ztf-classifier/issues/282)
- [Issue #293 — licensing and distribution](https://github.com/saeed92m/ztf-classifier/issues/293)
- [PR #329 — Preview 6 candidate](https://github.com/saeed92m/ztf-classifier/pull/329)
- [PR #332 — workflow scope guard](https://github.com/saeed92m/ztf-classifier/pull/332)
- [PR #333 — metadata probe correction](https://github.com/saeed92m/ztf-classifier/pull/333)
- [PR #335 — architecture Phase 0](https://github.com/saeed92m/ztf-classifier/pull/335)
