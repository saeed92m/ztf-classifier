
# ZTF Classifier — Unified Decision Chronicle
**Date:** 2026-12-26  
**Repository baseline:** main at 8ff7798431e4d81caf2492b8e8e0f9e2796fcf7a  
**Preview 6 status:** NO-GO for stable release and Park acceptance

## 1. Authority and evidence rules
- The original Park worksheet AP-02-140503 is the acceptance source. Preserve the submitted file unchanged.
- The latest explicit Project Owner scope decision supersedes older scope instructions only where it directly conflicts.
- GitHub main is authoritative for merged code, workflows, releases and repository artifacts. Draft PRs are proposals, not main-branch evidence.
- Notion is the project knowledge base for decisions, governance and think-tank records. XMemo stores durable state and handoff context.
- A report, screenshot, CI pass or draft branch does not prove implementation or scientific acceptance by itself.
- A skipped or unrun check is NOT RUN / NOT VERIFIED. Do not weaken fail-closed gates.
- Report progress only against a defined and approved denominator. Do not invent a project-wide percentage.

## 2. Current repository and release state
- Default branch: main; current HEAD: 8ff7798431e4d81caf2492b8e8e0f9e2796fcf7a, dated 2026-12-23.
- Preview 5 remains the latest published desktop pre-release. Preview 6 is not published.
- PR #447, #453 and #454 are Draft and unmerged.
- PR #453 has a failing CI workflow although CodeQL, Scientific Validation contract and Product Scope checks passed.
- PR #454 has a failing CI workflow although CodeQL, Scientific Validation contract and Product Scope checks passed.
- Contract checks do not establish source-backed science.
- This documentation proposal changes no runtime code, dependencies, lockfiles, datasets, model artifacts, thresholds or release assets.

## 3. Binding Preview 6 target
Preview 6 must deliver a real Windows-installable application for clean-machine installation and an end-to-end demonstration of the applicable claims in AP-02-140503. A web-only/API-only demo, raw-data viewer, feature-only demo, detached notebook, mock prediction, synthetic confidence or green CI alone is insufficient.

The application must use one accepted scientific workflow through GUI, API, batch, reporting and exports. Each applicable WKS claim requires inspectable evidence tied to the exact release commit. WKS-14 is documentary only: map the four original phases, their submitted durations, budgets and outputs to artifacts and deviations. The submitted worksheet includes a blue-shaded month grid. It marks the four phase spans by relative month number: Phase 1 (months 1–3), Phase 2 (months 3–6), Phase 3 (months 6–9), and Phase 4 (months 9–12). Do not infer calendar start/end dates or add monthly budget allocations that are not stated in the form.

### Current WKS status
| Claim | Current status | Acceptance dependency |
|---|---|---|
| WKS-01 DR24 ingestion | PARTIAL | Real product path, pinned retrieval, failure/retry and provenance |
| WKS-02 labelled data and provenance | BLOCKED | Rights, labels, source identity, ambiguity ledger and leakage-safe object splits |
| WKS-03 preprocessing and QC | PARTIAL | Source-native semantics, versioned rules, QC evidence and hashes |
| WKS-04 feature engineering | PARTIAL | Versioned schema/order, reference tests and provenance |
| WKS-05 XGBoost/LightGBM comparison | BLOCKED | Approved cohort, model artifacts, class-wise metrics and reproducible comparison |
| WKS-06 calibration/uncertainty | NOT VERIFIED | Held-out calibration protocol and measured diagnostics |
| WKS-07 abstention | NOT VERIFIED | Versioned rejection policy and coverage-risk evidence |
| WKS-08 anomaly detection | NOT VERIFIED | Separate anomaly method and independent evaluation design |
| WKS-09 explainability | PARTIAL | SHAP on real predictions, feature mapping and stability checks |
| WKS-10 independent evaluation | NOT VERIFIED | Source/object-disjoint independent data and leakage audit |
| WKS-11 installed application | PARTIAL | Exact-release installer, clean Windows install/launch/uninstall and end-to-end workflow |
| WKS-12 API/batch | PARTIAL | Contract, parity, provenance and failure evidence |
| WKS-13 reports/exports | PARTIAL | Versioned parseable outputs, lineage, hashes and round-trip tests |
| WKS-14 four submitted phases | PARTIAL / DOCUMENTARY | Original-form crosswalk and actual artifact/deviation record |
| WKS-15 documentation/commercial readiness | PARTIAL | User/developer docs, model/data cards, license and distribution evidence |

## 4. Frozen scientific baseline
Preserve v0.2.0:
- 150 benchmark objects, 15 ALeRCE reference classes, 10 objects per class.
- 42 features in final_feature_set_v0.2.
- Expected model path: model_baseline_v0.2_production/artifact.
- Historical cutoff: 59447.224132.
- Diagnostics schema 1.1.
- Frozen feature order, class order, taxonomy, split, artifact identity and thresholds.

The baseline contract is frozen, but current audit records do not independently authenticate the original production artifact. A reconstructed or lab-smoke model is not proof that the original artifact was recovered. Do not replace the artifact or create a new model identity without a separate, explicit and documented decision.

Scientific controls:
- ALeRCE labels are reference/weak labels, not independent astrophysical ground truth.
- Group records by physical source before splits. Keep training, calibration and independent evaluation source-disjoint.
- A survey OID is not automatically a physical-source identity.
- Do not silently mix experimental 56-slot DR24 features with the frozen 42-feature v0.2 schema.
- Keep OOD and scientific anomaly detection separate.
- A confidence score is not accuracy. Calibration must be measured on held-out data.
- Every run needs source/version, object IDs, query/configuration, schema, taxonomy, hashes, split, seed, code commit, dependency lock, model/calibrator/threshold identity, outputs and error records.

## 5. Data and identity decisions
- ZTF DR24 is the primary optical time-series data source. Preserve native identifiers, time and photometry semantics.
- HATS/Parquet is the primary time-series access path. Keep raw source fields and transformed fields traceable.
- ALeRCE is a reference label/classification source, not independent truth.
- Zubercal is supplementary reference photometry and must retain separate provenance.
- StarEmbed and BTS are candidate datasets with different scientific domains and taxonomies. Do not merge labels without a reviewed mapping.
- Rights, redistribution terms, source revisions, labels and all exclusions must be recorded before a dataset is approved.
- Matching by sky proximity alone is not proof of physical identity. Preserve matched, ambiguous and unmatched outcomes.

### DR24 evidence boundary
Run 51441521022, artifact 17708498946, SHA-256 13c52768ca756795e25e54578f79792d5cf6d1ac5362862ed917ae67465a2013 reports 200 OIDs, 20/20 restored checkpoints and 21,365 epoch rows. The reported catflags==0 counts match ngoodobsrel across those objects. 45 objects are i-band and outside the current g/r path. The artifact does not expose per-epoch public/private program membership. This is bounded acquisition/recovery engineering evidence, not an accepted labelled cohort or final scientific validation.

The DR24–ALeRCE spatial diagnostic still reports identity_mapping_status=NOT_ESTABLISHED. Do not claim accepted source identity or use the pilot as a training cohort.

## 6. CPVS discrepancy — active P0 scientific-validation workstream

The CPVS membership discrepancy is an active, unresolved P0 scientific-validation task under the current Project Owner directive dated 2026-12-26. The 2026-12-19 closure of Issue #170 as NOT PLANNED is superseded by this current directive. Issue #170 must remain open while the required evidence work is active.

Keep this workstream separate from Preview 6 product acceptance. The 2026-12-13 scope lock still means CPVS does not add a WKS item or silently change the Park worksheet. It is nevertheless a project-level scientific-validation blocker and must appear in overall scientific readiness and handover records. Do not use CPVS candidates as a Preview 6 training cohort. Do not alter production selectors, filters, thresholds, features, taxonomy or the frozen v0.2.0 baseline.

Historical reports cite 781,602 parent objects, 730,184 published reference members, 741,786 reconstructed candidates, 11,602 candidate-only IDs and zero published-only IDs. These figures are historical and must be reverified against the exact source bytes and full object-level membership sets.

The prior retained artifact (run 38635891449, artifact 11935357767) was reported to contain 741,786 unique candidate SourceIDs, the complete 11,602 candidate-only list and a 100-object sample. The raw VizieR Table 4 file and raw parent Table 2 crosswalk ZIP were not retained in that artifact. The primary published-membership source is VizieR J/ApJ/932/118/table4.dat (DOI 10.26093/cds/vizier/ba-x4-3p); its terms say “Refer to CDS usage”, so commercial reuse and redistribution rights remain unverified. Zenodo 5764899 is secondary evidence until object-level equivalence is demonstrated.

Required reproducible sequence:
1. Inventory and hash all retained source artifacts. Confirm whether the complete parent ZTF-name-to-Seq crosswalk and complete published Table 4 membership list are available.
2. Trace every reconstructed candidate to its original input identifier and source record.
3. Compare full object-level IDs, not light-curve rows. Verify dataset versions, hashes, schemas, filters, normalization, duplicates, grouping and cross-match semantics.
4. Reproduce the 100-object diagnostic.
5. Run a fixed, predeclared 1,000-object sample from the full parent dataset, including reference members and non-members.
6. Calculate membership false positives and false negatives against an explicit publisher-reference definition.
7. Record discrepant IDs, provenance, hashes, commands and intermediate outputs; perform the full comparison when exact inputs are available and the run is feasible.
8. Identify a reproducible root cause before changing code or methodology. Add regression tests only after the rule is supported by primary-source evidence.

The reported correlation between candidate-only IDs and zero/missing mean magnitudes is a diagnostic hypothesis, not an approved selection rule. No root cause is established. The first bounded action is artifact inventory and hash verification; do not start a new large acquisition until missing inputs, byte limits and authorization are documented.

## 7. Security and model reproducibility decisions

### Pillow — Issue #444 / PR #448
CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9 concerns ImageMath integer division/modulo for INT32_MIN and -1. The upstream fix is commit f1d7ae17507a9131ee5f7599dd045a6ef4d40e08; that source tree reports 13.1.0.dev0.

PR #448 builds a 13.1.0.dev0-derived candidate; it is not the Owner-approved backport target. The reported upstream ImageMath suite passed 26/26 on both platforms. Full compatibility reported Linux 884 passed/14 skipped and Windows 883 passed/14 skipped/1 failed; the Windows failure is the separate XGBoost OOF parity test. The candidate artifacts are temporary CI artifacts. Main still pins Pillow 13.0.0 in both committed lockfiles.

Approved remediation: a minimal source-level backport onto the exact Pillow 13.0.0 source line. Require source and patch hashes, preserved notices, toolchain details, Linux and Windows wheels, regression tests, SHA-256, SBOM, provenance, durable distribution, clean install and full dependency audit without advisory suppression. Version-string changes alone do not prove a fix. Status: NOT FIXED.

### LightGBM — Issue #445 / PR #452
Preserve LightGBM because WKS-05 requires an XGBoost/LightGBM comparison. Do not permanently remove the model family. CVE-2026-92786 affects untrusted text-model parsing paths in the 4.7.0 line.

Build a downstream C++ security backport. Review upstream issue #7357 and PRs #7366, #7587 and #7583 at immutable SHAs; do not cherry-pick whole divergent branches blindly. Validate child references, split-feature indices, tree topology, linear leaf features, categorical references, cat_boundaries, cat_threshold, parser sizes and counts before indexing or allocation. Tests must cover malformed and valid numerical/categorical/linear models, cycles, multiple parents, unreachable nodes, serial/OpenMP handling, prediction, SHAP/predict_contrib, round-trip, Linux/Windows native builds, ASan/UBSan and fuzz/property testing.

PR #452 is interim containment only. It is Draft and unmerged. It does not remediate the vulnerability or satisfy WKS-05. Keep untrusted external LightGBM text-model loading disabled until the patched build passes all gates. Status: NOT FIXED.

### XGBoost — Issue #449
Frozen v0.2.0 OOF training output differs between Linux and Windows despite matching inputs and configuration. Pandas-versus-NumPy adapter diagnostics do not explain the mismatch; single-thread execution does not eliminate it. Native compiler/runtime/CPU path is suspected, but the exact root cause is not identified.

A newer diagnostic shows serialized model loading and inference on both systems within 1e-6; same-host repeat-training pairs match in the reported 20/20 comparisons. Independently trained cross-host tree construction still differs. Portability of a serialized model is not equivalent to reproducibility of independent training. Preserve v0.2.0 and all thresholds until a root cause and regression evidence exist.

## 8. Dependency and architecture policy
Already present in the project's dependency design: Astropy, scikit-learn, XGBoost, LightGBM and SHAP. Do not add duplicates.
- Optuna and imbalanced-learn remain research-only candidates. Add to core only after controlled evidence demonstrates a material benefit. Tuning must remain inside train/validation folds; sampling must occur inside training folds.
- PyOD and aeon are future research candidates, not Preview 6 requirements.
- Preview 6 is Python-primary and CPU-first. No mandatory OpenCV, PyTorch/deep learning, reinforcement learning, GPU/NPU, C++/Fortran/Rust or Qt/QML work.
- Future image subsystem: Astropy FITS/WCS foundation; evaluate Photutils against SEP before selecting source extraction/photometry; OpenCV optional; Reproject only when validated WCS workflows require it.
- Future multimodal research may evaluate PyTorch without replacing the frozen baseline.
- CIN is long-term architecture, not a Preview 6 implementation claim. Prioritize Active Learning and human review. Defer RL until a measurable sequential decision environment exists.
- Citizen-science/data contribution is a future independent track; submissions require rights, provenance, schema, identity and review.

## 9. Ordered execution roadmap
This is a technical dependency order, not a budget or schedule.
1. **Governance and evidence:** preserve this chronicle; distinguish main from draft evidence; pin worksheet, baseline and artifacts.
2. **WKS-01 / WKS-03 product path:** integrate the approved DR24 acquisition, retry/restore, QC and provenance into the installed product. Test failures and deterministic recovery. Do not rerun expensive live acquisition without the repository's required authorization.
3. **WKS-02 cohort qualification:** audit source rights and labels; establish identity adjudication, ambiguity and exclusions; freeze object/source-disjoint splits with hashes. No ML acceptance before this gate.
4. **WKS-04 feature pipeline:** lock semantics and feature schema, numerical reference tests, provenance. Keep any DR24 experimental schema separate from v0.2.0.
5. **Security:** implement Pillow 13.0.0 backport and LightGBM C++ backport; build/test native wheels; verify SBOM/provenance; clean installs; full audit without suppression.
6. **WKS-05 through WKS-10:** compare XGBoost and LightGBM on the approved cohort; evaluate class-wise metrics, calibration, uncertainty, abstention, separate anomaly, SHAP and independent validation. Resolve or formally characterize the XGBoost platform training mismatch without weakening acceptance.
7. **WKS-11 through WKS-13:** connect the same validated workflow to GUI, API, batch, reports and exports; clean Windows install/launch/workflow/uninstall.
8. **WKS-14 / WKS-15:** produce the documentary four-phase crosswalk, user/developer documentation, model/data cards, release notes, license/rights and Park delivery evidence.
9. **Alpha exit:** all applicable WKS claims PASS on the exact release commit; no required source-backed jobs skipped; clean Windows acceptance and all rights/distribution approvals recorded. Only then consider Beta and long-term expansion.

## 10. Decision history and superseded directions
- 2026-12-02: the Phase-1-only Preview 6 profile was superseded by full worksheet delivery.
- 2026-12-13: the Owner scope lock kept CPVS catalogue reconstruction outside Preview 6 WKS acceptance.
- 2026-12-26: the current Project Owner directive reactivated CPVS as a separate P0 scientific-validation workstream; the 2026-12-19 Issue #170 closure is superseded. This does not add a WKS claim or change the frozen baseline.
- 2026-12-24: future modular image/multimodal/CIN direction was recorded. It does not expand Preview 6.
- 2026-12-26: approved Pillow 13.0.0 source backport and maintained LightGBM C++ backport; PR #452 is containment only; no new ML core dependencies without controlled evidence.
- Old web-only, phase-1-only, and broad platform expansion plans are retained as history but do not govern current Preview 6 delivery.

## 11. Reporting standard
Every status report must state: overall readiness and denominator, WKS statuses, main commit, exact PR heads, CI run IDs and results, artifact IDs/hashes, completed work, unresolved root causes, skipped tests, limitations and the next dependency-ordered action. Separate planned work from completed work. Do not claim a security fix, scientific validation, merge or release without exact verifiable evidence.

## Source index
- [Park worksheet acceptance target](acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md)
- [Owner delivery scope — Issue #158](https://github.com/saeed92m/ztf-classifier/issues/158)
- [Scientific evidence audit — PR #453](https://github.com/saeed92m/ztf-classifier/pull/453)
- [Security and ML stack decision — PR #454](https://github.com/saeed92m/ztf-classifier/pull/454)
- [Pillow — Issue #444 / PR #448](https://github.com/saeed92m/ztf-classifier/issues/444)
- [LightGBM — Issue #445 / PR #452](https://github.com/saeed92m/ztf-classifier/issues/445)
- [XGBoost parity — Issue #449](https://github.com/saeed92m/ztf-classifier/issues/449)
- [DR24 acquisition PR #441](https://github.com/saeed92m/ztf-classifier/pull/441)
- [DR24–ALeRCE identity diagnostic PR #446](https://github.com/saeed92m/ztf-classifier/pull/446)
- [Weak-label cohort/model/SHAP experiments PR #437, #438, #440](https://github.com/saeed92m/ztf-classifier/pull/437)



## 2026-12-28 — verified execution update

This update records work after the 2026-12-26 decision baseline. It does not change Preview 6 scope, scientific acceptance thresholds, or the frozen v0.2.0 baseline.

### 1. Security remediation — PR #456

- Exact-head downstream candidate build 52191540946 completed on Linux and Windows.
- Both platforms built candidate Pillow 13.0.0.post1+ztf.1, LightGBM 4.7.0.post1+ztf.1, and ztf-security-guard 0.1.0.
- OSV returned zero advisories for the custom downstream version strings. This is supporting metadata only; it is not proof of CVE remediation.
- Review identified that the original malformed-model tests accepted any exception and that changing token widths invalidated LightGBM tree_sizes, causing generic parser errors before the intended structural checks.
- PR #456 now uses same-width malformed values, tests both tree_sizes and serial model-loading paths, and requires the expected validation diagnostic for leaf counts, left/right child references, split features, categorical boundaries, categorical threshold indexes, and linear leaf features.
- The first strengthened run exposed a test-helper NameError; it was fixed in commit fd346616dba72da2ad862e8f98a2a685a8c0c6ee. New security and CI runs 52282394398 and 52282394567 are pending.
- No production lockfile, main-branch dependency, release, or LightGBM model-comparison requirement has changed. Promotion remains blocked pending exact-head Linux/Windows validation, sanitizer/fuzz evidence, advisory-to-patch proof, durable distribution, SBOM/provenance and full project CI.

### 2. XGBoost cross-platform training — PR #458

- The matched-environment diagnostic confirms that GCC and MSVC produce different std::bernoulli_distribution row masks and std::shuffle feature permutations from the same seed. The underlying random-engine streams are not the only source of variation; standard-library distribution/shuffle behavior differs.
- Earlier controls with row and feature sampling disabled still showed tree-dump differences while producing identical or near-identical predictions. This means sampling is a dominant cause, but not the complete explanation.
- Added a no-sampling tree_method=exact control for Linux and Windows in commit 5e8881353f325ed5971fb2b494c71f3dcd42bd7a. This is designed to distinguish histogram-method differences from residual compiler/runtime or tie-breaking effects. The new comparison is still running.
- Canonical Linux training remains a candidate operational policy, not a closed scientific root cause. Windows and Linux inference of the same immutable model artifact remain a separate compatibility requirement.
- No frozen model, feature, split, threshold, or production training policy has been changed.

### 3. CPVS 11,602-object discrepancy — issue #170

- Re-downloaded retained workflow artifact 11935357767 from run 38635891449.
- Recomputed ZIP SHA-256: 346cd0a22d1490c9d3c5f6ff290ca2377e1c5458895c0c0d4b616b0708630c36, matching the retained inventory.
- Recomputed parent metadata: 781,602 unique numeric Seq IDs. Recomputed candidate set: 741,786 unique SourceID values. All candidates are contained in the parent set; 39,816 parent IDs are not selected.
- These counts are parent-versus-candidate containment checks. They do not establish published-membership false positives or false negatives.
- The archive still lacks the raw parent Table2 ZIP, complete Table4 membership rows, and full name-to-Seq crosswalk. The stored historical membership audit cannot be independently recomputed from the retained archive.
- Official VizieR schema suggests a possible bounded two-column crosswalk route (table2.ID,Seq and table4.ZTF,ID), but the numeric ID equivalence is unverified. The historical audit explicitly used normalized ZTF names and did not use Table4.ID as the join key.
- CDS GTCU requires compliance with the dataset-specific licence. The retrieved Table4 ReadMe refers to CDS usage and the catalogue record did not expose a populated licence value. Commercial reuse and redistribution remain unresolved. No new Table2/Table4 data were downloaded.
- No root cause, selector change, or baseline change is claimed. CPVS remains a separate P0 scientific-validation workstream and remains outside Preview 6 WKS scope.

### 4. Scientific Validation Workbench — issue #414

- Current main contains POST and GET /v1/scientific-validation/source-probe, Workbench Run source probe and Refresh probe status controls, and status polling.
- Tests cover bounded sources, response-size and redirect restrictions, execution, authentication, failure reporting, restart recovery, and Workbench endpoint/control contracts.
- This is source-level evidence only. The source probe records reachability and hashes; it does not create an approved labelled cohort or run the scientific benchmark.
- The exact Preview 6 Windows installer has not been shown to contain this implementation. Packaged Windows execution and evidence persistence remain NOT VERIFIED. Issue #414 stays open.

### 5. Release and acceptance boundary

- Latest published Windows desktop pre-release remains desktop-v0.1.0-preview.5; no Preview 6 release has been published.
- The current PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json still requires all 15 WKS claims and does not treat scope inclusion as evidence.
- WKS-02 approved labelled data and WKS-05 XGBoost/LightGBM comparison remain blocked. Calibration, abstention, anomaly detection, independent evaluation and model-bound SHAP evidence are not established for a Preview 6 cohort.
- No PR was merged, no release was published, and no scientific acceptance threshold was weakened by this update.

**Disposition:** security remediation, XGBoost training parity, CPVS membership reconstruction, and exact Preview 6 package acceptance remain open. Continue with bounded, reproducible diagnostics and preserve all fail-closed gates.



### 6. 2026-12-28 follow-up verification

- Security run 52282394398 completed and failed on both Linux and Windows. The remaining failure was in the test fixture, not an observed parser rejection: the fixture helper required every serialized `leaf_features=` entry to be populated. The linear-tree model contains valid empty entries for leaves without fitted linear terms.
- A focused follow-up was committed as `271aebcb889dda0898623d6093cfd09de57713c3` on branch `security/linear-leaf-fixture-20261228`, in draft PR #459. It preserves empty entries, requires at least one populated entry, and mutates populated indices only. The expected `leaf_features out of range` diagnostic remains required. Exact-head CI run 52291562548 was queued/in progress at the time of this update; the security wheel workflow result is not yet verified.
- CI run 52282394567 on the PR #456 head passed format, lint, cumulative lifecycle, test suite, runtime smoke tests, and package build. Dependency Audit failed because the main-branch environment still contains Pillow 13.0.0 (CVE-2026-137940) and LightGBM 4.7.0 (CVE-2026-92786). The CI gate therefore failed. This is expected evidence that the production dependency set has not been remediated; do not suppress these findings.
- XGBoost run 52281789015 completed successfully. The C++ probe confirmed identical raw engine streams but different row masks and feature permutations across GCC/libstdc++ and MSVC STL. The no-sampling exact control had zero label mismatches and maximum probability delta approximately 1.49e-8, while tree-dump difference fraction remained approximately 0.01911. The no-sampling single-thread histogram control had the same structural difference fraction. Exact method therefore did not remove the residual tree-structure difference.
- Artifact-integrity note corrected: the text `digest-mismatch: error` in the workflow log is the configured download policy, not a reported mismatch. For the inspected artifacts, downloaded SHA-256 values matched the expected digests. The comparison-report artifact 18044103370 also has matching upload-log and GitHub API digest `c71deb03dd3088fc64ec1324d6927f4791412aa359a0f09bf64ffe8bb8bd4638`.
- Comments recording the security follow-up and artifact-digest correction were added to PR #456 and PR #458. No PR was merged and no main-branch or frozen-baseline change was made.
