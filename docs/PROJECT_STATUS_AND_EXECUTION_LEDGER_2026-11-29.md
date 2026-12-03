# ZTF Classifier — Project Status & Execution Ledger

**Snapshot date:** 2026-11-29  
**Reviewed default branch:** `main`  
**Reviewed main commit:** `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`

## 1. Executive status

**Overall disposition: NOT READY FOR PARK PRESENTATION.**

The active objective is a Windows-installable laboratory prototype that demonstrates the approved Park worksheet workflow end to end. Preview 6 is still a Draft candidate. Preview 5 remains the latest published desktop pre-release. The v0.2.0 scientific baseline remains frozen.

No whole-project percentage is reported. The project has no approved weighted denominator that would make such a percentage reproducible.

## 2. Verified repository and PR state

| Item | Verified state | Evidence |
|---|---|---|
| Main branch | `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4` | Includes merged PRs #332, #333 and #335 |
| PR #329 — Preview 6 candidate | OPEN / DRAFT | Head `63ff730da562abd87220198b933f4251b44bc232` |
| PR #332 — heavy-workflow scope guard | MERGED | Merge commit `37431d5316e1b8ecc74449da978117f2ee85eab3`; CI, CodeQL, Product Scope Audit and scientific contract passed; source-backed jobs skipped |
| PR #333 — metadata probe contract correction | MERGED | Merge commit `da980fa7947d2d9d761cc21ae3111c295931aecd`; all eight CI jobs passed; 805 tests passed, 14 skipped, 9 warnings; CodeQL and Product Scope passed; source-backed scientific jobs skipped |
| PR #335 — heterogeneous architecture Phase 0 | MERGED | Merge commit `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`; engineering CI, CodeQL and Product Scope Audit passed; scientific source-backed jobs skipped; implementation deferred |
| PR #336 — documentation synchronization | OPEN / DRAFT | Head `bf4f682d313c9a0dc9a3ba80818a29e71be72b13`; 14 files; all eight CI jobs passed (799 passed, 14 skipped, 9 warnings); CodeQL and Product Scope Audit passed; scientific source-backed jobs skipped; automated review approved |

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

### PR #332 — merged scope guard

- Merge commit: `37431d5316e1b8ecc74449da978117f2ee85eab3`.
- Exact-head CI, CodeQL, Product Scope Audit and scientific contract checks passed.
- Source-backed acquisition and reference jobs remained skipped under the approved scope freeze.
- The merged workflow requires explicit authorization for heavy source acquisition.

### PR #333 — merged DR24 metadata-probe contract

- Merge commit: `da980fa7947d2d9d761cc21ae3111c295931aecd`.
- DR24 Objects Table probe remains metadata-only; it does not create labels or a labelled light-curve cohort.
- Automated review found malformed `class_mapping` could raise `TypeError` outside fail-closed handlers. The merged fix catches `TypeError` in the release gate and CLI and adds regression tests for parser, BLOCKED gate output and CLI exit code 2.
- Exact-head CI run 46274503700: all eight jobs passed; Test Suite 805 passed, 14 skipped, 9 warnings.
- CodeQL 46274503734 and Product Scope Audit 46274503662 passed.
- Scientific Validation contract tests passed; all source-backed jobs were skipped.
- The labelled DR24 cohort remains BLOCKED. No scientific PASS is implied.

### PR #335 — merged Phase 0 architecture design

- Merge commit: `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`.
- The Python-primary, CPU-complete target architecture, compute abstraction contract, decision log and R0–R10 regression plan are merged as documentation.
- Engineering CI, CodeQL and Product Scope Audit passed; source-backed scientific jobs were skipped.
- R0–R10 remain planned tests. No runtime backend or heterogeneous-compute implementation was added.
- GPU/NPU, C++, Fortran, Rust and Qt/QML work remain deferred under the Park scope freeze.

### PR #336 — documentation synchronization

- Branch: `docs/park-preview6-documentation-sync-20261129`.
- Verified head: `bf4f682d313c9a0dc9a3ba80818a29e71be72b13`.
- Changed files: 14 (13 documentation files and one lifecycle record).
- CI run 46275360675: all eight jobs passed; Test Suite 799 passed, 14 skipped, 9 warnings; Format, Lint, Lifecycle, Runtime Smoke, Package Build, Dependency Audit and final CI Gate passed.
- CodeQL 46275360663 and Product Scope Audit 46275360682 passed.
- Scientific Validation run 46275360750: contract checks passed; all source-backed benchmark/provenance jobs were skipped.
- Automated review approved the documentation-only changes with no open findings.
- PR remains OPEN / DRAFT while the final merged-PR status update is added and rechecked.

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

1. PRs #332 and #333 are merged. Verify their post-merge behavior in the next Preview 6 candidate run.
2. PR #335 Phase 0 design documents are merged; keep implementation deferred.
3. Complete the final status synchronization and review for PR #336.
4. Reconcile PR #329 with the merged scope guard and metadata-probe contract, then rerun exact-head checks.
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

## Current status addendum — 2026-12-03

Reviewed main: `565dd1eaab0791ac2f0dc5659773d61bc32e9524`. At this snapshot, 5 Issues and 10 Pull Requests were open. Preview 5.5 was owner-tested and its UI/UX accepted. PR #355 records the binding owner decision; PR #356 contains the accepted UI A/B/C work plus a follow-up progress correctness fix. Both remain unmerged until exact-head checks complete.

PR #351 must not merge as-is because it packages a later internal six-month schedule that the owner withdrew. PRs #353 and #354 are stacked on #351 and remain research-only. PR #341 overlaps with #356 and should close after #356 merges. No WKS claim is fully PASS. Preview 6 remains NO-GO.

The current WKS status, all open Issues/PRs, 15+1 boundaries and next actions are recorded in [Preview 6 Status Review — 2026-12-03](acceptance/PREVIEW6_STATUS_REVIEW_2026-12-03.md).

## Screenshot-derived issue follow-up — 2026-12-03

The screenshot review added two tracked defects after the initial five-Issue repository scan. Current open Issue count is seven:
- [#357](https://github.com/saeed92m/ztf-classifier/issues/357): redact absolute local paths in Scientific Validation blocker messages while preserving fail-closed behavior.
- [#358](https://github.com/saeed92m/ztf-classifier/issues/358): require explicit confirmation before downloading an older desktop release.

See [Preview 6 Status Review](acceptance/PREVIEW6_STATUS_REVIEW_2026-12-03.md) for the complete status and priorities.

## Post-review update — 2026-12-03

PR #356 is merged into `main` at `a2dfa305a14f91e9293681730849efadab60fadc`. PR #341 is closed as superseded. Current open portfolio: 7 Issues and 8 Pull Requests. The updated Preview 5.5 Actions artifact is `15736020249` with ZIP SHA-256 `8d94b96310647705849890356411fbbe330910b236087c62d43388036a02c5fb`; it is not a GitHub Release. Source-backed scientific validation jobs and live DR24 smoke were skipped. Preview 6 remains NO-GO.

See [Preview 6 Status Review — 2026-12-03](acceptance/PREVIEW6_STATUS_REVIEW_2026-12-03.md).