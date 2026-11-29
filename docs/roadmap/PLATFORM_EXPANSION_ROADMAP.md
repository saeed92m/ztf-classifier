# ZTF Classifier — Roadmap

**Revision date:** 2026-11-29  
**Roadmap status:** Current active plan plus explicitly deferred strategic direction  
**Controlling delivery tracker:** Issue #158

## 1. Priority rule

The only active delivery objective is a Windows-installable laboratory prototype that demonstrates the approved Park acceptance worksheet workflow end to end.

The Founder-approved scope freeze remains active until the prototype is tested and presented to the Park and the result is recorded. Each task must map to one or more gates G1–G16. Work without a direct acceptance-gate link remains inactive.

This roadmap does not authorize data acquisition, model training, release publication, or scope expansion by itself. Use the repository's approval and review process.


## 1A. Current execution sequence — 2026-11-29

1. **PR #332 — scope guard:** MERGED as `37431d5316e1b8ecc74449da978117f2ee85eab3`. Heavy source acquisition now requires explicit authorization.
2. **PR #333 — metadata-probe contract:** MERGED as `da980fa7947d2d9d761cc21ae3111c295931aecd`. Metadata-only DR24 rows cannot enter the labelled benchmark path; malformed manifest types now fail closed in gate and CLI.
3. **PR #335 — architecture Phase 0:** MERGED as `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`. Design only; R0–R10 remain a plan and runtime implementation is deferred.
4. **PR #336 — project documentation:** MERGED as `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`. All eight CI jobs, CodeQL and Product Scope Audit passed; Scientific Validation contract passed and source-backed jobs were skipped.
5. **PR #329 — Preview 6:** latest code head `10aec8f79aa18855f03f8f6bbcb7738259456d6e` passed eight CI jobs (822 passed, 14 skipped, 9 warnings), CodeQL, Product Scope, Workbench UI and hosted Windows install checks. Evidence-only update `57f773f537c10863b7b8bbd6abfc480cb13f23b9` requires fresh exact-head checks. Keep Draft; scientific evidence and Park acceptance remain incomplete.

No Preview 6 release is published. A passing contract workflow is not a scientific validation result.

## 2. Park worksheet alignment

The supplied 10-page application worksheet AP-02-140503 defines a six-month plan with four phases. This is the applicant's planning estimate; it is not evidence that the Park approved the plan or that any phase has been completed.

| Worksheet phase | Stated focus | Roadmap mapping |
|---|---|---|
| Phase 1 | Infrastructure, data and feature engineering | Tracks A–C |
| Phase 2 | Core XGBoost / LightGBM model | Track D |
| Phase 3 | Uncertainty, anomaly and validation | Track D |
| Phase 4 | Dashboard, documentation and commercialization preparation | Tracks E–F |

The worksheet's technical flow is: ZTF DR24 data → preprocessing and light-curve handling → feature engineering → XGBoost/LightGBM → calibration, uncertainty, abstention and anomaly evidence → dashboard/API.

The six-month figure is retained as the submitted schedule estimate. Do not report it as actual elapsed time, verified completion or a Park commitment.

### Staged cohort proposal

A previous execution plan proposes two bounded stages:

1. **5–10 objects:** validate the full acquisition → identity → QC → feature → inference/report path. This is an engineering smoke cohort, not a statistically valid benchmark.
2. **30–50 objects:** demonstrate the end-to-end product workflow and repeatability. This is a product demonstration cohort, not a substitute for independent scientific evaluation.

Both stages require source provenance, physical-source identity assessment, explicit missing/ambiguous states and a reproducible manifest. Do not claim a model metric from these small cohorts unless a suitable independent evaluation design supports it.

The 100,000-light-curve target originates in the technical dossier, not the wording of worksheet AP-02-140503. However, Issue #158 explicitly lists it as a Park prototype acceptance output. It remains an active in-scope requirement and is BLOCKED until a provenance-recorded, labelled DR24 subset is available.

## 2. Active roadmap — Park Windows prototype

### Track A — Scope, workflow and safety

**Goal:** Keep the candidate build aligned with the controlling worksheet and prevent misleading claims.

- Maintain the 15 worksheet claim rows (WKS-01–WKS-15) and the separate 16-gate scope-freeze register (G1–G16).
- PRs #332, #333, #335 and #336 are merged. The current Preview 6 code head passed the scope guard, metadata-only contract and hosted Windows build checks.
- Keep ordinary CI bounded and offline.
- Record every skipped source-backed test as NOT RUN, not PASS.

**Exit criteria:** Scope audit passes, metadata-only probes are rejected as training/evaluation inputs, and heavy acquisition requires the approved explicit trigger.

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
- The 150-row DR24 Objects Table probe is metadata-only and has no labels.
- ALeRCE is a reference system, not independent ground truth.
- StarEmbed and BTS are candidate datasets for different scientific domains. Keep them separate unless an independently reviewed mapping is justified.
- The 100,000-light-curve target originates in the technical dossier and is not stated verbatim in worksheet AP-02-140503. Issue #158 nevertheless makes it an active Park prototype acceptance output; it remains BLOCKED and is not waived.

**Exit criteria:** A labelled cohort manifest, rights evidence, label provenance, source-association report, source-grouped split manifest and reproducible acquisition record are available.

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

**Exit criteria:** A versioned transformation contract, deterministic fixtures, regression coverage, provenance manifests and a model-input dataset whose schema is validated.

### Track D — Model and scientific evaluation

**Goal:** Satisfy the worksheet's supervised model and scientific-evaluation claims.

Required work:
1. Recover and authenticate the original v0.2 production artifact if it is required for a baseline comparison.
2. If the artifact cannot be recovered, request and record an owner decision before creating a new model identity.
3. Compare the worksheet's required XGBoost and LightGBM approaches on the pinned cohort.
4. Keep object groups disjoint and prevent temporal/source leakage.
5. Fit calibration on a separate calibration partition.
6. Measure class-wise performance, calibration, uncertainty, abstention and risk–coverage.
7. Implement a distinct scientific-anomaly method and evaluate it separately from OOD.
8. Produce SHAP explanations with stability and limitation analysis.
9. Run independent leakage-aware evaluation and preserve exact manifests.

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

**UI regression checklist from the prior screenshot audit — re-test on the latest candidate before calling any item a current defect:**
- Workspace create/open state is checked before retrieval; errors explain the required action.
- Network, HTTP, timeout, empty-result, invalid-schema and source errors are distinct.
- Raw acquisition export is disabled until a successful retrieval exists.
- Raw acquisition export and scientific analysis report are separate products.
- Provenance records both successful and failed retrieval attempts.
- The quick guide explains workspace creation/opening and the limits of QC, classification, OOD and source identity.
- Settings expose app/backend versions, data/workspace paths, database, connectivity, cache and diagnostic logs.
- Uninstall behavior for user data and workspaces is explicit.
- Displayed application version matches the installed build; DEMO rows and synthetic metrics are visibly marked and never presented as live scientific results.
- ML inference is not shown as RUNNING when no object is loaded or no inference run exists; health and recent-operation states are backed by real probes and logs.
- The supplied visual reference shows v1.1.0 and DEMO rows; it is a design reference, not proof of the current v1.0.1/Preview 5/Preview 6 runtime.

**Exit criteria:** End-to-end workflow works through the supported user interface and API/batch paths with reproducible output and no mock scientific values.

### Track F — Windows acceptance and Park handover

**Goal:** Deliver an installable and testable Windows pre-release.

Required work:
- Build the Windows installer with version, commit, dependency lock and checksum.
- Install on a clean Windows environment without requiring developer tools.
- Test launch, restart, primary workflow, export, error handling and recovery.
- Test upgrade/uninstall only where supported.
- Prepare installation guide, release notes, demo script and limitations.
- Obtain written limited Park evaluation/demo terms and complete third-party rights review.
- Publish a new Preview 6 pre-release only after all applicable gates pass.
- Present the build to the Park and record feedback.

**Exit criteria:** G1–G16 have evidence, the release is approved, and Park delivery is recorded.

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


## 7A. Current Preview 6 evidence — 2026-11-29

Code head `10aec8f79aa18855f03f8f6bbcb7738259456d6e` passed CI run 46277853378 (822 passed, 14 skipped, 9 warnings), CodeQL 46277853331, Product Scope Audit 46277853342, Workbench UI Contract 46277853368 and Windows Desktop Preview Build 46277853468.

The Windows job passed installer build, frozen-app self-test, WebView2 GUI smoke, install, launch, uninstall and user-data preservation. The live DR24 HATS smoke and publication job were skipped. The scientific workflow passed contract checks but skipped source-backed provenance and model evidence. The latest evidence-only commit is `57f773f537c10863b7b8bbd6abfc480cb13f23b9`; its fresh checks are in progress.

The current data sources do not yet provide a defensible labelled DR24 cohort:
- DR24 Objects Table probe: metadata only, no labels.
- ALeRCE live query: up to 150 reference-system predictions, not independent ground truth.
- Zubercal DR20: supplementary photometry; current adapter preserves ambiguity and does not select a physical counterpart.
- StarEmbed and BTS: outside the active scope freeze.

The 100,000-labelled-light-curve target is from the technical project document and active scope freeze, not a literal numeric statement in the worksheet. It remains blocked. The worksheet has 15 claims; the scope-freeze policy tracks 16 gates, including G16 for Park presentation/handoff.

Preview 6 publication remains NO-GO. Do not lower acceptance criteria or publish until the scientific, product, clean-Windows and written distribution gates pass.
