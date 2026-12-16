# ZTF Classifier — Preview 6 Park Demonstrator Readiness Brief

- **Date:** 2026-12-16
- **Worksheet:** AP-02-140503, submitted 10-page application worksheet
- **Release profile:** `FULL_WORKSHEET_DEMONSTRATOR`
- **Product candidate:** Windows Desktop `0.1.0-preview.6`
- **Readiness:** **DRAFT — NO-GO**
- **Purpose:** Evidence-based status for project-owner and Park preparation. This is not an acceptance certificate and does not claim that the 15 worksheet items are complete.

## 1. Executive status

The current main commit `f49b06ea78dbbf0be5246ccc769bf0f9c1c7c2cc` produced a Windows Preview 6 build in workflow [49747410369](https://github.com/saeed92m/ztf-classifier/actions/runs/49747410369). The hosted Windows job passed runtime checks, bounded live DR24 acquisition, frozen self-test, WebView2 GUI smoke, User Manual and Quick Start generation, installer build, silent install, installed-app self-test and GUI smoke, silent uninstall, and user-data preservation. The build artifact is [16975941205](https://github.com/saeed92m/ztf-classifier/actions/runs/49747410369/artifacts/16975941205), ZIP SHA-256 `137232b1df245355eedcbb0485d9277fe663630c4103ce501202e791a400126b`. The installer SHA-256 is `4dab689c781ff85fc4ae14d5fb85811f47c77e5ec63ee7674360b0cc8a42c1be`. The build manifest records `UNSIGNED_CHECKSUMMED`; the publication job was skipped. This is a hosted-runner build artifact, not a published release or clean Park target-machine acceptance.

A bounded DR24 acquisition diagnostic has also passed cross-run checkpoint restoration:

- 200/200 OIDs returned; zero missing OIDs.
- 20/20 checkpoints restored.
- 21,365 epoch rows.
- Catalog query count and attempts remained at 20; resume issued no new catalog queries.
- Summary, QC and normalized epoch hashes match the original acquisition.
- The source snapshot remains `NOT_ATOMIC_ACROSS_LIVE_BATCH_READS`.
- Scientific status remains `COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL`.

This is acquisition and checkpoint-reproducibility evidence. It does not approve a labelled cohort, validate a model, or complete the full DR24 workflow in the installed application.

Main-commit CI run [49747410429](https://github.com/saeed92m/ztf-classifier/actions/runs/49747410429) completed with **882 passed, 14 skipped, 0 failed**; the inspected coverage XML reports **81.85% line coverage**. The 14 skips are material: 3 collection-level tests lack frozen feature/raw-cache inputs; 7 production-inference tests lack the legacy v1.0 model artifact or shared model inputs; 4 optional integration tests were not enabled. The separate Windows workflow did run its bounded DR24 live smoke. Scientific Validation run [49747410339](https://github.com/saeed92m/ztf-classifier/actions/runs/49747410339) passed the benchmark/lifecycle contract job, but source-provenance acquisition, DR24/ALeRCE source-backed evidence execution, and immutable historical ALeRCE verification were skipped. These are engineering and bounded runtime results, not full scientific validation.

A read-only audit of Git tag `v0.2.0` found the 150-object, 15-class, 42-feature benchmark dataset, feature schema, model configuration and evaluation tables. It did **not** find a serialized XGBoost model artifact in the tag tree. The GitHub `v0.2.0` release has no release assets. The configured baseline therefore cannot currently be loaded from the public tag/release. Do not silently retrain and label a new model as the original baseline.

**Overall decision:** the current software candidate is suitable for continued engineering and controlled demonstration of implemented functions. It is not yet a stable release that satisfies all claims in AP-02-140503.

## 2. Worksheet acceptance status

All 15 items remain in scope. A status of PARTIAL or BLOCKED is not a pass.

| ID | Worksheet claim | Current status | Evidence and remaining gap |
|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | **PARTIAL** | Same-main-commit Windows smoke retrieved three pinned OIDs and 417 epochs with matching payload hashes; the two-OID batch route returned both IDs. Full ingestion, persistent user workflow and source-snapshot consistency remain unverified. |
| WKS-02 | Traceable data management and labelled public data | **BLOCKED** | No rights-reviewed, identity-adjudicated labelled cohort is approved for training. ALeRCE labels remain weak/reference labels, not independent ground truth. |
| WKS-03 | Preprocessing and quality control | **PARTIAL** | strict_clean ran on three live OIDs (377 selected of 417 returned epochs) with catflags retained in the report. Broad QC validation and complete rejection accounting remain incomplete. |
| WKS-04 | Scientific feature engineering | **PARTIAL** | DR24-native feature extraction ran on three live OIDs with input/output hashes. Classification was NOT_EVALUATED. Independent numerical reference and broad schema validation remain incomplete. |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | **BLOCKED** | No approved labelled cohort and no verified loadable production model artifact. The required model comparison and installed inference workflow are not demonstrated. |
| WKS-06 | Calibrated confidence and uncertainty | **BLOCKED** | Historical calibration reports exist, but the accepted model/cohort/calibration artifact chain and installed-product behavior are not verified. |
| WKS-07 | Abstention when evidence is insufficient | **BLOCKED** | A complete, evaluated rejection policy and its GUI/API evidence are not accepted. |
| WKS-08 | Anomaly detection | **BLOCKED** | A separate scientific anomaly method and evaluation are not accepted. An OOD score is not a substitute for anomaly detection. |
| WKS-09 | Explainability, including SHAP evaluation | **BLOCKED** | Reproducible SHAP explanations for actual accepted model outputs are not available in the installed workflow. |
| WKS-10 | Independent, leakage-aware scientific evaluation | **BLOCKED** | The approved independent object/source split, leakage audit and complete evaluation report are not available. |
| WKS-11 | Installable application and analytical dashboard | **PARTIAL** | Main-commit hosted Windows build, installer, silent install/launch/uninstall, installed self-test and GUI smoke passed. Installer is unsigned; clean Park target-machine acceptance is not recorded. |
| WKS-12 | API and batch processing | **PARTIAL** | Live single-object API (3 OIDs) and batch API (2 OIDs) passed in the same Windows build. Parity for a validated classifier workflow is not demonstrated. |
| WKS-13 | Reports and exports | **PARTIAL** | User Manual and Quick Start PDFs were generated and hashed in the main build. Scientific prediction, anomaly and explanation reports remain unaccepted. |
| WKS-14 | Four submitted phases and six-month total | **DOCUMENTARY ONLY** | Draft phase-to-evidence crosswalk added at `PREVIEW6_PHASE_TO_EVIDENCE_CROSSWALK.md`; it records the submitted durations, planned budgets and outputs, maps verified evidence and gaps, and makes no claim about actual expenditure or phase dates. Project Owner review remains required. The submitted month grid is blank; no month assignments were invented. |
| WKS-15 | Documentation and commercialization preparation | **PARTIAL** | User Manual and Quick Start were generated in the main build. API/developer, model/data rights, support/upgrade and commercialization records remain incomplete. |

## 3. What can be demonstrated now

A controlled demonstration may show only verified behavior:

1. Launch the Windows candidate and inspect the Workbench.
2. Show the scientific validation gate and its fail-closed status.
3. Show the fixed source-probe controls as provenance checks, not benchmark validation.
4. Show bounded DR24 acquisition and feature-analysis functions only where the run manifest and logs are available.
5. Show the checkpoint-resume evidence and its non-atomic snapshot limitation.
6. Show API, batch, report and export functions only for operations with recorded test evidence.
7. Show the current acceptance matrix and explain why model outputs are not yet enabled as validated scientific results.

Do not show fixture output, synthetic predictions, placeholder confidence, or OOD scores as live scientific results. Do not claim that model classification, calibrated uncertainty, abstention, anomaly detection, SHAP, or independent validation has passed.

## 4. Non-negotiable scientific controls

- Preserve the frozen v0.2.0 baseline. Do not overwrite or silently substitute its model, features, class order, taxonomy or acceptance criteria.
- ALeRCE labels are reference/weak labels, not independent astrophysical ground truth.
- Do not train on an unapproved or rights-unclear dataset.
- Keep training, calibration and independent evaluation objects disjoint. Record grouping and split hashes.
- Do not merge DR24 OIDs or filters without a validated identity/grouping rule.
- Do not use OOD score as a substitute for scientific anomaly detection.
- Do not report calibrated probabilities until calibration is fitted and evaluated on an appropriate held-out set.
- Do not report model performance from fixture tests, synthetic data or source-retrieval success.
- Keep all missing evidence and skipped tests visible.

## 5. Release gates

Preview 6 remains **NO-GO** until:

1. All 15 worksheet items have been mapped to exact, inspectable evidence.
2. The labelled cohort has source-native identity, rights and label-provenance approval.
3. The model artifact is recovered and verified, or a separately versioned reconstruction is explicitly approved and scientifically revalidated.
4. XGBoost/LightGBM comparison, calibration, uncertainty, abstention, anomaly detection, SHAP and independent evaluation pass their required tests.
5. GUI, API, batch, reporting and exports demonstrate the same accepted workflow.
6. Exact-release-commit CI, Scientific Validation, CodeQL, Product Scope Audit, Windows build and required live source-backed tests pass. Required scientific jobs must not be skipped.
7. A clean target Windows machine installation and Park demonstration are recorded.
8. Written Park evaluation/distribution terms and third-party rights review are recorded.
9. Installer, model, dataset manifest, reports, documentation and release assets have verified hashes and accurate signature/licensing statements.

No publication workflow or green CI run can override a failed scientific or product acceptance gate.
