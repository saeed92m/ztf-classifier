# Phase Alpha Completion Implementation Plan

> **Execution mode:** Inline execution in isolated GitHub branches. Each task must pass its own tests and exact-head GitHub Actions checks. No branch is merged to `main` and no release is published without the required owner confirmation.

**Goal:** Deliver the working Preview 6 laboratory prototype defined by AP-02-140503, with auditable evidence for WKS-01 through WKS-15 and no unsupported scientific claims.

**Architecture:** Keep the frozen v0.2.0 classifier contract and Preview 5.5 UI unchanged. Build the Preview 6 workflow as a separate, provenance-backed DR24 ingestion, QC, feature, labelled-cohort, model, uncertainty, anomaly, explanation, API/batch, reporting and Windows-installation path. Keep each source/taxonomy lane separate unless a validated mapping exists.

**Tech Stack:** Python 3.11, existing repository dependencies, ZTF DR24 HATS/LSDB, Astropy, NumPy, pandas, scikit-learn, XGBoost, LightGBM, SHAP, pytest, Ruff, GitHub Actions.

**Spec:** `docs/acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md`; controlling owner decisions in Issue #374 and PR #372; original worksheet AP-02-140503.

## Global Constraints

- Preserve v0.2.0: 150-object/15-class historical benchmark, 42 ordered features, historical cutoff 59447.224132, and all frozen artifacts/contracts.
- Preserve Preview 5.5 UI/UX and do not silently substitute it for Preview 6 functionality.
- All WKS-01 through WKS-15 remain in Preview 6 scope; WKS-14 is documentary-only.
- Public/free datasets may be used for non-commercial research when their published terms permit it; record exact source, revision, URL/DOI, retrieval, hashes, identifiers, attribution and concrete restrictions.
- Catalogue-derived labels are weak/reference labels, not independent astrophysical ground truth.
- Do not merge source taxonomies or treat OIDs, nearest-neighbour matches, hashes or catalogue aliases as physical identity proof.
- Training, calibration and independent evaluation groups must be disjoint; record immutable manifests and hashes.
- Preserve scientifically meaningful missing feature values. XGBoost/LightGBM may use native missing-value routing; do not silently impute. Reject infinities and non-numeric non-null values, and include missingness in the dataset hash and model report.
- OOD detection is not astrophysical anomaly detection.
- Do not report calibrated probabilities before fitting and validating calibration on a held-out cohort.
- Do not infer missing phase-month allocations from the blank worksheet schedule.
- Keep CPVS discrepancy in its separate audit lane; it is not a Preview 6 acceptance gate.
- No production-data mutation, baseline replacement, main-branch merge, tag or release as part of this plan.

## Review Focus

- OID/filter/field/quadrant multiplicity can cause false source grouping; tests must preserve ambiguity.
- Catalogue labels can be wrong or hierarchical; tests must preserve parent/leaf distinctions and conflicts.
- Dataset duplicates and cross-split IDs can leak across model partitions; tests must enforce group disjointness.
- DR24 release semantics, flags, time, magnitude and uncertainty fields can be misinterpreted; tests must pin source-native behavior.
- Missing, sparse, empty, single-band, crowded-field and failed network responses must remain visible and accounted for.

---

### Task 1: Repair lifecycle evidence contract and restore the DR24 sample CI gate

**Files:**
- Modify: `src/ztf_classifier/lifecycle.py`
- Modify: `src/ztf_classifier/lifecycle_schema.py`
- Test: `tests/test_cumulative_lifecycle.py`
- Validate: `configs/process/cycles/phase-alpha-dr24-sky-stratified-200-20261205.json`

**Interfaces:**
- Metric records may use `NOT_MEASURED`, `PARTIAL` (with a reason), or measured before/after values.
- Regression states must distinguish `IN_PROGRESS` from terminal `PASS`, `FAIL`, `BLOCKED`, and `NOT_VERIFIED`.
- `decision=ACCEPT` still requires `regression.status=PASS` and no open blockers.

- [ ] Add tests for a partial metric with a reason and an in-progress regression.
- [ ] Add a test that rejects a partial metric without a reason.
- [ ] Add a test that prevents ACCEPT while regression is IN_PROGRESS.
- [ ] Run the tests first and confirm the new cases fail against the current validator.
- [ ] Implement the minimal schema/validator change.
- [ ] Run lifecycle tests, the full CI suite, and the cumulative lifecycle gate on the exact PR head.
- [ ] Keep the DR24 cycle decision BLOCKED until source-backed artifact review is complete.

### Task 2: Complete the security-only dependency remediation

**Files:**
- Modify: `tests/test_dependency_lock_security.py` on PR #381 branch.
- Verify: `requirements.lock` and package installation.

- [ ] Correct Ruff import ordering without changing test behavior.
- [ ] Run exact-head CI, runtime smoke, package build and dependency audit.
- [ ] Confirm the resolved environment contains the intended filelock version and no unrelated lock changes.
- [ ] Do not merge the security PR until all required checks pass.

### Task 3: Complete WKS-01/WKS-03/WKS-04 DR24 evidence

**Files:**
- Existing: `scripts/research/build_dr24_sky_stratified_sample.py`
- Existing: `scripts/probe_ztf_dr24_stratified90_qc.py`
- Existing: `.github/workflows/phase-alpha-dr24-sky-sample.yml`
- Existing: `tests/test_dr24_sky_stratified_sample.py`
- Existing: `tests/test_dr24_stratified90_qc_probe.py`
- Add/update: scientific evidence report and cycle record under `docs/scientific/` and `configs/process/cycles/`.

- [x] Complete the first 200-OID source-backed workflow and inspect the resulting artifact ZIP.
- [x] Verify all 200 requested OIDs were retrieved, with no missing/failed OIDs or catalogue/payload mismatches.
- [x] Verify raw epoch preservation, payload hashes, epoch counts, filtercode/filterid consistency, released-observation counts and QC summaries.
- [x] Complete and repeat the 129-OID DR24 retrieval; both runs returned the same 129 OIDs and byte-identical epoch CSV, summary and QC payloads.
- [x] Extract 56 native features for 129 OIDs under two QC policies (258 runs); retain NOT_EVALUATED classification status.
- [ ] Complete the independent repeat comparison for the 200-OID sample (run #47572752148 is in progress).
- [ ] Add supplemental zero-release/empty, sparse, single-band, multi-band, crowded-field and HATS-boundary cases where the source provides them.
- [ ] Repeat the fixed-seed acquisition or perform an independent controlled repeat.
- [ ] Validate experimental DR24 feature values against independent numerical references.
- [ ] Keep the 56-slot DR24 schema separate from the 42-feature v0.2.0 schema.
- [ ] Close Issue #375 only when its full acceptance list has artifact-backed evidence.

### Task 4: Approve and build a labelled research cohort for WKS-02

**Files:**
- Existing: `docs/scientific/PHASE_ALPHA_SOURCE_QUALIFICATION_REGISTER.md`
- Existing: `docs/acceptance/WKS02_LABEL_SOURCE_AUDIT_2026-11-30.md`
- Existing: source audit reports and manifests for ALeRCE, StarEmbed, LEAVES, ASAS-SN and BTS.
- Add: immutable cohort manifest, object-level inclusion/exclusion ledger, taxonomy map and source-term record.

- [ ] Reconcile the current source audits against the owner decision in Issue #374.
- [ ] Select one source lane only when its exact revision, terms, labels, object IDs, schema and source lineage are adequate for the intended experiment.
- [ ] Keep ALeRCE's 15 catalogue-derived classes explicitly weak/reference-labelled.
- [ ] Keep StarEmbed's seven periodic-variable classes separate; resolve or explicitly bound its upstream lineage and split issues before acceptance.
- [ ] Keep LEAVES parent/leaf taxonomy, 81 label conflicts, 409 unparseable designations and Gaia-derived rights distinctions explicit.
- [ ] Keep BTS as a separate spectroscopic transient lane; do not extend it to Galactic variables or AGN.
- [ ] Construct deterministic object/source-group splits; preserve duplicates, aliases, conflicts and exclusions in the ledger.
- [ ] Record all file and manifest SHA-256 values.
- [ ] Do not combine source lanes or taxonomies without a validated, versioned mapping.
- [ ] Require a cohort review record before real-data model training.

### Task 5: Establish source identity and split integrity

**Files:**
- Existing: `src/ztf_classifier/models/catalog_context.py`
- Existing: `src/ztf_classifier/domain/observations.py`
- Existing: Gaia/DR24/ASAS-SN research adapters and tests.
- Scope: WKS-02 only; defer the full AOIC registry.

- [ ] Preserve external IDs separately from physical-source identity.
- [ ] Use epoch-aware coordinates, uncertainties and proper motion where available.
- [ ] Include filter, field, CCD/quadrant and local crowding in association diagnostics.
- [ ] Add negative controls and an ambiguity ledger.
- [ ] Never auto-confirm a physical identity from nearest-neighbour distance alone.
- [ ] Measure identity precision/recall only on an adjudicated sample; otherwise report candidate association only.
- [ ] Use the resulting source-group key for leakage-safe model splits.

### Task 6: Complete WKS-05 real-data model training and evaluation

**Files:**
- Existing: Preview 6 grouped model engine in PR #367.
- Existing: training manifest, split builder, model comparison and tests.
- Add: real-data run manifests, model artifacts and comparison reports.

- [ ] Review and correct the training gate to match the owner's non-commercial research decision and actual published dataset terms.
- [ ] Run XGBoost and LightGBM on the same approved cohort and fixed group-safe splits.
- [ ] Exclude IDs, coordinates, labels, split metadata and leakage proxies from model inputs.
- [ ] Record model, dataset, taxonomy, feature schema, split and environment hashes.
- [ ] Preserve NaN values for native XGBoost/LightGBM missing-value handling; reject infinities and invalid non-numeric values; do not silently impute.
- [ ] Include missing-value counts/fractions and the missing-value policy in dataset/model manifests.
- [ ] Report per-class precision/recall/F1, macro and weighted metrics, confusion matrices and confidence intervals.
- [ ] Preserve weak-label semantics in all reports.
- [ ] Do not promote the experiment to the v0.2.0 production artifact.

### Task 7: Complete WKS-06 through WKS-10 scientific validation

**Files:**
- Existing: calibration, conformal, abstention, OOD, anomaly and SHAP modules.
- Add: separate calibration, independent-test and anomaly evaluation manifests/reports.

- [ ] Fit calibration only on a disjoint calibration split.
- [ ] Measure reliability, calibration error and class-conditional coverage.
- [ ] Select abstention thresholds from a declared coverage-risk objective.
- [ ] Implement and evaluate a distinct anomaly method with a declared anomaly/reference design.
- [ ] Evaluate SHAP on the exact accepted model and verify feature mapping, reproducibility and stability.
- [ ] Run an untouched independent object/source evaluation.
- [ ] Report limitations, selection effects and unsupported class/domain regions.
- [ ] Keep every unmeasured or unsupported claim BLOCKED/NOT_VERIFIED.

### Task 8: Complete WKS-11 through WKS-13 product workflow

**Files:**
- Existing: desktop application, DR24 API, batch processing, reporting and export modules.
- Add: end-to-end acceptance tests and Windows clean-install evidence.

- [ ] Connect the accepted DR24-to-model pipeline to the installed GUI.
- [ ] Ensure GUI, API and batch use the same validated contracts and provenance.
- [ ] Show honest states for missing data, unsupported inputs, abstention and not-evaluated results.
- [ ] Generate reports and machine-readable exports with source, data, model, schema, metrics, limitations and hashes.
- [ ] Verify deterministic output and report/export round-trip.
- [ ] Test installation, launch, workflow, uninstall and checksums on a clean supported Windows machine.
- [ ] Record installer signature status accurately.

### Task 9: Complete WKS-14/WKS-15 and final acceptance

**Files:**
- Existing: original AP-02-140503 worksheet, Preview 6 handbook, roadmap, user manual, API docs, model/data cards and release evidence.
- Add: four-phase evidence crosswalk and final exact-release acceptance manifest.

- [ ] Preserve the original worksheet unchanged.
- [ ] Map the four phases, durations, budgets and planned outputs to actual artifacts and deviations.
- [ ] Do not assign months in the blank schedule grid.
- [ ] Complete user, developer, API, model and data documentation.
- [ ] Record proprietary software ownership, limited Park evaluation terms and third-party rights separately.
- [ ] Verify all 15 WKS claims against the exact release commit.
- [ ] Run exact-head CI, Scientific Validation, CodeQL, Product Scope Audit, Windows build, clean-machine acceptance and Park demonstration.
- [ ] Publish no release until every applicable gate passes and the owner authorizes publication.

## Execution Ledger

| Task | Status | Evidence / blocker |
|---|---|---|
| 1. Lifecycle contract | READY_FOR_REVIEW | PR #380 supports reasoned `PARTIAL` metrics and `IN_PROGRESS` regression state while retaining fail-closed acceptance. Exact-head Format, Lint, Lifecycle Gate, 879-test suite (14 skipped, 9 warnings), Runtime Smoke, Package Build and Dependency Audit all passed. A second 200-OID acquisition is still running. |
| 2. Dependency remediation | READY_FOR_REVIEW | PR #381 is ready for human review: Format, Lint, Lifecycle Gate, 865-test suite (14 skipped, 9 warnings), Runtime Smoke, Package Build, Dependency Audit, CodeQL, Product Scope Audit and CI Gate passed. The audit found no known vulnerabilities with `filelock==4.3.3`. The fix is backported to active code branches; `main` remains unchanged until merge. |
| 3. DR24 sample/QC | IN_PROGRESS | 200-OID run #47567080228: 200/200 OIDs, 22,713 raw epochs, 20/20 batches, no missing OIDs or catalogue/payload mismatches; artifact SHA-256 `d3689c3a3231e82a63a52eb95acbe9121229ec7242aa9da21f1d2537f812e088`. Repeat run #47572752148 is in progress. Separate 129-OID retrieval repeat is byte-identical across 52,347 epoch rows. Native-feature artifact #15955561220 contains 258 runs, 56 features, 41 source IDs and 9 classes; no classification or physical-identity claim. Zero-release/empty, crowded-field and HATS-boundary controls remain outstanding. |
| 4. Labelled cohort | IN_PROGRESS | PR #363 adds `(source, id_source)` group diagnostics and class-level group counts. Full source-backed audit run #47571818704 is in progress (rerun attempt 2). ALeRCE remains weak/reference-labelled; no cohort approval is granted. |
| 5. Identity/splits | PARTIAL | Gaia/DR24 pilot has 6 ambiguous Gaia candidates. In the separate 129-OID ASAS-SN candidate sample, all 129 have one positional candidate within 1 arcsec, but no physical identity is confirmed. Multiple OIDs map to the same catalogue source; source-level grouping is mandatory. |
| 6. Real-data models | BLOCKED | StarEmbed three-seed experiment is not an accepted Preview 6 cohort. ALeRCE source-group counts and split feasibility are pending. PR #367/#371 now add native NaN handling for XGBoost/LightGBM, explicit missingness hashes and metadata, and fail-closed checks for infinities/invalid values; exact-head CI is running. No real-data model has been trained. |
| 7. Scientific validation | BLOCKED | Calibration, abstention, anomaly detection and independent evaluation are not accepted end-to-end. |
| 8. Product workflow | PARTIAL | Preview 5.5 and DR24 feature pilot exist; full installed scientific workflow and clean-machine acceptance are not evidenced. |
| 9. Final acceptance | BLOCKED | No WKS claim is PASS; clean Windows acceptance and Park demonstration evidence are outstanding. |

## Execution Notes

- All current changes are isolated in existing PR branches. No PR has been merged to `main`.
- The 200-OID DR24 artifact is a bounded diagnostic, not a population sample, physical-source catalogue, or training cohort.
- The 129-OID feature pilot is also a bounded diagnostic: 41 source IDs, 9 classes, 56 filter-specific features, and no grouping or classification. Its 52.8% null fraction is largely expected because each OID is single-filter; the model engine must preserve missingness and group by source.
- The ALeRCE audit must report group counts before we decide whether a 3-fold or 5-fold split is feasible. A catalogue group is a leakage-control proxy, not physical identity.
- The CPVS discrepancy remains in its separate audit lane and is not silently closed by Preview 6 work.

