# Think-Tank Review — LightGBM and Preview 6 Experiment Pipeline

**Date:** 2026-12-04  
**Scope:** Phase Alpha, WKS-04 through WKS-10, with supporting WKS-03 controls  
**Decision status:** Engineering implementation started; scientific training remains BLOCKED  
**Protected baseline:** v0.2.0 and the accepted Preview 5.5 UI

## 1. Review method

This is a documented, role-based review using the project's 16-role think-tank framework. It is not a claim that external specialists participated or endorsed the decisions.

The review considered these roles:

- Time-domain astronomy and variable/transient astrophysics: class meaning, source identity, and scientific claim limits.
- ZTF data and cross-match specialists: DR24 release semantics, filter/field/quadrant identity, and source provenance.
- Time-series statistics: irregular sampling, grouped validation, calibration, and uncertainty.
- ML science: fair XGBoost/LightGBM comparison and model-selection controls.
- Benchmark and independent validation: leakage, untouched test data, class support, and confidence intervals.
- Astroinformatics and scientific software architecture: immutable inputs, feature contracts, and reproducibility.
- MLOps, QA, security, and red-team review: hash-bound approval, deterministic execution, failure modes, and fail-closed behavior.
- Product and scientific documentation: Preview 6 claim scope and clear limits.

## 2. Decisions

### 2.1 LightGBM

**Decision: implement LightGBM as a second experimental model family. Do not replace XGBoost.**

Reasons:

1. The repository already pins LightGBM, but it has no separate Preview 6 LightGBM training path.
2. A second tree-boosting implementation gives a useful algorithmic comparison. It does not prove that either model is scientifically better.
3. Both models must use the same approved cohort, taxonomy, feature schema, grouped fold assignments, random seed, metric definitions, and evaluation boundary.
4. Hyperparameter selection must use training and validation data only. Calibration data must fit calibration methods only. The independent test set must remain untouched until the experiment is locked.
5. The old XGBoostTrainingEngine remains the frozen v0.2.0 engine. Its historical row-level StratifiedKFold behavior must not be silently changed.

The new Preview 6 engine therefore uses explicit class order, source-group-aware stratified folds, deterministic CPU settings, and a hash-bound training gate. LightGBM and XGBoost are separate configurations over the same split contract.

### 2.2 Preview 6 feature and experiment pipeline

**Decision: keep the 42-feature v0.2.0 path and the 56-slot DR24-native path separate.**

The 56-slot path is experimental. It must not be renamed, truncated, imputed into, or passed to the frozen 42-feature model.

The target pipeline is:

1. Acquire source-native DR24 observations and retain the original identifiers.
2. Record source release, query, schema, timestamp semantics, and input hashes.
3. Preserve raw rows. Produce normalized observations as a separate versioned output.
4. Run quality-control diagnostics without deleting source rows silently.
5. Extract the experimental DR24-native feature vector under a versioned schema.
6. Validate feature definitions, units, eligibility, numerical references, missingness, and repeatability.
7. Resolve source identity and assign one stable group ID per astrophysical source. Keep ambiguous and unmatched records separate.
8. Freeze the source, taxonomy, feature-schema, cohort, and group-split manifests.
9. Compare XGBoost and LightGBM on identical object-grouped folds.
10. Fit calibration on a dedicated calibration partition.
11. Set abstention thresholds on validation/calibration data under a predeclared policy.
12. Evaluate OOD and astrophysical anomaly detection as separate claims.
13. Bind SHAP explanations to the exact model and feature-schema hashes.
14. Evaluate once on an untouched independent test cohort and publish limitations with the results.

The new code implements grouped splits, paired XGBoost/LightGBM OOF comparison and the model-selection gate. It does not claim that all pipeline stages exist or have passed.

### 2.3 Leakage control

The new split builder requires:

- A unique sample identifier for every input row.
- A non-empty source-group identifier.
- One target class per source group.
- At least n_splits independent groups per class.
- Every declared class in each training and validation fold.
- No source group in both sides of a fold.
- Deterministic sorting, random seed, and a canonical SHA-256 split digest.

A fold that cannot satisfy these rules is rejected. It is not repaired by moving records or weakening the class-coverage rule.

### 2.4 Training authorization

The new OOF runner accepts only a dataset declared as TRAINING_MODEL_SELECTION_ONLY. Calibration and independent-test cohorts remain separate and are referenced by their own locked manifest hashes. The runner refuses to fit unless its manifest explicitly approves:

- cohort;
- data rights;
- source identity;
- taxonomy;
- split protocol;
- calibration split lock;
- independent test lock;
- Project Owner training authorization.

It also requires SHA-256 values for the source dataset artifact, canonical dataset content, source manifest, ordered feature schema, taxonomy, split manifest, calibration manifest, and independent-test manifest. The runner recomputes the canonical content, feature-schema, taxonomy and split digests and compares them with the approved manifest.

**Current decision: no astronomical cohort is approved. No Preview 6 model has been trained.** Synthetic data are used only in unit tests to test software behavior.

## 3. Compute policy

The current scientific plan specifies CPU-only computation. The implementation follows that policy:

- XGBoost uses tree_method=hist and device=cpu.
- LightGBM uses deterministic CPU execution and one thread by default.
- No CUDA, OpenCL, GPU dependency, or remote GPU workflow is enabled.

Known hardware context:

- Laptop: Intel UHD 620.
- Desktop: GTX 1050 Ti, 4 GB VRAM.
- Optional hosted resource: MoLab RTX 6000, 96 GB VRAM.

The available RTX 6000 is not a reason to use GPU training now. The current datasets are bounded and the immediate work is source qualification, feature validation, and leakage-safe experiment design. A GPU path may be considered only after a measured workload shows a material benefit and the compute plan is reviewed. No GPU use or cost is authorized by this decision.

## 4. CI skip review

The CI run 47354306773 completed with 890 passed, 14 skipped, and 9 warnings. The JUnit artifact 15853235009 was downloaded and inspected.

The 14 skips have these causes:

| Count | Tests | Cause | Disposition |
|---:|---|---|---|
| 3 | Feature-pipeline parity, offline feature reproduction, raw-dataset validation integration | Required frozen benchmark artifacts or raw detection cache are not present in the clean CI checkout | Expected for a data-free repository checkout; run in a controlled artifact-backed validation job before scientific acceptance |
| 3 | DR24 live API, batch live parity, deterministic browser UI integration | Explicit environment opt-in is required; external HATS or browser work is not run in the default unit-test job | Keep opt-in; run the appropriate dedicated workflow when the corresponding source or UI contract is in scope |
| 7 | Legacy production-inference tests | The legacy v1.0 artifact or shared model inputs are unavailable | Do not fabricate or commit model data. Keep visible; they do not validate a new Preview 6 model. Revisit only if the deferred legacy artifact is recovered under a separate scope decision |
| 1 | Zubercal DR20 live adapter parity | Explicit live-test opt-in is required | Keep opt-in; not a current Preview 6 acceptance result |

A skipped test is not a pass. The three data-dependent tests remain evidence gaps for WKS-03/WKS-04. The live DR24 test also remains a WKS-01/WKS-03/WKS-04 evidence gap until a bounded source-backed run is attached to the exact candidate build.

The Windows workflow run 47354306746 also skipped its bounded live DR24 smoke because that step runs only on an explicit workflow_dispatch with run_heavy=true. This was intentional. Its installer-upload step skipped because the PR branch name is not in the workflow's allow-list. The Windows build and silent install/uninstall tests passed on the hosted runner, but no Windows installer artifact was uploaded by this run. The separate pre-release job correctly remained skipped.

## 5. CI warning review

The 9 warning events fall into five source categories:

1. **Starlette deprecation:** the installed Starlette TestClient warns that using httpx is deprecated and recommends httpx2. The project already declares httpx2 in the optional development dependencies, but the current CI lock installs httpx. This is a dependency-lock alignment issue, not a current test failure. Do not change the lock until the exact Starlette/httpx2 combination is resolved and tested.
2. **NumPy sample standard deviation:** two warnings occur when the cross-band diagnostic computes sample standard deviation for a band with one valid observation. The intended result is already NaN; the warning is avoidable. This branch now returns NaN directly for fewer than two observations. It preserves the feature value and adds a regression test that checks the path is warning-free.
3. **Astropy Lomb–Scargle false-alarm probability:** runtime warnings arise in high-power synthetic fixtures during the Astropy false-alarm calculation. Do not blanket-suppress them or change the frozen v0.2 feature definition. Keep the issue visible until the returned FAP behavior is checked against an independent numerical reference.
4. **Scikit-learn single-class balanced accuracy:** two warning events came from two single-class folds in the historical evaluator. balanced_accuracy_score builds an internal confusion matrix for those folds. This branch computes the same macro recall over the labels present in y_true in both the historical evaluator and the benchmark runner. It removes the warnings without changing the metric definition for those folds. A regression test checks the historical fold result.
5. **No other warning category was reported by the captured test log.**

The NumPy and single-class metric warnings have output-preserving corrections in this branch. The Starlette and Astropy warnings remain open. No broad warning filter is acceptable.

## 6. Implementation in this branch

Added:

- src/ztf_classifier/models/preview6_experiments.py
  - CPU-only XGBoost and LightGBM estimator factories.
  - Explicit class order.
  - Deterministic StratifiedGroupKFold split construction.
  - Source-group leakage checks.
  - Canonical SHA-256 split manifest.
  - Fail-closed training-approval manifest.
  - OOF metrics and probabilities for an approved cohort.
  - Paired XGBoost/LightGBM comparison that recomputes and verifies the same grouped split digest for both model families.
- tests/test_preview6_experiments.py
  - deterministic fold checks;
  - group leakage checks;
  - group-label conflict checks;
  - insufficient-group checks;
  - CPU estimator configuration checks;
  - training-gate checks;
  - synthetic-only XGBoost and LightGBM smoke tests;
  - non-finite feature rejection.
- Targeted warning fixes:
  - one-observation sample standard deviation returns NaN without a NumPy warning;
  - single-class balanced accuracy uses explicit present-class macro recall in the historical evaluator and benchmark runner.

No real source data were used. No scientific model was trained. The code still requires CI validation and review.

## 7. Remaining work and stop conditions

The following work remains required before WKS-05 can pass:

- Resolve a rights-cleared, immutable, scientifically suitable labelled cohort.
- Approve the taxonomy and source identity rules.
- Validate the 56-feature DR24 schema and independent numerical references.
- Generate and approve the final group-split manifest.
- Run a predeclared XGBoost/LightGBM comparison on the same approved cohort.
- Produce model artifacts, configuration hashes, per-class metrics, uncertainty intervals, and independent evaluation.
- Validate calibration, abstention, OOD, astrophysical anomaly detection, and SHAP as separate claims.

Do not run the new engine against ALeRCE, StarEmbed, LEAVES, BTS, or DR24 until the applicable source-specific approvals are recorded. Do not promote synthetic test results to astronomical performance claims.

## 8. Reconciliation with the submitted six-month execution worksheet

The submitted worksheet defines four phases with a total duration of six months:

| Worksheet phase | Planned duration | Intended output | Current evidence |
|---|---:|---|---|
| Phase 1 — Infrastructure, data and feature engineering | 2 months | Development environment, DR24 access, labelled subset and feature set | INCOMPLETE. Acquisition interfaces and feature code exist. DR24 source-backed smoke, label-source approval, rights, identity and 56-feature numerical validation remain open. |
| Phase 2 — XGBoost / LightGBM model | 1 month | Baseline and primary model with initial evaluation | FOUNDATION ONLY. The paired model-comparison engine is under review in PR #367. No astronomical cohort is approved and no model has been trained. |
| Phase 3 — Uncertainty, anomaly and validation | 2 months | Calibrated confidence, abstention, anomaly score and transfer report | BLOCKED. It requires a trained model, locked calibration data and an independent test cohort. |
| Phase 4 — Dashboard, documentation and commercialization preparation | 1 month | Dashboard, documentation and software-registration package | DEFERRED TO PHASE BETA. Preserve the accepted Preview 5.5 UI until scientific gates pass. |

### Dependency order — no new calendar schedule

The worksheet specifies four phases and a total duration of six months: 2 + 1 + 2 + 1 months. The acceptance manifest defines WKS-14 as documentary-only. It requires the submitted worksheet to remain the source record. It does not allow invented phase start/end months or a new internal calendar schedule.

The dependency order is:

1. Phase 1: complete DR24 access, source qualification, rights, identity, taxonomy, QC and feature validation.
2. Phase 2: compare XGBoost and LightGBM only after Phase 1 accepts a labelled cohort and split protocol.
3. Phase 3: complete calibration, uncertainty, abstention, anomaly/OOD and independent evaluation using locked cohorts.
4. Phase 4: complete dashboard, documentation, packaging and commercialization preparation after the scientific gates. This work is deferred until Phase Alpha is accepted.

Engineering work on the model-comparison foundation may run in parallel with Phase 1. Model fitting may not.

### Worksheet findings and required documentary treatment

1. The original month-by-month schedule table is blank. It does not show start/end months or task overlap. Preserve this fact in the record; do not fill in invented months.
2. The worksheet repeats a six-month duration in its month columns. Record this as a worksheet limitation. Do not replace it with an invented Gantt chart.
3. The four phase durations sum to six months, but the worksheet does not state a project start date or calendar deadlines.
4. List the DR24 observation source and labelled training source separately. DR24 observations do not, by themselves, provide supervised labels.
5. Make the Phase 2 model output conditional on Phase 1 scientific acceptance. A model implementation or synthetic software test is not a trained scientific model.
6. Name separate calibration and independent-test datasets for Phase 3. Do not use the same cohort for calibration and final evaluation.
7. Phase 4 is deferred in execution order, not removed from final Preview 6 scope. The acceptance manifest keeps all 15 work-package claims in scope.

The submitted worksheet is a six-month target plan, not evidence that the work is complete. Current work remains in Phase 1. Phase 2 has a software foundation only. This review records the worksheet as supplied and does not create calendar dates.

## 9. WKS status after this review

| Work package | Current status | Verified position |
|---|---|---|
| WKS-01 — DR24 data access | NOT_VERIFIED | Acquisition interfaces exist. The bounded live DR24 smoke was skipped in the reviewed Windows run. |
| WKS-02 — labelled source, provenance, rights and taxonomy | BLOCKED | ALeRCE structure audit completed with STRUCTURE_VALID_REVIEW_REQUIRED. Training approval remains NOT_GRANTED. Other candidate sources are not approved. |
| WKS-03 — preprocessing and QC | NOT_VERIFIED | QC and preprocessing code exist. Three artifact-backed integration tests skipped because benchmark/raw caches were absent. |
| WKS-04 — scientific features | NOT_VERIFIED | Frozen 42-feature baseline is preserved. The 56-slot DR24 path is experimental; independent numerical and source-backed validation is incomplete. |
| WKS-05 — leakage-safe training and model comparison | BLOCKED | A separate grouped XGBoost/LightGBM engine is implemented in PR #367. It has not yet passed the current CI run, and no approved astronomical cohort exists. |
| WKS-06 — calibration and uncertainty | BLOCKED | No Preview 6 model and dedicated calibration cohort are approved. |
| WKS-07 — abstention | BLOCKED | No Preview 6 selective-prediction thresholds or coverage-risk evaluation exist. |
| WKS-08 — independent anomaly/OOD detection | BLOCKED | OOD and astrophysical anomaly remain separate claims; no independent evaluation is accepted. |
| WKS-09 — SHAP explainability | BLOCKED | No model-bound Preview 6 SHAP validation package exists. |
| WKS-10 — independent evaluation | BLOCKED | No independent labelled test cohort is approved. |
| WKS-11 — desktop application | DEFERRED_BETA | Hosted Windows build evidence exists, but target-machine acceptance remains open. |
| WKS-12 — API and batch processing | DEFERRED_BETA | Existing bounded API evidence does not establish a validated Preview 6 classifier API. |
| WKS-13 — scientific reports and exports | DEFERRED_BETA | Manuals exist; model-backed classification, anomaly and explanation reports are not accepted. |
| WKS-14 — worksheet traceability | DOCUMENTARY_ONLY | The submitted four-phase worksheet has been reviewed. Preserve it and record deviations; do not invent dates or a replacement schedule. |
| WKS-15 — packaging and release documentation | DEFERRED_BETA | Existing packaging evidence is partial. Final release notes and scientific acceptance remain open. |

WKS-11, WKS-12, WKS-13 and WKS-15 are deferred until Phase Alpha passes. They remain in final Preview 6 scope. WKS-14 is documentary-only. No WKS item is accepted as complete. A passing software workflow cannot promote a scientific work package to PASS.

## 10. Review conclusion

The LightGBM implementation gap is addressed at the software-foundation level. The Preview 6 experiment pipeline now has a separate, group-leakage-controlled, CPU-first model-comparison foundation. This is not a complete scientific pipeline and does not clear WKS-05.

Phase Alpha remains BLOCKED by source qualification, label/identity approval, feature validation, and independent evaluation. Preserve the v0.2.0 baseline and the fail-closed acceptance gate.
