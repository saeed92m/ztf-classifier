# ZTF Classifier — Project Status & Execution Ledger

**Snapshot date:** 2026-11-29  
**Reviewed default branch:** `main`  
**Reviewed main commit:** `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`

## 1. Executive status

**Overall disposition: NOT READY FOR PARK PRESENTATION.**

The active objective is a Windows-installable laboratory prototype that demonstrates the approved Park worksheet workflow end to end. Preview 6 is still a Draft candidate. Preview 5 remains the latest published desktop pre-release. The v0.2.0 scientific baseline remains frozen.

No whole-project percentage is reported. The project has no approved weighted denominator that would make such a percentage reproducible.

## 2. Verified repository and PR state

| Item | Verified state | Evidence |
|---|---|---|
| Main branch | `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d` | Includes merged PRs #332, #333, #335 and #336 |
| PR #329 — Preview 6 candidate | OPEN / DRAFT | Latest head `57f773f537c10863b7b8bbd6abfc480cb13f23b9`; previous code head `10aec8f79aa18855f03f8f6bbcb7738259456d6e` passed exact-head engineering checks |
| PR #332 — heavy-workflow scope guard | MERGED | Merge commit `37431d5316e1b8ecc74449da978117f2ee85eab3`; CI, CodeQL, Product Scope Audit and scientific contract passed; source-backed jobs skipped |
| PR #333 — metadata probe contract correction | MERGED | Merge commit `da980fa7947d2d9d761cc21ae3111c295931aecd`; all eight CI jobs passed; 805 tests passed, 14 skipped, 9 warnings; CodeQL and Product Scope passed; source-backed scientific jobs skipped |
| PR #335 — heterogeneous architecture Phase 0 | MERGED | Merge commit `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`; engineering CI, CodeQL and Product Scope Audit passed; scientific source-backed jobs skipped; implementation deferred |
| PR #336 — documentation synchronization | MERGED | Merge commit `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`; all eight CI jobs passed; 806 passed, 14 skipped, 9 warnings; CodeQL and Product Scope Audit passed; source-backed scientific jobs skipped |

### PR #329 exact-head evidence — historical snapshot (superseded by latest-head addendum)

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

### PR #336 — merged documentation synchronization

- Merge commit: `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`.
- Changed files: 14 (13 documentation files and one lifecycle record).
- Exact-head CI run 46276519897: all eight jobs passed; Test Suite 806 passed, 14 skipped, 9 warnings.
- CodeQL run 46276519935 and Product Scope Audit run 46276519950 passed.
- Scientific Validation run 46276519930: contract checks passed; all source-backed benchmark/provenance jobs were skipped.
- Automated review approved the documentation-only changes with no open findings.
- PR #336 is closed and merged.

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


## 9. Latest Preview 6 status — 2026-11-29

### Repository state

- Main: `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`.
- PRs #332, #333, #335 and #336 are merged.
- PR #329 remains OPEN / DRAFT. Latest evidence-documentation head: `57f773f537c10863b7b8bbd6abfc480cb13f23b9`.
- The latest code head before the documentation-only evidence update was `10aec8f79aa18855f03f8f6bbcb7738259456d6e`.

### Exact-head evidence on code head 10aec8f

- CI run [46277853378](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853378): all eight jobs passed; 822 passed, 14 skipped, 9 warnings.
- CodeQL [46277853331](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853331), Product Scope Audit [46277853342](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853342), and DR24 Batch Workbench UI Contract [46277853368](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853368) passed.
- Scientific Validation [46277853428](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853428): benchmark/lifecycle contract passed; source provenance, DR24/ALeRCE and historical-reference jobs were skipped.
- Windows Desktop Preview Build [46277853468](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853468): frozen-app self-test, WebView2 GUI smoke, installer build, silent install, installed-app self-test, launch, uninstall and user-data preservation passed.
- Live DR24 HATS smoke and GitHub publication were skipped. The build manifest records `dr24_live_smoke_status=NOT_RUN`.
- Temporary artifact ID `15316079760`, 174,472,771 bytes; archive SHA-256 `81ae6ef9497cd8d66a5762837a5345ef3b8c789e3575f6c45dccf625a065fbad`. This is not a GitHub Release.

### Scientific and product blockers

- The 150-row DR24 Objects Table probe is metadata-only. It does not contain labels.
- The live ALeRCE reference query is capped at 150 objects and returns reference-system classifier output, not independent astrophysical ground truth.
- Zubercal DR20 is supplementary photometry. Its current adapter preserves multiple PS1 candidates and returns `crossmatch_decision=NOT_SELECTED`; it does not provide labels or an approved identity resolution.
- The currently approved data paths therefore do not yet provide a defensible, pinned labelled DR24 cohort. Do not fabricate labels or use model agreement as ground truth.
- The technical-plan target of 100,000 labelled light curves remains active under the binding scope freeze. It is not a literal numeric statement in the worksheet.
- The original frozen `baseline_v0.2` production artifact remains unavailable in accessible repository evidence. A replacement model must have a new identity and lineage.
- DR24 production QC, validated feature semantics, XGBoost/LightGBM evaluation, held-out calibration, abstention, separate anomaly evaluation, SHAP, independent/temporal evaluation and full desktop/API/batch/report/export integration remain open.
- Park target-Windows acceptance and written limited evaluation/distribution terms remain open.

### Scope and acceptance mapping

- The worksheet contains 15 mapped claims (WKS-01–WKS-15).
- The binding scope-freeze policy tracks 16 gates (G1–G16); G16 is Park presentation and recorded handoff.
- StarEmbed and BTS remain outside the active scope freeze. Do not acquire or implement them without a new written Founder decision.
- The frozen v0.2.0 baseline and Preview 5 remain unchanged.

### Next execution order

1. Keep PR #329 Draft. Complete exact-head checks for the evidence-documentation commit.
2. Complete a bounded, read-only feasibility and rights review of the approved DR24/ALeRCE/Zubercal paths. Do not trigger heavy acquisition without explicit authorization and resource review.
3. Resolve the label-source and physical-source identity policy before cohort construction.
4. Build and validate the labelled cohort and source-grouped split manifest before model training.
5. Implement a separately versioned CPU-first XGBoost/LightGBM model. Do not relabel a replacement as `baseline_v0.2`.
6. Complete held-out calibration and abstention, distinct anomaly analysis, SHAP and independent/temporal evaluation.
7. Integrate the accepted scientific pipeline across desktop, API, batch, reports and exports.
8. Complete target-Windows acceptance and written Park evaluation/distribution terms.
9. Publish Preview 6 only after all applicable gates pass and the owner explicitly authorizes publication.

The current candidate remains **NO-GO for Preview 6 publication**. No scientific PASS, Park acceptance or public release is claimed.
