## Owner scope lock — 2026-12-13

The active product delivery target is Preview 6 against AP-02-140503 (internal WKS-01–WKS-15). Worksheet §2-10 also requires CPVS membership revalidation until the discrepancy's cause is determined; this remains an OPEN scientific-completion track under [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170). Keep it distinct from DR24 product implementation and the WKS mapping, but include it in overall scientific readiness and final handover. Do not change production selectors or training inputs without source-backed evidence. See [the binding scope record](../acceptance/PREVIEW6_OWNER_SCOPE_LOCK_2026-12-13.md).

# ZTF Classifier — Roadmap

**Revision date:** 2026-11-29  
**Roadmap status:** Current active plan plus explicitly deferred strategic direction  
**Controlling delivery tracker:** Issue #158

## 1. Priority rule

The only active delivery objective is a Windows-installable laboratory prototype that demonstrates the applicable claims in Park worksheet AP-02-140503 end to end.

The worksheet is the sole acceptance source. WKS-01–WKS-15 are internal traceability aliases. Every active task must map to a WKS claim or a verified release-safety requirement. Work without that mapping is deferred.

This roadmap does not add numeric thresholds or acceptance gates beyond the worksheet. It does not authorize public release or a change to the frozen scientific baseline.

## 1A. Current execution sequence — 2026-12-13

1. **PR #410 — owner scope synchronization:** Draft and unmerged. Verify its documentation, scope audit, CI, scientific workflow and Windows build on the latest head.
2. **PR #402 — WKS-01 DR24 sample/retrieval:** deterministic sample-definition validation passed. The live sample-build and retrieval job was skipped. Separate run [48894577747](https://github.com/saeed92m/ztf-classifier/actions/runs/48894577747) returned 200/200 OIDs and 21,365 epochs on a different commit; see the [artifact audit](../scientific/evidence/DR24_200_OID_FULL_LIGHTCURVE_QC_ARTIFACT_AUDIT_2026-12-13.md). Exact-head source-backed evidence remains required.
3. **PR #406 — WKS-11 Windows build:** hosted installer and install/launch/uninstall smoke passed; publication was skipped. Clean-machine owner acceptance remains outstanding.
4. **PR #408 — WKS-04 provenance:** raw acquisition and feature-QC provenance are separated; recorded checks passed. PR remains Draft.
5. **PR #409 — WKS-04 reproducibility diagnostic:** recorded checks passed; cross-runtime feature-output differences remain unexplained. PR remains Draft.
6. **PRs #388 and #389 — WKS-02:** source identity/provenance and rights register remain Draft; no labelled cohort is approved.
7. **Issue #170 — worksheet §2-10 CPVS scientific revalidation:** OPEN / NOT_PROVEN. Reverify source artifacts, full object-level membership, hashes and the fixed 100/1,000-object diagnostics before any root-cause conclusion. This is a separate scientific-completion workstream; do not feed it into the DR24 product selector or WKS-02 training cohort.

All listed PRs remain unmerged. No Preview 6 release is published. A passing contract workflow is not scientific validation or worksheet acceptance.



## 2. Park worksheet alignment

The submitted worksheet AP-02-140503 defines a six-month plan with four phases. This is the applicant's estimate; it is not evidence that the Park approved the plan or that any phase has been completed.

| Worksheet phase | Stated focus | Roadmap mapping |
|---|---|---|
| Phase 1 | Infrastructure, data and feature engineering | Tracks A–C |
| Phase 2 | Core XGBoost / LightGBM model | Track D |
| Phase 3 | Uncertainty, anomaly and validation | Track D |
| Phase 4 | Dashboard, documentation and commercialization preparation | Tracks E–F |

The worksheet's technical flow is: ZTF DR24 data → preprocessing and light-curve handling → feature engineering → XGBoost/LightGBM → calibration, uncertainty, abstention and anomaly evidence → dashboard/API.

The six-month figure is retained as the submitted schedule estimate. Do not report it as actual elapsed time, verified completion or a Park commitment. The worksheet sets no separate fixed sample-size threshold. Any sample size used in engineering tests is a test-design choice, not an acceptance criterion.

## 2. Active roadmap — Park Windows prototype

### Track A — Scope, workflow and safety

**Goal:** Keep the candidate build aligned with AP-02-140503 and prevent unsupported claims.

- Maintain the requirements-to-evidence matrix for WKS-01–WKS-15.
- Preserve the merged scope guard and DR24 metadata-probe contract.
- Keep ordinary CI bounded and offline.
- Record every skipped source-backed test as NOT RUN / NOT VERIFIED, not PASS.
- Keep owner scope synchronization in PR #410 separate from main until reviewed and merged.

**Exit criteria:** Every active change maps to a worksheet claim or verified release-safety requirement; metadata-only probes cannot enter a labelled training/evaluation path; heavy acquisition requires the approved explicit trigger.

### Track B — Labelled cohort and source identity

**Goal:** Create a defensible labelled cohort for the worksheet's supervised model claims.

Required work:
1. Pin an immutable source revision and file hashes.
2. Verify source and redistribution rights.
3. Define the scientific target population and selection effects.
4. Define the label vocabulary and mapping.
5. Associate source labels to DR24 records using a versioned method.
6. Preserve confirmed, ambiguous and unmatched states.
7. Group records by physical source for leakage control.
8. Freeze train, validation, calibration and test splits before model evaluation.

Current state:
- No labelled cohort is approved for Preview 6.
- ALeRCE is a reference system, not independent ground truth.
- PR #388 covers source identity/provenance; PR #389 covers the ALeRCE source and rights register. Both remain Draft.
- The PR #402 live DR24 retrieval job was skipped. A separate 200-OID run retrieved 21,365 epochs, but used a different commit and non-atomic live reads; it supports WKS-01/WKS-03 diagnosis only and does not provide an accepted cohort. See the [artifact audit](../scientific/evidence/DR24_200_OID_FULL_LIGHTCURVE_QC_ARTIFACT_AUDIT_2026-12-13.md).

**Exit criteria:** A labelled cohort manifest, rights evidence, label provenance, source-association report, source-grouped split manifest and reproducible acquisition record are available and reviewed.

### Track C — DR24 preprocessing, QC and features

**Goal:** Convert source-native observations into a model-ready representation without changing source meaning.

Required work:
- Preserve raw DR24 fields and HMJD semantics.
- Define and version photometry and time transformations.
- Define and version quality rules; keep raw rows and report exclusions.
- Preserve OID, filter, field and quadrant identity.
- Do not infer physical-source identity from a numeric OID or proximity alone.
- Verify feature semantics and numerical behavior against independent references.
- Keep the 56-slot experimental DR24 schema separate from the frozen 42-feature v0.2 schema.
- Record and resolve cross-runtime numerical differences before changing the algorithm or tolerance.

**Exit criteria:** A versioned transformation contract, deterministic fixtures, regression coverage, provenance manifests and a validated model-input schema are available.

### Track D — Model and scientific evaluation

**Goal:** Satisfy the worksheet's supervised model and scientific-evaluation claims.

Required work:
1. Create a new, separately versioned Preview 6 model identity. Do not modify or substitute the frozen v0.2.0 baseline.
2. Compare XGBoost and LightGBM on the approved labelled cohort.
3. Keep object groups disjoint and prevent temporal/source leakage.
4. Fit calibration on a separate calibration partition.
5. Measure class-wise performance, calibration, uncertainty, abstention and risk–coverage.
6. Implement a distinct scientific-anomaly method and evaluate it separately from OOD.
7. Produce SHAP explanations with stability and limitation analysis.
8. Run independent leakage-aware evaluation and preserve exact manifests.

**Exit criteria:** Model/data/feature/split manifests, reproducible evaluation, class-wise metrics, calibration and abstention reports, anomaly evidence, SHAP report and independent validation report.

### Track E — Product integration and reproducible outputs

**Goal:** Make the same accepted scientific workflow usable through the product.

Required work:
- Connect the approved data and model path through the application service boundary.
- Keep desktop, API and batch execution on the same real application/scientific services.
- Show actual source, release, filters, object identity, data-quality state and provenance.
- Distinguish feature-only output from model prediction.
- Expose uncertainty, abstention, OOD and scientific-anomaly evidence as separate fields.
- Provide reproducible report and CSV/Parquet exports.
- Record run IDs, configuration, source hashes and software commit.

**Exit criteria:** The end-to-end workflow works through the supported user interface and API/batch paths with reproducible output and no mock scientific values.

### Track F — Windows acceptance and Park handover

**Goal:** Deliver an installable and testable Windows pre-release.

Required work:
- Build the Windows installer with version, commit, dependency lock and checksum.
- Install on a clean Windows environment without requiring developer tools.
- Test launch, restart, primary workflow, export, error handling and recovery.
- Test upgrade/uninstall only where supported.
- Prepare installation guide, release notes, demo script and limitations.
- Obtain written limited Park evaluation/demo terms and complete third-party rights review.
- Publish a new Preview 6 pre-release only after all applicable worksheet claims pass.
- Present the build to the Park and record feedback.

**Exit criteria:** WKS-01–WKS-15 have the required evidence, the release is approved, and Park delivery is recorded.



## 3. Long-term architecture roadmap — inactive until separately authorized

The multi-platform and heterogeneous-computing direction remains a strategic target, not an active implementation track during the Park scope freeze.

### Phase 0 — Architecture and design contracts

Status: merged to main through PR #335 as documentation/design only. Exact-head engineering checks passed. R0–R10 are a planned regression set; no runtime backend or heterogeneous-compute tests were implemented.

Deliverables:
- Python-primary, CPU-complete target architecture.
- Provider-neutral Compute Abstraction Layer contract.
- Execution provenance/manifest requirements.
- Regression plan R0–R10.
- Decision log and deferred implementation choices.

### Future phases — only after a new scope decision

1. Verify Python/CPU reference behavior and artifact reproducibility.
2. Implement and test compute request/capability/execution contracts.
3. Evaluate Linux and macOS support with clean-machine evidence.
4. Prototype Qt Quick/QML only if the product need and comparative measurements justify it.
5. Benchmark one or two representative GPU operations before selecting a backend.
6. Evaluate NPU support only for compatible workloads and runtimes.
7. Consider hybrid scheduling only after correctness and performance evidence.
8. Consider C++, Rust or Fortran only for measured bottlenecks or clear safety/interop needs.
9. Validate numerical tolerances per operation and preserve CPU reference outputs.

No phase automatically requires the next phase. Do not add optional dependencies or native backends without evidence.

## 4. Deferred product work

The following remain strategic or backlog items and are not active until the Park delivery scope is complete or the Founder approves a scope change:

- Broad multi-platform desktop packaging.
- GPU, NPU and hybrid compute.
- Native-language acceleration.
- Full Qt/QML migration.
- Runtime implementation of Cosmic Intelligence Network.
- General platform expansion unrelated to a Park acceptance gate.

## 5. Future CIN architecture principles — deferred

The Cosmic Intelligence Network is a separate human-in-the-loop scientific annotation subsystem. It must not be coupled to the ZTF Classifier runtime in a way that makes the core product dependent on community contributions.

When separately authorized after Park delivery, the initial design should remain a modular monolith with versioned API contracts and independent scientific data storage. Its responsibilities may include task generation/allocation, human interaction, contribution ingestion, quality control, consensus, contributor calibration, active learning, research-dataset management and expert adjudication.

Task families defined by the canonical concept include:
- LC-01 light-curve assessment.
- IMG-01 image/artifact assessment.
- PAIR-01 pairwise comparison.
- PAT-01 pattern recognition.
- NOV-01 novelty assessment.
- SIM-01 similarity assessment.

Scientific governance requirements:
- Version every task definition, prompt, response vocabulary and presentation.
- Preserve raw responses, validated responses, aggregated assessments, expert-reviewed annotations and research-ready datasets as separate states.
- Use validated control examples, repeated independent assessments, blind presentation and task-specific contributor calibration.
- Preserve disagreement and uncertainty; do not reduce every contribution to a majority-vote label.
- Keep human annotations separate from machine predictions and the frozen v0.2 benchmark.
- Never overwrite historical labels or retroactively change model predictions with community input.
- Require explicit provenance, retention, privacy, licensing and publication rules.

CIN remains design-only. This section does not authorize implementation, storage services, API endpoints, UI work or a new training pipeline.

## 5. Decision controls

- The scientific baseline v0.2.0 and Preview 5 are immutable.
- A green CI workflow is engineering evidence, not scientific acceptance.
- A skipped test is not a pass.
- A candidate dataset is not an accepted benchmark.
- A built installer is not a released product.
- A release is not Park acceptance.
- A useful idea is not scope authorization.
- No overall percentage is reported without a fixed weighted acceptance denominator.

## 6. Sources of truth

- [Issue #158 — Park delivery and acceptance gates](https://github.com/saeed92m/ztf-classifier/issues/158)
- [Issue #253 — DR24 source integration](https://github.com/saeed92m/ztf-classifier/issues/253)
- [Issue #282 — frozen model artifact](https://github.com/saeed92m/ztf-classifier/issues/282)
- [Issue #293 — distribution rights](https://github.com/saeed92m/ztf-classifier/issues/293)
- [PR #329 — Preview 6 candidate](https://github.com/saeed92m/ztf-classifier/pull/329)
- [PR #332 — workflow scope guard](https://github.com/saeed92m/ztf-classifier/pull/332)
- [PR #333 — metadata probe correction](https://github.com/saeed92m/ztf-classifier/pull/333)
- [PR #335 — Phase 0 architecture documents](https://github.com/saeed92m/ztf-classifier/pull/335)
