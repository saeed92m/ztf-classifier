# Think Tank Session — Documentation, Roadmap and Scope Review

**Session ID:** TT-2026-11-29-14  
**Date:** 2026-11-29  
**Review method:** 16 simulated specialist perspectives and a simulated independent Red Team pass  
**Status:** Advisory review; Founder retains final authority

> These are simulated role-based analyses. They are not votes, statements or endorsements from 16 independent human experts.

## 1. Inputs reviewed

- Current main commit at initial review: `18fa1a822b159463c0e551b337415dfd139009ba`; latest verified main after documentation merge: `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`.
- Park scope-freeze decision dated 2026-11-24 and Issue #158.
- Preview 6 candidate PR #329 and its exact-head CI, scientific-contract, CodeQL, Product Scope, Workbench and Windows build results.
- PR #332 workflow scope guard.
- PR #333 metadata-probe/labelled-cohort contract correction.
- PR #335 Phase 0 heterogeneous-computing design.
- Issues #253, #282, #293 and #305.
- Current Handbook, Unified Project Baseline, documentation index, Park traceability page and Session 13.
- Owner-supplied architecture addendum and think-tank charter.

## 2. Sixteen specialist perspectives

1. **Chief Scientist / PI:** A scientific claim must map to a pinned source, method, test and result. Engineering success cannot replace scientific evidence.
2. **ZTF Data Specialist:** Preserve native DR24 time, photometry, flags and object identifiers. Do not turn metadata rows into a labelled cohort.
3. **Variable/Transient Astrophysicist:** Keep different scientific domains and taxonomies separate. A candidate source is not an accepted benchmark.
4. **Statistical Time-Series Specialist:** Define missingness, uncertainty, time semantics and photometric transformations before model evaluation.
5. **Astroinformatics / Data Engineer:** Pin source revisions, hashes, queries, schemas and failed-record ledgers. Keep large acquisition bounded.
6. **Cross-Match Specialist:** A survey OID is not necessarily a physical source. Preserve ambiguity and unmatched cases.
7. **AI/ML Lead:** Keep the frozen baseline separate from any new DR24 model. New models require distinct lineage and evaluation.
8. **Scientific Validation Lead:** Use object/source-grouped splits, separate calibration data and independent evaluation. Skipped source-backed jobs are NOT RUN.
9. **Software Architect:** Preserve the application/scientific-core boundary. Keep the CPU reference path complete.
10. **Backend Engineer:** Desktop, API and batch must use the same real pipeline. No silent source fallback and no fabricated classifications.
11. **MLOps / DevSecOps:** Keep heavy acquisition opt-in, preserve exact-head checks, verify checksums and resolve distribution terms before publishing.
12. **QA / Reliability:** An installer build is not clean-machine acceptance. Test the complete user workflow on a clean Windows environment.
13. **Scientific UX/UI:** Show source, provenance, quality, uncertainty and unavailable states clearly. Do not display feature-only output as a classification.
14. **Product Manager:** Keep every active task tied to a Park acceptance gate. Do not dilute delivery with broad platform expansion.
15. **Technical Documentation Lead:** Maintain one current Handbook, Roadmap and Status Ledger. Mark old snapshots as historical and retain their provenance.
16. **Independent Red Team:** Challenge all claims against code, artifacts and exact-head test evidence. Do not accept skipped jobs, unlabelled metadata, mock data or an unpublished artifact as proof.

## 3. Consolidated decisions

| Decision | Disposition | Reason |
|---|---|---|
| Park Windows prototype | ACTIVE / P0 | Current Founder-approved delivery objective |
| Preview 6 publication | NO-GO | Scientific, product and distribution gates remain open |
| v0.2.0 baseline | PROTECTED | Preserve 150-object/15-class/42-feature contract |
| DR24 metadata probe | NOT A LABELLED COHORT | Only object metadata is retrieved |
| DR24 native feature path | EXPERIMENTAL | 56 slots; classification remains NOT_EVALUATED |
| ALeRCE labels | REFERENCE ONLY | Not independent astrophysical ground truth |
| Original v0.2 artifact | BLOCKED | Not recovered and independently authenticated |
| PR #332 | MERGED | Heavy source acquisition requires explicit authorization |
| PR #333 | MERGED | DR24 metadata-only rows cannot be treated as labelled benchmark data |
| PR #335 | DESIGN ONLY | Phase 0 documents accepted for planning; runtime implementation deferred |
| Cross-platform / GPU / NPU / native languages | DEFERRED | Outside active Park delivery unless separately approved |
| CIN runtime | DEFERRED | No active implementation during the scope freeze |
| Overall progress percentage | NOT REPORTED | No approved fixed weighted denominator |

## 4. Recommended execution order

1. Keep PR #329 Draft; complete exact-head checks for its evidence-only update.
2. Perform a bounded, read-only feasibility and rights review of the approved DR24/ALeRCE/Zubercal sources.
3. Resolve a defensible label source, source identity policy, ambiguity handling and cohort/split manifest. Do not use model agreement as ground truth.
4. Validate DR24 time, photometry, QC and feature transformations.
5. Recover/authenticate the frozen baseline artifact, or use a separately versioned new model only after the required owner decision.
6. Complete XGBoost/LightGBM comparison, held-out calibration, abstention, separate anomaly evaluation, SHAP and independent/temporal validation.
7. Integrate the accepted pipeline across desktop, API, batch, reports and exports.
8. Complete target-Windows acceptance and written Park evaluation/distribution terms.
9. Present the accepted build and record Park feedback.

## 5. Documentation actions

- Create Handbook v3.1 as the current operational handbook.
- Create a dated status and execution ledger.
- Align the roadmap with the active scope freeze and deferred architecture work.
- Correct README, installation, model card, data card and architecture boundaries.
- Add a documentation index.
- Preserve historical Notion pages and add dated source-of-truth notices rather than deleting old evidence.
- Keep PR #335 separate from the Park delivery documentation PR.

## 6. Red Team findings

- The current 150-row DR24 metadata sample cannot support supervised learning.
- The DR24 feature endpoint is not a classifier and must not show a model class.
- The current Windows artifact is temporary and is not a release.
- The exact-head scientific workflow skipped source-backed jobs.
- A green CI suite does not pass the scientific gate.
- The original model artifact and written distribution terms remain open blockers.
- The broad architecture target must not displace the Park delivery objective.

## 7. Session conclusion

The recommended strategy is to complete the Park delivery gates first and keep the long-term architecture documented but inactive. No baseline, dependency, backend, model, dataset or production data change is authorized by this session.

The Founder / Project Owner retains final authority over scope, budget, priorities, acceptance and release.


## 8. Additional source alignment — worksheet and CIN

The supplied AP-02-140503 worksheet specifies four phases over a six-month applicant planning estimate: infrastructure/data/features; XGBoost/LightGBM; uncertainty/anomaly/validation; and dashboard/documentation/commercialization preparation. This is a submitted planning estimate, not a Park approval or completion record.

The prior execution plan proposes 5–10 objects for an engineering smoke cohort and 30–50 for a product demonstration. These are not statistically sufficient by themselves for independent model validation. The separate 100,000-light-curve target is from the technical dossier, not the worksheet.

The uploaded Cosmic Intelligence Network specification defines a separate, human-in-the-loop subsystem. Its design principles are preserved for later work:
- ZTF Classifier remains independently useful without CIN.
- CIN owns task generation, human contributions, quality control, consensus, contributor calibration, expert review and versioned research datasets.
- Raw responses, validated responses, aggregated responses, expert-reviewed annotations and research-ready datasets remain distinct.
- Task families include light-curve assessment, image-artifact assessment, pairwise comparison, pattern recognition, novelty and similarity assessment.
- Gold-standard tasks, repeated independent assessments, blind presentation, contributor calibration and disagreement preservation are required.
- Human annotations must not directly overwrite the frozen v0.2 benchmark or retroactively change model predictions.

CIN remains a strategic, design-only extension. Runtime implementation is deferred while the Park scope freeze is active.


## 9. UI evidence follow-up

The prior screenshot audit is retained as a regression source, not as proof that each observation still exists in the latest candidate. Before Park acceptance, re-test workspace creation/opening, distinct retrieval errors, disabled exports before successful acquisition, provenance on success/failure, quick-guide completeness, settings/diagnostics and uninstall data-retention behavior.


## 10. Visual-reference integrity

The supplied Software.jpeg shows a v1.1.0 label, DEMO queue rows and live-looking inference/health indicators. It is useful as a UI reference, but it does not prove that the current repository build has those capabilities or that the displayed metrics/objects are live. Re-test that the installed version is displayed correctly, DEMO data is visibly synthetic, inference is not RUNNING without an object/run, and health/recent-operation indicators are backed by real probes and logs.


## 11. Execution result — 2026-11-29

- PR #332 merged: `37431d5316e1b8ecc74449da978117f2ee85eab3`.
- PR #333 merged: `da980fa7947d2d9d761cc21ae3111c295931aecd`; 805 tests passed, 14 skipped, 9 warnings. Source-backed scientific jobs were skipped.
- PR #335 merged: `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`; design only, no runtime implementation.
- PR #336 head `bf4f682d313c9a0dc9a3ba80818a29e71be72b13`: all eight CI jobs passed, 799 tests passed, 14 skipped, 9 warnings; CodeQL and Product Scope Audit passed; source-backed scientific jobs were skipped. Automated review approved. A final status-ledger synchronization is pending exact-head checks.
- PR #329 remains Draft. No scientific PASS, Preview 6 release or Park acceptance is claimed.

The 100,000-light-curve target is not literal worksheet wording, but Issue #158 explicitly lists it as a Park acceptance output. It remains active and blocked.


## 12. Current execution review — 2026-11-29

### Verified code-head result

PR #329 code head `10aec8f79aa18855f03f8f6bbcb7738259456d6e` passed:
- CI: 8/8 jobs; 822 passed, 14 skipped, 9 warnings.
- CodeQL, Product Scope Audit and DR24 Batch Workbench UI Contract.
- Hosted Windows installer build, frozen-app self-test, WebView2 GUI smoke, silent install, installed-app self-test, launch, uninstall and user-data preservation.

The live DR24 HATS smoke and publication job were skipped. Scientific Validation passed contract checks, but source-provenance, DR24/ALeRCE and historical-reference jobs were skipped. No scientific PASS is established.

The latest PR #329 head `57f773f537c10863b7b8bbd6abfc480cb13f23b9` adds documentation/evidence corrections only. Fresh exact-head checks are required.

### Source feasibility conclusion

- DR24 Objects Table sample: metadata only; no labels.
- ALeRCE live reference: at most 150 objects; reference-system predictions, not independent astrophysical ground truth.
- Zubercal DR20: supplementary photometry; the current adapter retains multiple PS1 candidates and does not select a counterpart.
- The approved sources do not yet provide a defensible labelled DR24 cohort at the active technical-plan scale.
- StarEmbed and BTS are outside the active scope freeze. No acquisition or implementation is authorized.
- The original frozen `baseline_v0.2` artifact remains unavailable in accessible repository evidence.

### Decision

Keep Preview 6 publication NO-GO. Do not train on pseudo-labels, do not claim model inference from the feature-only path, and do not weaken source, identity, calibration, anomaly or evaluation gates. The 100,000-labelled-light-curve target remains active under the technical-plan scope freeze, although it is not a literal numeric statement in the worksheet.
