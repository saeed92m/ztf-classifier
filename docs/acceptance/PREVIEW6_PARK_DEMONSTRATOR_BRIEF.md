# ZTF Classifier — Preview 6 Park Demonstrator Readiness Brief

- **Date:** 2026-12-17
- **Worksheet:** AP-02-140503, submitted 10-page application worksheet
- **Release profile:** `FULL_WORKSHEET_DEMONSTRATOR`
- **Product candidate:** Windows Desktop `0.1.0-preview.6`
- **Readiness:** **DRAFT — NO-GO**
- **Purpose:** Evidence-based status for project-owner and Park preparation. This is not an acceptance certificate and does not claim that the 15 worksheet items are complete.

## 1. Executive status

## Post-merge status — 2026-12-17

The current main commit is `48190b507bfb53b9d47104ae93ff874d9d17dff9`. PR #421 and PR #422 are merged. Exact-main Format Check, Lint, Cumulative Lifecycle Gate, Test Suite, Runtime Smoke, Product Scope Audit, CodeQL and DR24 Batch Workbench UI Contract passed. All eight jobs in exact-main CI run 50013512270 subsequently completed successfully. Scientific Validation passed only its benchmark/lifecycle contract; source-backed acquisition and immutable-reference jobs were skipped. Skipped jobs are NOT RUN, not PASS.

The most recent Windows build with a live DR24 smoke is run [49747410369](https://github.com/saeed92m/ztf-classifier/actions/runs/49747410369) on the parent commit `f49b06ea78dbbf0be5246ccc769bf0f9c1c7c2cc`, before #421/#422. It passed hosted Windows packaging, install, launch, installed GUI smoke and uninstall. It retrieved three pinned OIDs and 417 epochs with matching payload hashes, ran feature extraction, and kept classification `NOT_EVALUATED`. The installer is unsigned/checksummed; publication was skipped. This is not a Windows artifact built from the current main commit and not a clean Park-machine test.

PR #421 corrected the experimental diagnostic's treatment of `magerr=0`; PR #422 clarified that raw acquisition preserves flagged epochs and `strict_clean` is a feature-analysis policy. These changes do not approve production QC or satisfy a WKS item by themselves.

The repository contains a Windows desktop candidate, a WebView2 GUI, API and batch infrastructure, DR24 acquisition and feature-analysis components, and reporting/export functions. On 2026-12-16, the previous PR merge ref `7dca50dac4e739ecfef5498929b2ea544a1f0abc` passed Windows build, frozen self-test, WebView2 GUI smoke, manual generation, installer build, silent install, launch and uninstall in workflow [49743508314](https://github.com/saeed92m/ztf-classifier/actions/runs/49743508314). The live DR24 smoke and artifact upload were skipped because this was a pull-request run. The build manifest recorded `UNSIGNED_CHECKSUMMED`. That run predates this revised Park brief and is not the final main-branch candidate. The current PR head is undergoing a new exact-head CI and Windows build.

A bounded DR24 acquisition diagnostic has also passed cross-run checkpoint restoration:

- 200/200 OIDs returned; zero missing OIDs.
- 20/20 checkpoints restored.
- 21,365 epoch rows.
- Catalog query count and attempts remained at 20; resume issued no new catalog queries.
- Summary, QC and normalized epoch hashes match the original acquisition.
- The source snapshot remains `NOT_ATOMIC_ACROSS_LIVE_BATCH_READS`.
- Scientific status remains `COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL`.

This is acquisition and checkpoint-reproducibility evidence. It does not approve a labelled cohort, validate a model, or complete the full DR24 workflow in the installed application.

The latest CI test suite reported **882 passed, 14 skipped, 9 warnings, 82% coverage**. The skipped tests are material:
- 3 collection-level tests skipped because frozen feature artifacts or raw detection caches are absent.
- 7 production-inference tests skipped because the legacy v1.0 model artifact or shared model inputs are unavailable.
- 4 optional live integration tests were not enabled in that CI run.

A read-only audit of Git tag `v0.2.0` found the 150-object, 15-class, 42-feature benchmark dataset, feature schema, model configuration and evaluation tables. It did **not** find a serialized XGBoost model artifact in the tag tree. The GitHub `v0.2.0` release has no release assets. The configured baseline therefore cannot currently be loaded from the public tag/release. Do not silently retrain and label a new model as the original baseline.

**Overall decision:** the current software candidate is suitable for continued engineering and controlled demonstration of implemented functions. It is not yet a stable release that satisfies all claims in AP-02-140503.

## 2. Worksheet acceptance status

All 15 items remain in scope. A status of PARTIAL or BLOCKED is not a pass.

| ID | Worksheet claim | Current status | Evidence and remaining gap |
|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | **PARTIAL** | Bounded real-data acquisition and exact checkpoint restoration passed. Same-commit Windows live smoke and complete installed-app ingestion evidence are still required. |
| WKS-02 | Traceable data management and labelled public data | **BLOCKED** | No rights-reviewed, identity-adjudicated labelled cohort is approved for training. ALeRCE labels remain weak/reference labels, not independent ground truth. |
| WKS-03 | Preprocessing and quality control | **PARTIAL** | PR #421 rejects zero photometric uncertainty in the experimental diagnostic; PR #422 preserves raw flagged epochs and applies strict_clean only to feature analysis (40 raw / 39 selected in a regression fixture). Broad source-backed QC, full rejection accounting and installed end-to-end evidence remain incomplete. |
| WKS-04 | Scientific feature engineering | **PARTIAL** | DR24-native feature extraction exists. Full numerical reference, schema, provenance and persisted-run acceptance evidence remain incomplete. |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | **BLOCKED** | No approved labelled cohort and no verified loadable production model artifact. The required model comparison and installed inference workflow are not demonstrated. |
| WKS-06 | Calibrated confidence and uncertainty | **BLOCKED** | Historical calibration reports exist, but the accepted model/cohort/calibration artifact chain and installed-product behavior are not verified. |
| WKS-07 | Abstention when evidence is insufficient | **BLOCKED** | A complete, evaluated rejection policy and its GUI/API evidence are not accepted. |
| WKS-08 | Anomaly detection | **BLOCKED** | A separate scientific anomaly method and evaluation are not accepted. An OOD score is not a substitute for anomaly detection. |
| WKS-09 | Explainability, including SHAP evaluation | **BLOCKED** | Reproducible SHAP explanations for actual accepted model outputs are not available in the installed workflow. |
| WKS-10 | Independent, leakage-aware scientific evaluation | **BLOCKED** | The approved independent object/source split, leakage audit and complete evaluation report are not available. |
| WKS-11 | Installable application and analytical dashboard | **PARTIAL** | Hosted Windows build, frozen self-test, WebView2 GUI smoke and documentation generation have passed. Current install/launch/uninstall test is pending; clean target-machine acceptance is not recorded; installer is unsigned. |
| WKS-12 | API and batch processing | **PARTIAL** | API and bounded batch infrastructure exist. Parity for the complete accepted scientific workflow is not demonstrated. |
| WKS-13 | Reports and exports | **PARTIAL** | Reporting and export paths exist. Complete source, dataset, model, schema, metric, limitation and hash lineage for accepted runs remains incomplete. |
| WKS-14 | Four submitted phases and six-month total | **DOCUMENTARY ONLY** | Preserve the original worksheet. The phase-to-artifact and deviation crosswalk is not complete. The submitted month grid is blank; do not invent phase start/end assignments. |
| WKS-15 | Documentation and commercialization preparation | **PARTIAL** | User Manual and Quick Start are generated. Complete API/developer, model/data, support/upgrade, rights/licensing and commercialization records remain incomplete. |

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
