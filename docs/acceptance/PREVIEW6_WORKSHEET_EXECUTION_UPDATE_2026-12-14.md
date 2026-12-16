# Preview 6 — Park Worksheet Execution Update

- Date: 2026-12-14
- Controlling source: Park acceptance worksheet AP-02-140503
- Delivery target: installable Windows application
- Status: **NOT READY — implementation and acceptance evidence remain incomplete**
- Purpose: record the latest verified engineering evidence and keep the 15 worksheet claims traceable.

## 1. Evidence rules

A claim is not PASS because a screen exists, a test uses a fixture, a build succeeds, or a workflow is green.

A claim is PASS only when the installed product demonstrates the required behavior and the exact release evidence is available for review.

This update does not change the worksheet, scientific thresholds, model baseline, taxonomy, or release criteria. It does not authorize a merge or release.

## 2. Current worksheet status

| ID | Worksheet deliverable | Status | Evidence position on 2026-12-14 |
|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | PARTIAL | Earlier bounded live retrieval evidence exists for pinned objects. The current cache-fix PR has not run a new live DR24 test. Exact-release source, query, payload and repeatability evidence is still required. |
| WKS-02 | Traceable data management and labelled public data | NOT VERIFIED | Candidate source audits exist. No labelled cohort has passed source, rights, taxonomy, provenance and leakage-safe split approval. No model training may use an unapproved cohort. |
| WKS-03 | Preprocessing and quality control | PARTIAL | QC policies and tests exist. Earlier live smoke exercised the policy. Independent numerical validation and complete source-quality evidence remain open. |
| WKS-04 | Scientific feature engineering | PARTIAL | The experimental DR24-native feature extractor and schema have test and bounded live-sample evidence. Independent numerical reference validation and broad sample validation remain open. |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | BLOCKED | No approved labelled cohort and no reproducible comparison on an accepted cohort are available. |
| WKS-06 | Calibrated confidence and uncertainty | PARTIAL | Existing software components do not establish calibration for a model trained on the accepted Preview 6 cohort. Held-out calibration evidence is missing. |
| WKS-07 | Abstention when evidence is insufficient | NOT VERIFIED | No end-to-end coverage-risk evaluation exists for an accepted Preview 6 model. |
| WKS-08 | Anomaly detection | NOT MET | No separately validated scientific anomaly method and evaluation report are available. OOD scores are not a substitute. |
| WKS-09 | Explainability, including SHAP | NOT VERIFIED | No reproducible SHAP evidence tied to an accepted model and feature schema is available. |
| WKS-10 | Independent, leakage-aware scientific evaluation | NOT VERIFIED | No independent, object-level evaluation report with approved labels and split provenance is available. |
| WKS-11 | Installable application and analytical dashboard | PARTIAL | The Windows hosted-runner build passed application self-test, WebView2 GUI smoke, installer build, silent install, launch and uninstall on the earlier PR head. The artifact upload was skipped. A new exact-head build is now running after a narrow workflow allowlist correction. Owner-machine installation and full scientific GUI workflow remain unverified. |
| WKS-12 | API and batch processing | PARTIAL | API/runtime smoke and the deterministic Workbench UI contract have passed. Full parity for the accepted scientific workflow, including model inference and bounded batch execution, is not established. |
| WKS-13 | Reports and exports | PARTIAL | Report and export infrastructure exists. Reproducible outputs from an accepted model, anomaly method and independent evaluation are not available. |
| WKS-14 | Four phases and six-month delivery plan | INCOMPLETE | The original worksheet defines four phases and their durations, budgets and outputs. A documentary crosswalk to completed artifacts and deviations is still required. Do not assign months to the blank month grid. |
| WKS-15 | Documentation and commercialization preparation | PARTIAL | User documentation and release-document generation exist. Exact-release evidence, rights/licensing review, Park distribution terms and a complete commercialization checklist remain outstanding. |

## 3. Latest verified engineering evidence

### 3.1 DR24 cache reuse correction

Pull request [#412](https://github.com/saeed92m/ztf-classifier/pull/412) adds a persistent, per-OID raw DR24 cache.

The implementation:
- stores acquired raw records atomically;
- scopes cache entries to the DR24 release and cache schema;
- verifies OID identity and SHA-256 integrity before reuse;
- reuses records across service calls and service restarts;
- rejects corrupted cache entries without silent network fallback;
- supports an explicit service-level refresh request;
- leaves QC, feature calculations, schemas, thresholds and model behavior unchanged.

Issue [#411](https://github.com/saeed92m/ztf-classifier/issues/411) records the required behavior and regression tests.

### 3.2 Exact-head automated checks before the artifact-workflow correction

For code head `561032c587e7e91c680459509f177494cb485cfb`:

- Test Suite: 869 passed, 14 skipped, 0 failed.
- Format, lint, lifecycle, runtime smoke and package build: PASS.
- Product Scope Audit and CodeQL: PASS.
- DR24 Workbench UI contract: PASS.
- Scientific Validation contract: PASS; source-backed jobs were skipped.
- Windows installer build and hosted install/uninstall smoke: PASS.
- Live DR24 smoke and installer artifact upload: SKIPPED.

The skipped tests are not acceptance passes. The source-backed scientific jobs were not run. These results do not establish scientific validation.

### 3.3 Artifact upload workflow correction

The Windows workflow previously allowed artifact upload for selected branch prefixes. The DR24 cache-fix branch did not match those prefixes. This caused the installer upload step to be skipped even though the installer build and smoke tests passed.

A narrow change was committed to the same PR branch:

- Commit: `a73ce94640824698055ede88fb78f035b65c1cf4`
- File: `.github/workflows/windows-desktop-shell-spike.yml`
- Change: allow `fix/dr24-*` branches through the existing installer-artifact upload condition.
- No publish, tag, release, scientific gate, or application behavior was changed.

The exact-head CI and Windows build for this commit are running. No artifact is claimed until GitHub reports a completed run and the artifact is verified.

## 4. WKS-14 phase crosswalk

The submitted worksheet defines these four phases:

| Phase | Duration | Budget | Planned output | Acceptance evidence still required |
|---|---:|---:|---|---|
| 1. Infrastructure, data and features | 2 months | 1,500 million Rial | Development environment, DR24 data, labelled subset and feature set | Installed environment record; pinned DR24 evidence; approved labelled cohort; QC and feature manifests |
| 2. Main model | 1 month | 1,200 million Rial | Baseline and XGBoost/LightGBM model with initial evaluation | Approved dataset and split manifests; model artifacts; training provenance; comparison metrics |
| 3. Uncertainty, anomaly and validation | 2 months | 1,600 million Rial | Calibrated confidence, abstention, anomaly score and transfer report | Calibration and coverage-risk reports; separate anomaly evaluation; SHAP evidence; independent evaluation |
| 4. Dashboard, documentation and commercialization preparation | 1 month | 1,200 million Rial | Dashboard, documentation and software-registration preparation | Installed end-to-end workflow; API/batch/report/export evidence; manuals; rights and registration status |

These are the worksheet's stated durations, budgets and planned outputs. This table does not claim that a phase is complete. It does not assign calendar months or change the submitted worksheet.

## 5. Release decision

**Preview 6 remains NO-GO for publication and Park acceptance.**

The next acceptance work must follow the dependency order:

1. Approve a lawful, pinned labelled cohort and its taxonomy, provenance and object-level splits.
2. Complete source-backed DR24, QC and feature evidence on the exact build.
3. Train and compare the required models on the approved cohort.
4. Evaluate calibration, abstention, anomaly detection and SHAP on appropriate held-out data.
5. Complete independent leakage-aware evaluation.
6. Demonstrate the same accepted workflow in the installed GUI, API, batch and report/export paths.
7. Complete the WKS-14 phase-to-artifact record and WKS-15 documentation and commercialization checklist.
8. Verify exact-release hashes and complete a clean target-machine installation and Park demonstration.

No release should be published until all required gates pass.

## 6. User action that cannot be automated

The following checks require the owner's environment or documentary confirmation:

- Install the exact Windows artifact on the target machine and run the Light Curve → Compute Features workflow for the same OID. Confirm a cache hit and no second DR24 acquisition.
- Confirm the Park evaluation and distribution terms in writing.
- Supply or approve any missing rights evidence that cannot be obtained from public source records.
- Review the documentary phase crosswalk against the original submitted worksheet.



## 4. Addendum — cross-run DR24 checkpoint restore (2026-12-16)

The corrected checkpoint-restore workflow passed after merge on main commit `a71a7b70b409d1b9d3dfd2aceae4caa0b77e9ae4`.

- Workflow: [49742212131](https://github.com/saeed92m/ztf-classifier/actions/runs/49742212131)
- Original acquisition artifact: `16472160197`
- Restored checkpoints: 20/20
- Requested / returned OIDs: 200 / 200
- Missing OIDs: 0
- Epoch rows: 21,365
- Catalog query count before / after: 20 / 20
- Query attempts before / after: 20 / 20
- New catalogue queries during resume: 0
- Summary SHA-256: `3bc1041cf6a75c4f2a5cc10680b8c20d9606687ba09fdc7400c7b544565eaebe`
- QC SHA-256: `fa0bc4a8ceed142762496b040fce7fe5e2f3cd3fb1deb52861c322a0bb3c586a`
- Epoch SHA-256 after field-only normalization: `5c61ed8e40310896b2ce3729fbff195dad36d1b9bf53f3feb39ac72b61235428` — exact match to the original acquisition.
- Evidence artifact: `16971704110`; ZIP SHA-256: `d6447a00b0119063e75bf9ee3270e198172bad421f6aa4eb62e214320fd02d5e`.

The source snapshot remains `NOT_ATOMIC_ACROSS_LIVE_BATCH_READS`. The scientific status remains `COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL`.

**Acceptance interpretation:** This is a verified checkpoint-resume and byte-stability result. It is not proof of an atomic catalogue snapshot, GUI acceptance, labelled-cohort approval, model validity, or full WKS-01 acceptance. The WKS-01 status remains PARTIAL.


## 5. CI skip audit and frozen model artifact availability — 2026-12-16

Exact-head CI run [49743508321](https://github.com/saeed92m/ztf-classifier/actions/runs/49743508321) completed with 882 passed, 14 skipped, 9 warnings and 82% statement coverage. The JUnit report was inspected. The 14 skips were:

- 3 collection-level skips: frozen feature artifact or raw detection cache not present.
- 7 production-inference skips: legacy v1.0 model artifact or shared model inputs unavailable.
- 4 opt-in integration skips: bounded live DR24 API parity, DR24 batch Workbench UI, DR24 batch live API parity, and live Zubercal adapter parity were not enabled in this CI run.

A separate read-only inspection of tag `v0.2.0` found the 150-object/15-class/42-feature benchmark dataset, feature schema, model configuration and evaluation tables. No serialized XGBoost model artifact was present in the tag tree; the GitHub `v0.2.0` release had no assets. The historical configuration and metrics do not replace model weights.

The model artifact is therefore a release blocker. Do not silently rebuild and call the result the frozen v0.2.0 model. Recover and verify the original artifact, or approve a separately versioned reconstruction with a new training manifest and validation.

These skips and missing artifacts are not treated as passes. The 14 skipped tests remain explicit evidence gaps.
