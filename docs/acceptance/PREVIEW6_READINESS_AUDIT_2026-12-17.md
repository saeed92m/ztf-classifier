# Preview 6 — Readiness Audit and Execution Plan

- Audit date: 2026-12-17
- Repository: https://github.com/saeed92m/ztf-classifier
- Main commit reviewed: `48190b507bfb53b9d47104ae93ff874d9d17dff9`
- Controlling acceptance source: Park worksheet AP-02-140503
- Internal traceability: WKS-01–WKS-15
- Decision: **NO-GO for stable release and Park acceptance**
- Scope: installed, Windows-based demonstrator; no broad vision expansion

## 1. Executive decision

Preview 6 is **not yet a complete operational implementation of the worksheet**. The repository has an application shell, APIs, a DR24-native acquisition and feature path, a bounded source-provenance probe, QC and feature diagnostics, report/export components, and Windows build workflows. These components do not yet form a verified, installed end-to-end scientific workflow.

The most important gap is the absence of an approved, immutable, rights-reviewed labelled cohort. Without that cohort, the project cannot make defensible Preview 6 claims for supervised XGBoost/LightGBM training, calibrated confidence, abstention performance, scientific anomaly detection, SHAP for an accepted model, or independent evaluation.

A green CI run, a built installer, source reachability, feature extraction, or a synthetic test does not pass a scientific acceptance claim. A skipped source-backed check is **NOT RUN**, not PASS.

No overall completion percentage is reported. The project has no approved weighted progress model. The acceptance evidence manifest currently lists all 15 claims as in scope, with an empty accepted-evidence list for every claim. Some claims have partial evidence, but none is accepted as PASS.

## 2. Scope authority

Preview 6 is limited to the unchanged Park worksheet AP-02-140503. WKS-01–WKS-15 are internal traceability labels. They are not new acceptance criteria.

The larger vision in the application dossier includes future data sources, broader scientific services, contributor workflows/CIN, RAG, deep learning, image analysis, and heterogeneous compute. These are **not Preview 6 delivery tasks** unless the worksheet requires them. Keep them out of the critical path.

Preserve:
- Frozen scientific baseline v0.2.0: 150 objects, 15 ALeRCE reference classes, 10 objects per class, 42 features, frozen class order and historical cutoff 59447.224132.
- The accepted Preview 5.5 UI/UX.
- The separate experimental DR24-native 56-slot feature schema. It is not interchangeable with the frozen 42-feature v0.2 schema.
- The fail-closed scientific gate and existing thresholds.

ALeRCE labels are reference-system labels, not independent astrophysical ground truth.

## 3. Worksheet status matrix

| Claim | Current status | Verified position and gap |
|---|---|---|
| WKS-01 DR24 ingestion | PARTIAL | Bounded live DR24 retrieval and checkpoint/restore evidence exists. It is not evidence from the exact installed Preview 6 release. Reads across live batches were not atomic. The DR24 adapter is still separate from the default application observation path; Issue #253 remains open. |
| WKS-02 labelled data and provenance | NOT VERIFIED / BLOCKED | No cohort is approved for training. ALeRCE and LEAVES audits provide useful source/label evidence, but rights, taxonomy, source identity, ambiguity, feature semantics and leakage-safe splits are not all closed. StarEmbed has unresolved source lineage and rights. |
| WKS-03 preprocessing and QC | PARTIAL | PR #421 rejects zero magnitude error in the experimental diagnostic QC path. PR #422 preserves raw epochs and separates raw acquisition from feature-level strict_clean selection (40 raw / 39 selected in a regression fixture). Neither change approves production QC or broad source-backed validation. |
| WKS-04 feature engineering | PARTIAL | DR24-native feature extraction runs on bounded examples. The 56-slot schema is experimental. Cross-environment feature hash drift remains open in Issue #407; root cause is not established. |
| WKS-05 XGBoost/LightGBM | BLOCKED | A group-aware engine exists in open PR #367, with synthetic-only tests. StarEmbed experiments are not an approved cohort or Preview 6 model. No accepted-cohort training and evaluation is available. |
| WKS-06 calibration and uncertainty | NOT VERIFIED | No Preview 6 calibration artifact and report tied to an approved model and untouched evaluation cohort. Existing v0.2 components do not prove DR24 model calibration. |
| WKS-07 abstention | NOT VERIFIED | No end-to-end coverage-risk evidence on an accepted Preview 6 model. |
| WKS-08 anomaly detection | NOT MET | No separately validated astrophysical anomaly method and adjudicated evaluation. OOD scores are not anomaly detection. |
| WKS-09 SHAP | NOT VERIFIED | Experimental SHAP reports exist for StarEmbed, but they are not tied to an accepted Preview 6 model and approved feature/cohort contract. |
| WKS-10 independent evaluation | NOT VERIFIED | No independent, object-level, leakage-aware evaluation report on an approved cohort. |
| WKS-11 Windows application | PARTIAL | Hosted Windows build, WebView2 smoke, and install/launch/uninstall evidence exists on earlier candidate heads. A clean target-machine test of the exact post-merge candidate and the full scientific workflow is not recorded. |
| WKS-12 API and batch | PARTIAL | API/runtime and bounded batch contracts exist. The accepted DR24 → approved cohort → inference workflow is not integrated across GUI, API and batch. |
| WKS-13 reports and exports | PARTIAL | Raw acquisition and feature-report infrastructure exists. There is no reproducible full report from an accepted model, uncertainty layer, anomaly method and independent evaluation. |
| WKS-14 four-phase plan | INCOMPLETE | A draft [submitted phase-to-evidence crosswalk](PREVIEW6_PHASE_TO_EVIDENCE_CROSSWALK.md) is included in the documentation update and still needs owner review. It preserves the worksheet's blank month grid. Do not invent phase start/end months. |
| WKS-15 documentation and commercialization | PARTIAL | Documentation exists but is stale in places. Proprietary ownership is approved; written Park evaluation terms and a complete third-party rights review are not complete. |

The evidence manifest `docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json` was last reviewed 2026-12-16. Its accepted `evidence` list is empty for WKS-01 through WKS-15. It is a scope manifest, not proof of completion.

## 4. GitHub state

### Main and post-merge checks

Main is at:

`48190b507bfb53b9d47104ae93ff874d9d17dff9`

PR #421 and PR #422 were merged by squash:
- [PR #421](https://github.com/saeed92m/ztf-classifier/pull/421) → `8e9658502fabe3bda6d48ed948c35a7e8006a48e`
- [PR #422](https://github.com/saeed92m/ztf-classifier/pull/422) → `48190b507bfb53b9d47104ae93ff874d9d17dff9`

Their exact-head PR CI runs passed all eight jobs:
- [#421 checks](https://github.com/saeed92m/ztf-classifier/actions/runs/49965393230)
- [#422 checks](https://github.com/saeed92m/ztf-classifier/actions/runs/49965268858)

The changes are narrow:
- #421 treats `magerr == 0` as invalid for the diagnostic QC candidate assessment, records `zero_magerr`, and leaves raw epochs unchanged.
- #422 distinguishes raw acquisition from feature-analysis QC. Raw acquisition retains flagged epochs; the test confirms the feature analysis selects 39 of 40 epochs in its fixture. Classification remains `NOT_EVALUATED`.

Neither PR changes the v0.2.0 baseline, model, feature schema, class order, production QC policy, or acceptance threshold.

Post-merge checks on main commit `48190b5...`:
- Product Scope Audit: PASS — run [50013512384](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512384).
- CodeQL: PASS — run [50013512305](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512305).
- DR24 Batch Workbench UI Contract: PASS — run [50013512365](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512365).
- Scientific Validation workflow: completed; benchmark/lifecycle contract passed, but the three source-backed jobs were SKIPPED — run [50013512235](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512235).
- Main CI run [50013512270](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512270): all eight jobs subsequently completed successfully — Format Check, Lint, Cumulative Lifecycle Gate, Test Suite, Runtime Smoke Tests, Build & Verify Package, Dependency Audit and CI Gate. This is engineering CI, not source-backed scientific validation.

### Open PRs requiring restraint

| PR | State | Decision |
|---|---|---|
| #420 Workbench / scope alignment | Draft, open, stale base | Do not merge as-is. It is based on old main, is non-mergeable after #421/#422, and removes CPVS scope/UI material contrary to the current project directive. Its local fake-report UI test does not provide source-backed validation. Any useful UI work must be rebased and separated from the CPVS change. |
| #402 DR24 bounded acquisition | Draft, open | Do not merge as acceptance evidence until exact-head source-backed evidence and service integration are verified. |
| #388 WKS-02 ALeRCE source identity audit | Draft, open | Useful audit tooling, but does not approve a cohort or physical-source identity. |
| #389 WKS-02 source and rights register | Draft, open | Useful rights evidence, not cohort approval. |
| #367 group-aware XGBoost/LightGBM engine | Open, not Draft | Engineering foundation only. Synthetic tests do not establish training performance. Do not merge into the deliverable until code review and approved data contract are complete. |
| #379 StarEmbed three-seed study | Draft, open | Research-only. RRd class-conditional coverage is weak; OOD discrimination is weak; source lineage and rights remain unresolved. Do not use it as Preview 6 model evidence. |
| #406 Windows build profile | Draft, open | Earlier hosted packaging evidence only. Verify the current full-worksheet manifest and exact-head artifact before considering merge. |

### Open Issues

- [#158 Park delivery](https://github.com/saeed92m/ztf-classifier/issues/158): OPEN, P0. Controls the Windows-installed Preview 6 delivery.
- [#253 DR24 application integration](https://github.com/saeed92m/ztf-classifier/issues/253): OPEN, P0. The DR24-native path is not yet the default application observation path.
- [#414 Scientific Validation Workbench](https://github.com/saeed92m/ztf-classifier/issues/414): OPEN, P0. A bounded source-probe action is already present in main from PR #415. The source probe checks approved-source reachability and provenance; it does not create a labelled cohort, train a model, or run the full benchmark. Benchmark execution, stale-evidence controls and packaged-Windows workflow acceptance remain open.
- [#407 feature hash drift](https://github.com/saeed92m/ztf-classifier/issues/407): OPEN. Finding B was addressed by PR #422. Finding A, cross-runtime feature hash drift, remains unresolved.
- [#293 licensing and distribution](https://github.com/saeed92m/ztf-classifier/issues/293): OPEN, P1. Proprietary ownership is approved; written limited Park evaluation terms and third-party rights review remain open.
- [#282 original v0.2.0 artifact](https://github.com/saeed92m/ztf-classifier/issues/282): CLOSED / DEFERRED POST-PREVIEW-6. The original model artifact was not found in accessible repository/release/CI/Dropbox sources. Do not silently reconstruct or replace it. A new Preview 6 model must have its own identity and evidence after WKS-02 approval.

### Release state

The latest published desktop pre-release remains [desktop-v0.1.0-preview.5](https://github.com/saeed92m/ztf-classifier/releases/tag/desktop-v0.1.0-preview.5), published 2026-11-27. No Preview 6 release exists. The Python package release v1.0.1 is separate from the desktop application release.

Do not publish Preview 6 until the exact candidate has passed all applicable gates, the clean Windows owner test is recorded, and written Park evaluation terms are in place.

## 5. CPVS discrepancy — scope and scientific status

Issue [#170](https://github.com/saeed92m/ztf-classifier/issues/170) was reopened on 2026-12-17 under the current project directive, superseding its earlier `not_planned` closure. Root cause remains **NOT PROVEN**.

The previously reported values (781,602 parent rows; 730,184 published IDs; 741,786 candidates; 11,602 candidate-only IDs; zero published-only IDs) are historical and were not re-derived in this checkpoint. Reverify pinned source archives, version, hashes, schemas, parsing and normalization, duplicate handling, grouping and selection semantics. Required work includes complete object-level provenance; reproducible 100-object and fixed 1,000-object diagnostics including members and non-members; explicit false-positive/false-negative accounting against a documented published-membership definition; and full comparison when feasible. Do not tune any selector to force the expected cardinality.

This is an active scientific-validation blocker but remains a separate workstream from the immediate DR24 desktop demonstration. Do not change production selectors, filters, thresholds, training data or v0.2.0 artifacts to make the counts agree. Do not start a large archive acquisition until its size, compute budget and plan are reviewed. The original worksheet remains unchanged.

## 6. Role-based think-tank review

This is an internal, simulated review from 16 specialist perspectives. It is not a meeting, vote, or endorsement by 16 external human specialists.

1. **Chief Scientist:** no accepted labelled cohort; no scientific classifier claim.
2. **ZTF data specialist:** bounded DR24 access works, but the exact installed workflow and atomic source snapshot are not yet proven.
3. **Astrophysicist:** labels and source identity need adjudication; OID is not physical-source identity.
4. **Statistician:** calibration and class-conditional abstention evidence are missing.
5. **Astroinformatics engineer:** checkpoint restore is useful; the live source snapshot remains non-atomic and exact-release evidence is absent.
6. **Cross-match specialist:** ambiguous candidate associations must remain explicit; positional proximity alone is not identity.
7. **ML scientist:** the model engine and StarEmbed experiments are exploratory; no approved cohort or accepted model exists.
8. **Validation specialist:** source-backed jobs skipped on main; no independent leakage-aware evaluation.
9. **Software architect:** preserve v0.2 42 features and isolate DR24 56 slots; avoid architecture expansion now.
10. **Backend engineer:** connect the DR24 adapter through the same application service, without silent ALeRCE fallback.
11. **MLOps/security:** verify exact commit, manifest, hashes, dependency locks and installer provenance; wait for main CI.
12. **QA/reliability:** install and exercise the exact candidate on the owner's clean Windows machine.
13. **Scientific UX:** preserve Preview 5.5 look and feel; show `NOT_EVALUATED` honestly and do not display mock predictions.
14. **Product manager:** keep the work mapped to the 15 worksheet claims; defer CIN, RAG, multi-survey and compute expansion.
15. **Documentation specialist:** synchronize README, handbook, roadmap, architecture and operator guide to current evidence.
16. **Independent red team:** do not accept UI, a synthetic fixture, a green workflow or an unapproved dataset as scientific proof.

**Consensus:** keep Preview 6 NO-GO. Prioritize a truthful, repeatable DR24 acquisition → QC → feature → provenance/report path and the approved training cohort. Do not try to make the application look complete by weakening the scientific gate.

## 7. Critical execution order

1. **Stabilize main:** exact-main CI run 50013512270 passed all eight jobs. Preserve the result; investigate any later failure without lowering test or scientific requirements.
2. **Build a fresh Windows candidate:** build from the exact current main commit after CI is green. The manifest must state the full worksheet scope. Preserve installer hash, commit SHA, dependency lock, self-test and install/uninstall logs. Do not publish it yet.
3. **Verify the installed primary path:** on the owner's Windows machine, install the exact candidate; retrieve a fixed, owner-approved set of real DR24 OIDs; record source, release, query, OID, filter, field, raw payload hashes, epoch counts, QC reasons and feature schema/hash; repeat the same request and verify cache reuse and no silent source fallback.
4. **Resolve WKS-04 reproducibility:** reproduce Issue #407 Finding A on the same pinned input in the exact Windows and Linux environments. Export full-precision values and package versions. Identify fields that cause hash drift. Do not round values or change scientific tolerances to force equality.
5. **Close WKS-02 before training:** select one public labelled source only after source revision, exact rights, attribution, taxonomy, source identity, label conflicts, ambiguous/unmatched states and group-safe splits are approved. Do not use StarEmbed or LEAVES as accepted training data until their open findings are resolved.
6. **Only then run WKS-05–WKS-10:** train and compare XGBoost/LightGBM on approved data; bind artifacts to exact data/schema/code hashes; evaluate calibration, coverage-risk abstention, a separate anomaly method, SHAP and independent object-level testing.
7. **Integrate and verify:** expose the same accepted workflow in GUI, API and batch; persist runs; produce reproducible report and exports; test failure and restart behavior.
8. **Complete WKS-14/15:** owner-review the original four-phase mapping, manuals, release notes, proprietary notices, third-party rights and limited Park evaluation terms.
9. **Park rehearsal:** perform a clean install and a timed, repeatable demonstration from a cold start. Save screenshots, logs and output hashes.

## 8. Recommended Park demonstration boundary

Until WKS-02 and WKS-05–WKS-10 pass, the defensible demonstration is limited to:
- selecting a real DR24 source and retrieving pinned object light curves;
- showing source metadata, raw/feature separation, QC diagnostics and explicit exclusions;
- generating the experimental DR24-native feature report with its 56-slot schema and hashes;
- showing that classification is `NOT_EVALUATED` and that no validated probability or anomaly claim is being made.

This is useful operational evidence for data ingestion and feature analysis. It is **not** a complete implementation of the worksheet's classifier, calibrated uncertainty, abstention, anomaly or independent-validation claims. Do not call it the first stable release.

If the Park requires the full worksheet workflow in this defense, the current evidence does not support a pass. Present the gaps openly or request a later technical acceptance date. Do not simulate model output.

## 9. Owner-controlled actions

- Run the exact newly built installer on the target Windows machine and preserve the install/test report.
- Confirm the written scope and conditions for a Park evaluation/demo license before giving the installer to anyone outside the owner-controlled test.
- Approve the labelled training source only after the rights and identity register is complete.
- Review and sign the WKS-14 phase crosswalk; do not fill the blank monthly grid by inference.
- Decide whether the Park presentation is a bounded technical progress demonstration or a full-worksheet acceptance attempt.

## 10. Stable-release rule

Preview 6 may become the first stable applied release only after all applicable WKS claims have exact-release operational evidence, all scientific gates pass without weakened criteria, the exact Windows package is tested on a clean target machine, and Park evaluation/distribution terms are confirmed. A successful demonstration of only the ingestion and feature path is not enough.


## Follow-up check — 2026-12-17, after 08:55 UTC

The main CI run [50013512270](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512270) advanced:
- Format Check: PASS.
- Lint: PASS.
- Cumulative Lifecycle Gate: PASS.
- Test Suite: PASS.
- Runtime Smoke Tests: PASS.
- Build & Verify Package: PASS.
- Dependency Audit: still IN_PROGRESS at this follow-up check.

The three main push workflows that had already completed remain PASS: Product Scope Audit [50013512384](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512384), CodeQL [50013512305](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512305), and DR24 Batch Workbench UI Contract [50013512365](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512365). Scientific Validation [50013512235](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512235) completed its contract test successfully, but its source-provenance, DR24/ALeRCE evidence execution, and immutable ALeRCE reference jobs were SKIPPED.

Documentation PR #423 has Product Scope Audit PASS and Scientific Validation contract PASS with the same three source-backed jobs skipped. Its CI Format Check and Lint passed; the cumulative lifecycle job and remaining CI were still running. PR #423 remains Draft and unmerged.

PR #420's exact recorded head `f37a70217694c1eaae4d5180d4660d7494b73a03` has successful CI, Product Scope, CodeQL, Workbench UI contract and hosted Windows runtime/installer smoke. However, the Windows DR24 live smoke, installer upload, and publication were skipped. The branch is two commits behind current main (PR base `f49b06e...`, current main `48190b5...`). It remains Draft and is not merged because the exact current-main integration has not been re-tested.
