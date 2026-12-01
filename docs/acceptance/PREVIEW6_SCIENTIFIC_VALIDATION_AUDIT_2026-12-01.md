# Preview 6 Scientific Validation Audit — 2026-12-01

**Controlling worksheet:** AP-02-140503  
**Audited source revision:** `2a44dda717bd51eea4352f3dc974081a67cc9660`  
**Branch state at audit:** `main`  
**Overall scientific status:** **NOT VERIFIED — Phase 1 demonstrator only**

## 1. Executive finding

Preview 6 is an experimental DR24 acquisition and feature-analysis demonstrator. It is not a validated astronomical classifier.

The official worksheet describes a broader product: labelled data, preprocessing, feature engineering, XGBoost/LightGBM classification, calibrated confidence, uncertainty, abstention, anomaly detection, explainability, independent evaluation, API, dashboard and reports.

Section 2-10 of the worksheet also says that capabilities which are not implemented or validated must remain in the development plan. The current Preview 6 scope follows that rule. It claims only bounded Phase 1 functions. It does not satisfy the full end-state product described by the worksheet.

Do not describe Preview 6 as a scientifically validated classifier.

### Direct reading of the official worksheet

The controlling DOCX does not number its requirements WKS-01 through WKS-15. Those IDs are internal project traceability aliases used by the repository evidence matrix. The official acceptance basis is the actual worksheet sections below.

| Official section | Required product outcome | Current evidence-based status |
|---|---|---|
| 2-4 — Idea summary | ZTF light-curve analysis and classification; candidate prioritization; rare/anomalous candidate detection; confidence and uncertainty; abstention when evidence is insufficient; CPU-oriented delivery | **NOT MET as a complete product claim.** Preview 6 provides bounded raw-data analysis and experimental features only. It does not classify, prioritize candidates, validate anomalies, calibrate confidence or abstain. |
| 2-5 — Final product applications | Automated analysis, observing-candidate prioritization, rare-object discovery support, research reports, specialist services, installable software and dashboard | **PARTIAL.** Data exploration, raw exports and a Windows workbench exist. Scientific ranking, classification and anomaly claims are not validated. |
| 2-6 — R&D complexity | QC/features for irregular and gapped light curves; imbalance/leakage-aware classifiers; calibration and uncertainty; abstention; anomaly detection and SHAP; independent generalization; maintainable software | **PARTIAL.** DR24 QC and feature engineering are experimental. Model, calibration, abstention, anomaly, SHAP and independent generalization evidence is absent. |
| 2-7 — Innovation | Demonstrable advantage from calibrated confidence, uncertainty management and abstention; comparative evidence against existing tools | **NOT VERIFIED.** No controlled comparison establishes a technical advantage. |
| 2-10 — Build and execution method | Public labelled data; preprocessing/features; XGBoost/LightGBM; Macro-F1/confusion matrix; calibration/conformal prediction; abstention; anomaly/SHAP; independent and temporal evaluation; versioned provenance; API, batch and reports | **PARTIAL.** DR24 acquisition and experimental features exist. The labelled training cohort and all model-level validation outputs remain open. CPVS is explicitly an open validation issue until its cause is determined. |
| 4-1 — Four phases / six months | Phase 1: environment, DR24 access, labelled subset, features. Phase 2: baseline and main model. Phase 3: calibrated confidence, abstention, anomaly score and transferability report. Phase 4: live dashboard, documentation and software-registration preparation | **PHASE 1 NOT COMPLETE; PHASES 2–4 NOT COMPLETE.** Phase 1 lacks an accepted labelled subset. Preview 6 covers only part of Phase 1. |
| 4-2 — Schedule | Assign the four phases to months within the six-month plan | **INCOMPLETE IN THE SUBMITTED DOCX.** The duration row states six months, but the month-by-month schedule grid is blank. |

The worksheet's Phase 1 output explicitly includes a labelled subset. Therefore, describing Preview 6 as a completed Phase 1 would be inaccurate while WKS-02 remains unresolved. Use “partial Phase 1 demonstrator” only.

## 2. Exact-revision engineering evidence

All six workflows below completed on the audited main commit:

| Workflow | Run | Result |
|---|---:|---|
| CI | [46687159943](https://github.com/saeed92m/ztf-classifier/actions/runs/46687159943) | SUCCESS |
| CodeQL | [46687159962](https://github.com/saeed92m/ztf-classifier/actions/runs/46687159962) | SUCCESS |
| Product Scope Audit | [46687159952](https://github.com/saeed92m/ztf-classifier/actions/runs/46687159952) | SUCCESS |
| DR24 Batch Workbench UI Contract | [46687159988](https://github.com/saeed92m/ztf-classifier/actions/runs/46687159988) | SUCCESS |
| Windows Desktop Preview Build | [46687159964](https://github.com/saeed92m/ztf-classifier/actions/runs/46687159964) | SUCCESS |
| Scientific Validation | [46687160613](https://github.com/saeed92m/ztf-classifier/actions/runs/46687160613) | SUCCESS as a workflow; source-backed jobs were skipped |

The CI test job reported **843 passed, 14 skipped, 9 warnings, and 82% coverage**. This is engineering test evidence. It is not a scientific model evaluation.

The Scientific Validation run skipped these jobs:
- Execute DR24 and ALeRCE source-backed evidence.
- Source provenance acquisition and scientific gate readiness.
- Verify immutable historical ALeRCE reference.

The Windows build skipped its live DR24 smoke step and its publication job. A green parent workflow does not convert skipped jobs into passes.

## 3. Windows artifact audit

Artifact: `ztf-classifier-windows-preview-2a44dda717bd51eea4352f3dc974081a67cc9660`  
Artifact ID: `15509482505`

Independent package checks:
- All **9/9** entries in `SHA256SUMS.txt` matched.
- Installer SHA-256: `59bd68d837e980843e30cde9f1ccdfcbf076773afb12509007e0ef164a2b8413`
- Archive SHA-256: `515ef8c80210c38773b3d706326ce42ea620abdbcb75c04b7c4c38a3c44dcdd5`
- Build manifest source commit matches the audited commit.
- Build manifest records `dr24_live_smoke_status: NOT_RUN`.
- No `dr24-live-smoke.json` or `preview6-runtime-evidence-manifest.json` is present in this candidate artifact.

The runtime evidence manifest is generated by the gated publication job. It is not generated by the ordinary candidate build. Do not state that it is present in a candidate package.

The installer is unsigned and checksummed. The Windows install, launch, GUI smoke and uninstall checks ran on a hosted Windows runner. A clean Park target-machine acceptance test is not recorded.

## 4. Worksheet claim status

| WKS | Requirement | Audit status | Evidence gap |
|---|---|---|---|
| WKS-01 | Public ZTF DR24 ingestion and provenance | PARTIAL | A prior PR #329 head live smoke passed for three pinned OIDs (417 epochs) with matching payload hashes. The current audited main commit has no exact-commit live smoke report. User-supplied screenshots show a two-OID retrieval, but the raw JSON was not part of this repository audit. |
| WKS-02 | Traceable public labelled data | PARTIAL — NOT ACCEPTED | The frozen 150-object v0.2 ALeRCE benchmark exists, but its stored label_probability is only 0.5000–0.5022; no row reaches the configured 0.90 primary threshold. The raw ALeRCE cache and declared input manifest are absent. It is not an accepted high-confidence cohort. LEAVES DR1 remains conditional; source composition, conflicting labels, upstream rights and identity association need resolution. |
| WKS-03 | Preprocessing and quality control | PARTIAL | The two QC policies have tests and explicit definitions, but remain experimental and are not model-approved. |
| WKS-04 | Scientific feature engineering | PARTIAL | The 56-slot DR24-native schema has synthetic numerical-reference tests. A prior PR #329 head live feature smoke passed for three pinned OIDs, but exact-commit evidence on the audited main SHA and broader real-data validation are missing. It is not the frozen 42-feature v0.2 schema. |
| WKS-05 | XGBoost/LightGBM classifier | PARTIAL — EXPLORATORY ONLY | A separate 5×5 repeated-stratified comparison ran on the 150-object v0.2 ALeRCE reference-label table. LightGBM Macro-F1 was 0.5310 ± 0.0894 and XGBoost 0.5183 ± 0.0803. These are low-confidence reference-label agreement scores, not astrophysical accuracy. The experiment uses 42 v0.2 features, not the 56-slot DR24 schema, and is not integrated into Preview 6. |
| WKS-06 | Calibrated confidence and uncertainty | NOT VERIFIED | No DR24 model calibration report or held-out reliability results. |
| WKS-07 | Abstention | NOT VERIFIED | No end-to-end DR24 abstention policy or coverage-risk evaluation. |
| WKS-08 | Scientific anomaly detection | NOT MET | No distinct anomaly method with independent evaluation. OOD is not a substitute. |
| WKS-09 | Explainability / SHAP | NOT VERIFIED | No accepted-model SHAP outputs or stability checks. |
| WKS-10 | Independent leakage-aware evaluation | NOT VERIFIED | No independent labelled evaluation report with object/source-group separation. |
| WKS-11 | Installable application and dashboard | PARTIAL | Hosted Windows build/install/GUI/uninstall passed. Clean target-machine acceptance and the full scientific workflow are not verified. |
| WKS-12 | API and batch processing | PARTIAL | Bounded raw retrieval is implemented. A validated batch-to-model pipeline is not evidenced. |
| WKS-13 | Reports and exports | PARTIAL | Raw JSON and feature-report infrastructure exist. Prediction, anomaly and explanation reports are not evidenced. |
| WKS-14 | Four-phase delivery plan | NOT COMPLETE | Required outputs for all four worksheet phases are not evidenced. |
| WKS-15 | Documentation and commercialization preparation | PARTIAL | Manuals and demonstrator brief exist. Publication remains NO-GO; distribution terms, shipped dependency rights and target-machine acceptance remain open. |

### Preliminary v0.2 model experiment — not acceptance evidence

A separate exploratory workflow completed:
- Run: [46713799796](https://github.com/saeed92m/ztf-classifier/actions/runs/46713799796)
- Artifact: `15522433496`
- Experiment commit: `264d4019b33876b413f7ec169ffe2c1eff65ffb1`
- Dataset SHA-256: `53bbe20bf18bbf955d80563200b06dcc20f9aab94edc5553259a54e1ff7e00f5`
- 5 folds × 5 repeats; 25 splits per model; no hyperparameter search.

| Model | Accuracy | Macro-F1 | Log loss | Multiclass Brier |
|---|---:|---:|---:|---:|
| Uniform chance | 0.0667 ± 0.0385 | 0.0572 ± 0.0366 | 2.7081 | 0.9333 |
| XGBoost | 0.5547 ± 0.0827 | 0.5183 ± 0.0803 | 1.5277 ± 0.1374 | 0.6358 ± 0.0491 |
| LightGBM | 0.5667 ± 0.0903 | 0.5310 ± 0.0894 | 1.4011 ± 0.2018 | 0.5883 ± 0.0737 |

The 150 labels have `label_probability` from 0.5000 to 0.5022 (median 0.500004). The dataset config uses `probability_min=0.90`, `fallback_probability=0.50` and `selection_strategy=historical_full_requery`; the historical strategy checks the primary threshold, then performs its final acquisition at the 0.50 fallback threshold. The resulting cohort is not high-confidence.

The table contains 1,612 missing feature cells out of 6,300 (25.6%). The raw ALeRCE cache and declared input manifest are absent. The experiment measures agreement with ALeRCE reference labels only. It does not establish independent accuracy, DR24 transfer, physical-source separation, temporal generalization, calibration, abstention, anomaly detection or SHAP. No model artifact was saved.

The first experiment artifact used `argmax` on uniform probability vectors for the chance baseline. That tie-breaker was incorrect. It was discarded. Run 46713799796 is the corrected experiment; it uses sampled predictions for the uniform-chance classifier.

This experiment does not complete worksheet Phase 2. It is not a DR24-native model and must not be integrated into Preview 6.

## 5. DR24 scientific contract review

The current DR24 feature code and documentation preserve important source semantics:

- `hmjd` remains HMJD. It is not renamed to geocentric MJD.
- `mag` remains the DR24 native AB magnitude calibrated for source colour g-r = 0.
- `clrcoeff` is recorded but not applied.
- Raw epochs are not modified.
- A feature request is restricted to one OID, filter, field and quadrant.
- The feature schema supports filters g and r. It rejects i-band input.
- No cross-OID grouping or physical-source identity inference is performed.
- Classification remains `NOT_EVALUATED`.

IRSA documents HMJD as HJD - 2400000.5 at exposure midpoint. It identifies `catflags < 32768` as likely usable and `catflags = 0` as the strict-clean choice. The code's policies follow those definitions, but the project correctly labels them experimental rather than production-approved.

The feature tests use synthetic light curves and direct numerical calculations. They test implementation consistency. They do not prove scientific performance on a representative DR24 population.

## 6. Protected baseline and separate open research issues

The v0.2.0 baseline must remain unchanged:
- 150 benchmark objects.
- 15 ALeRCE reference classes.
- 10 objects per class.
- 42 frozen features.
- Original production model artifact remains unavailable for independent authentication in the current repository evidence.

The DR24-native 56-feature schema must not be coerced into the v0.2 model input.

The CPVS membership discrepancy remains unresolved. The official worksheet says to track it as an open scientific-validation topic until its cause is determined. The current Preview 6 scope decision keeps that reconstruction outside the Phase 1 delivery path. These statements are compatible only if the issue remains recorded as open and is not presented as solved or as a Preview 6 release gate.

## 7. Required next actions

1. Run the bounded live DR24 smoke on the exact main revision used for the next candidate build. Capture payload hashes, feature hashes and report provenance.
2. Inspect the user's raw JSON export if it is supplied. Validate schema, OID membership, epoch counts, filter/field/quadrant identity and payload hashes.
3. Qualify a labelled public dataset before training. Pin source bytes, version, taxonomy, label provenance, rights and exclusions. Keep ambiguous and unmatched identities explicit.
4. Only after WKS-02 passes, train a separately versioned XGBoost/LightGBM model. Do not replace or relabel the frozen v0.2.0 baseline.
5. Evaluate class-wise metrics, calibration, uncertainty, abstention, anomaly detection and SHAP separately.
6. Run independent object/source-group-aware evaluation. Record dataset, model, feature schema, split, code and output hashes.
7. Complete the Park target-machine install and end-to-end acceptance test.
8. Generate the runtime evidence manifest only through the exact-commit gated release workflow. Keep publication NO-GO until all release confirmations and rights checks pass.

## 8. Final disposition

**Preview 6: NOT READY for scientific-classifier acceptance.**

**Preview 6 partial Phase 1 demonstrator: useful, but not Phase 1 complete under worksheet Section 4-1.**

The engineering workflows and installer are real. The DR24 data and feature path is experimental. The accepted Phase 1 labelled subset is missing. The classifier, calibration, abstention, anomaly detection, explainability and independent evaluation claims are not validated. The Section 4-2 month-by-month schedule in the submitted worksheet is also blank.

No model prediction or scientific discovery claim is supported by this audit.
