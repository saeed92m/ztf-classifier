# ZTF Classifier — Phase Alpha Execution Master Plan

**Document ID:** ZTF-ALPHA-EXEC-001  
**Revision:** 1.1  
**Date:** 2026-12-08  
**Status:** Execution plan — NOT an acceptance result  
**Planning base:** `main@71ff2db08a21cab533a42497ad01ba257988609b`  
**Protected scientific baseline:** v0.2.0  
**Controlling worksheet:** AP-02-140503  
**Release target:** Preview 6, installable Windows application

## 1. Purpose and decision

This document converts the approved Phase Alpha direction into an evidence-led execution plan. It coordinates dataset qualification, scientific validation, and installed-product verification.

It does not declare Phase Alpha complete. It does not promote any claim to PASS. It does not replace the original worksheet, the scientific completion plan, the claim/evidence matrix, the source qualification register, or the Preview 6 acceptance target.

**Execution decision:** proceed with the three workstreams in parallel where dependencies permit. Scientific training and performance claims remain blocked until a labelled cohort, identity/grouping policy, and immutable split manifests are approved. Source terms for the declared non-commercial research scope are qualified in the source-rights decision record.

## 2. Source-of-truth hierarchy

Apply these documents in this order:

1. The original, unmodified Park worksheet AP-02-140503 is the controlling statement of submitted claims, four phases, durations, budgets, and outputs.
2. `docs/acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md` is the current Project Owner-approved Preview 6 acceptance target. It requires all 15 worksheet items to remain visible and requires exact-release evidence for every claimed function.
3. `docs/scientific/PHASE_ALPHA_SCIENTIFIC_COMPLETION_PLAN.md` defines scientific governance and scientific completion rules.
4. `docs/scientific/PHASE_ALPHA_CLAIM_EVIDENCE_MATRIX.md` defines the scientific claim statuses and minimum evidence.
5. `docs/scientific/PHASE_ALPHA_SOURCE_QUALIFICATION_REGISTER.md` defines source roles, limitations, and scientific qualification requirements.
6. `docs/scientific/PHASE_ALPHA_SOURCE_RIGHTS_DECISION_2026-12-08.md` records published terms and the approved non-commercial research-use scope.
6. `docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json` is the machine-readable acceptance ledger. Its entries must be refreshed from exact-head evidence; historical entries are not current proof.
7. PRs, Actions runs, artifacts, and issue comments provide implementation evidence. A PR description or green CI alone is not scientific acceptance.

If documents differ, preserve the discrepancy and request an explicit Project Owner decision. Do not silently rewrite the worksheet or relax its requirements.

**Official worksheet schedule and terminology:** AP-02-140503 defines four project phases over six months:
- Phase 1 — 2 months: infrastructure, data acquisition, and feature engineering.
- Phase 2 — 1 month: machine-learning model development and initial evaluation.
- Phase 3 — 2 months: uncertainty, anomaly, and validation work.
- Phase 4 — 1 month: dashboard, documentation, and commercialization preparation.

The worksheet's month-allocation grid is blank. It does not provide start dates or assign calendar months. Do not invent them.

The worksheet does not use the name “Phase Alpha” for one of its four phases. **Phase Alpha is the internal project gate used by this repository.** It spans the dataset, scientific, and product outputs needed to close the approved work, and must not be equated with worksheet Phase 1 alone.

The deliverables map to the worksheet as follows:
- Phase 1: development environment, DR24 data access, labelled subset, and feature set.
- Phase 2: XGBoost/LightGBM model and initial evaluation.
- Phase 3: calibrated confidence, abstention, anomaly score, validation, and transferability evidence.
- Phase 4: live dashboard, documentation, and software registration/commercialization preparation.

### 2.1 Phase boundary

The scientific matrix assigns WKS-01–WKS-10 to the primary Alpha scientific evidence path and treats WKS-11–WKS-13 and WKS-15 mainly as product/engineering acceptance. The current full Preview 6 target requires all WKS-01–WKS-15 to be addressed in the installed application.

**Phase Alpha closure requires all three workstreams in this plan:**
1. Dataset qualification.
2. Scientific validation.
3. Installed-product verification.

For execution, maintain two linked acceptance ledgers:
- **Alpha scientific ledger:** source, label, identity, QC, features, training, calibration, abstention, anomaly, SHAP, and independent evaluation claims.
- **Preview 6 delivery ledger:** all 15 worksheet claims, installed GUI, API/batch, reports/exports, documentation, rights, and target-machine acceptance.

The two ledgers organize the evidence. They do not split the completion decision. **Do not declare Phase Alpha complete until all three workstreams and both linked ledgers pass their applicable gates.** A completed scientific ledger cannot replace product verification. A completed installer cannot replace scientific validation.

### 2.2 DR24 product-source decision and population target

The Park technical dossier and Issue #253 support **DR24 Lightcurves HATS as the primary broad-coverage time-series source** and **Zubercal DR20 as a supplementary PS1-calibrated comparison stream**. They are separate products:
- DR24 HATS uses ZTF OIDs and HMJD; Zubercal DR20 uses PS1 identifiers and MJD(TDB).
- Their photometry, error scaling, flags, and coverage differ.
- Never join their object identifiers directly or merge their time series without a versioned, uncertainty-aware cross-match and independent photometric-parity tests.
- Keep HATS-only transient candidates when no Zubercal/PS1 match exists.

Current code confirms a product integration gap:
- `ObservationService.get_observations()` still uses the ALeRCE backend by default.
- `get_dr24_native_lightcurves()` is a separate source-native acquisition path. It preserves HMJD and raw epochs and reports diagnostic QC.
- The merged Preview 6 DR24 Explorer/feature endpoint is experimental and reports `classification_status=NOT_EVALUATED`. It is not the normal DR24-to-model analysis path.

Issue #253 records that the technical dossier mentions a 100,000-lightcurve labelled subset; the original AP-02-140503 worksheet does not define this target. Before using it as an Alpha exit criterion, the Project Owner must define whether 100,000 counts per-filter OID lightcurves, catalogue OIDs, or unique astrophysical source groups. These quantities are not interchangeable. The 200-OID DR24 sample and the 129-OID repeatability probe are bounded engineering evidence; they do not satisfy a 100,000-unit population target.

Do not silently expand the Preview 6 worksheet scope to 100,000 objects. Record the dossier target as a separate project deliverable until the Owner confirms its phase and counting unit.

### 2.3 Recommended dataset portfolio

Do not force all scientific roles into one catalogue. Use a role-separated, multi-source portfolio:

| Source | Role | Decision |
|---|---|---|
| ZTF DR24 HATS | Raw observation source | Use for source-native light curves and QC. It does not provide class truth. |
| BTS | Independent spectroscopic transient reference lane | Candidate for supported extragalactic transient classes after snapshot, identity, selection-function, and rights review. Not a complete 15-class training set. |
| LEAVES DR1 | Cross-survey variable-star catalogue-label source | Use for non-commercial research under CC BY 4.0; preserve Gaia CC BY-NC 3.0 IGO component notices. Identity, time-system, photometry, and taxonomy checks remain. |
| StarEmbed ZTF_40k | Seven-class periodic-variable catalogue-label source | Use for bounded non-commercial experiments under publisher-declared MIT terms on the pinned group-safe derivative. Preserve DR23/DR14 lineage caveat and split audit. |
| ALeRCE v0.2 snapshot / live TAP | Historical and live reference system | Reference-only. Do not treat its labels as independent astrophysical truth. |
| Gaia DR4 | Astrometric identity evidence | Cross-match evidence only. A positional match does not establish physical identity or class truth. |

**Recommended architecture:**
1. Acquire raw observations from DR24 HATS.
2. Attach labels only from a source whose lineage, rights, taxonomy, and object identity are accepted.
3. Store label origin, source revision, exact source-native identifier, label confidence, rights basis, and adjudication status for every label.
4. Resolve aliases into conservative connected components. Keep all linked OIDs in one group until physical identity is adjudicated.
5. Quarantine ambiguous identifiers, conflicting labels, and records whose published terms do not permit the declared use. Do not silently drop them from the ledger.
6. Build Training, Validation, Calibration, and Independent Test splits from the approved identity groups. Freeze the split manifest before model tuning.
7. Use a separate, manually adjudicated or spectroscopically supported cohort for independent evaluation. State which taxonomy classes it can and cannot validate.

Do not require every source to support all 15 v0.2.0 classes. Do not silently shrink or reorder the frozen taxonomy to fit available labels. If the approved data do not support a class, report that class as unsupported and keep the acceptance gate closed until the evidence exists.

## 3. Non-negotiable controls

- Preserve v0.2.0 and Preview 5.5. Do not overwrite or relabel historical artifacts.
- Keep the 42-feature v0.2.0 contract separate from the experimental 56-slot DR24-native schema.
- ALeRCE labels are reference/weak labels, not independent astrophysical ground truth.
- Do not train on unapproved, identity-ambiguous, or synthetic labels. Use only sources whose published terms permit the declared non-commercial research.
- Keep training, model-selection validation, calibration, and independent test groups disjoint.
- Split by the most conservative justified physical-source grouping. If identity is unresolved, quarantine the record or place all linked aliases in one group.
- Do not use the final test set for feature selection, hyperparameter selection, calibration, or threshold selection.
- Keep OOD, anomaly detection, novelty prioritization, and classification as separate claims.
- A Mahalanobis score is not a calibrated match probability. Positional agreement is not physical identity.
- Preserve raw observations, raw flags, and source-native identifiers. Derived and filtered data must be separate, versioned products.
- CI, fixtures, retrieval success, installer builds, screenshots, and model outputs do not independently establish scientific validity.
- A skipped required workflow job is NOT_VERIFIED, not PASS.
- Keep scientific computation CPU-first and do not introduce costly full-catalogue retrieval without a separate approval.
- Never weaken acceptance criteria to make CI pass.
- Do not publish Preview 6, create a release tag, or distribute the installer until the applicable scientific/product gates pass and the source and Park evaluation terms are documented. No individual source permission letter is required where published terms already permit the research use.

## 4. Status vocabulary

| Status | Meaning |
|---|---|
| PASS | Exact claim passed its declared acceptance test and inspectable evidence is available |
| PARTIAL | A bounded part passed; the complete claim is not established |
| BLOCKED | A required prerequisite is absent or disallowed |
| NOT_VERIFIED | Code or proposal exists, but required evidence is absent |
| NOT_MET | The current method does not satisfy the claim |
| OUT_OF_SCOPE | Explicitly excluded by an approved scope decision |

Every status must include a commit, evidence reference, review date, and next action. Do not use a numeric completion percentage unless the denominator and counting rule are defined.

## 5. Current verified baseline at planning start

Planning base: `main@71ff2db08a21cab533a42497ad01ba257988609b`. Relevant PR evidence was inspected on 2026-12-08. PR branches are not merged into main unless stated.

| Area | Verified evidence | Current disposition |
|---|---|---|
| DR24 sampling, PR #385 | Exact-head CI run 47920372796 passed all eight engineering jobs. Exact-head Scientific Validation run 47920372890 passed the benchmark/lifecycle contract, but source-provenance, immutable ALeRCE, and DR24/ALeRCE evidence jobs were skipped. Source-backed workflow run 47920364097 completed successfully on this exact head: 200 OIDs across 200 order-3 HEALPix strata, 20/20 batches, 15,494 epochs, and zero missing OIDs. It reported no epoch-count mismatches, filtercode/filterid mismatches, zero-epoch OIDs, or ngoodobsrel-exceeds-payload OIDs. Artifact 16112150153 was downloaded; ZIP and internal payload hashes were independently recomputed and match the manifest. The sample remains OID-level and diagnostic-only. Attempt 2 completed with 21,375 epochs versus 15,494 in attempt 1. The Lightcurves HATS schema fingerprint also changed; the first artifact is no longer available for OID-list comparison. Exact repeatability is NOT_VERIFIED, source mutability is a leading hypothesis, and a third run using the same sampler code/seed is in progress. See [the detailed DR24 artifact audit](evidence/DR24_SKY_STRATIFIED_200_QC_AUDIT_2026-12-08.md) for exact hashes, source/runtime provenance, QC counts, and limitations. | WKS-01 remains PARTIAL. The source-backed v3 run completed twice, but deterministic OID-list repeatability is NOT_VERIFIED pending a third run and exact fingerprint comparison. |
| DR24 full-lightcurve QC, PR #376 | A separate 129-OID stratified source-backed probe retrieved 52,347 epochs with 129/129 OIDs returned, 13/13 batches completed, and no missing OIDs. A second retrieval returned the same OIDs and byte-identical epoch CSV, summary, QC, and returned-ID payload hashes. The 56-slot feature probe found 33/129 OIDs changed selected epoch counts or feature values between strict_clean and likely_usable; 52.8% of OID-feature cells were null. The sample derives from a 41-source positional candidate set; it does not establish physical identity or cohort approval. | Strong bounded repeatability evidence; WKS-01/03/04 remain PARTIAL pending broader representativeness, independent numerical feature validation, and identity qualification. |
| ALeRCE source-ID audit, PR #388 | Exact-head audit run 47692714176 passed and produced artifact 16008746669; archive digest ae20c439cb9c5e3f492f71e8c7e0c06e33523de1889644901444b61ba27114f7. Label set: 123,496 rows, 15 classes. 117,587 lexical (source, id_source) pairs; 5,699 pairs map to multiple ALeRCE OIDs. Split-key approval is NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY. Training approval is NOT_GRANTED. | WKS-02 BLOCKED. The lexical pair is not an approved split key. |
| Source-native identifier fidelity, PR #388 | Oh2015: 1,599/1,599 rows recovered against source-native SDSS DR7 objID candidates, with coordinate corroboration; two published tokens remain ambiguous. Gaia DR2: 30,763/32,320 rows recovered; 1,557 rows (1,506 unique tokens) unresolved; six TAP batches failed with HTTP 503; two tokens remain ambiguous. | NOT_VERIFIED. Potential binary64 precision risk is not proof that precision loss occurred. Physical identity is NOT_ESTABLISHED. |
| DR24 positional audit, PR #388 | 100 ALeRCE objects; 1,332 candidate rows within 10 arcsec. 88/100 had at least one DR24 OID within 1 arcsec; 85/100 had multiple OIDs and 80/100 had multiple filters within 1 arcsec. No epoch propagation; all are POSITIONAL_CANDIDATE_ONLY. | Diagnostic only; not identity adjudication. |
| Gaia DR4 pilot, PR #378 | Exact-head workflow runs 47924043987, 47924043956, 47924043961, and 47924044013 completed successfully. Prior recorded pilot: 123/129 DR24 OID rows positionally consistent with a unique propagated Gaia candidate; six ambiguous; 27 candidates lack complete covariance inputs. All physical_identity_confirmed flags remain false. | Astrometric evidence only. Independent identity adjudication remains open. |
| Astrometry contracts, PR #398 | Test-only correction commit 201054bfda84e22bf5b44c91126a283929f9328f fixed the invalid regex assertion and corrected the raw Mahalanobis-squared expectation from 50 to 5,000, consistent with the stated mas² covariance units. Exact-head push and PR CI runs 47929917179 and 47929928322 both passed all eight jobs. Test Suite: 880 passed, 14 skipped, 12 warnings. | Software contract tests pass. They do not establish physical identity or approve cross-matches. |
| Group-aware model engine, PR #367 | Exact-head CI run 47792177555, CodeQL 47792177461, Product Scope 47792177445, and Scientific Validation 47792177409 completed successfully. The Scientific Validation source-backed jobs were skipped. | Engineering foundation only. No accepted cohort or real Preview 6 model approval. |
| StarEmbed | Run 48015310026 freshly downloaded all five Parquet files at pinned revision `33046797fb619f93a991aa4e38a9dc36f27e2d24`; all five SHA-256 values matched the registry. The 42,585-row raw publisher split still has 42,583 unique IDs, one within-split duplicate and one Train/Test overlap. All five hashes match the prior audit that produced the group-safe derivative; that candidate is `READY_FOR_FEATURE_ADAPTER`, not training-approved. The paper DR23 versus preparation-script DR14 lineage discrepancy remains. | Non-commercial research use is permitted under the publisher-declared MIT terms. File acquisition is PASS; scientific cohort approval remains NOT_GRANTED. |
| LEAVES DR1 | Run 48015310026 freshly downloaded the 34,523,288-byte label CSV; SHA-256 `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8` matched the previous audit. The file has 1,112,515 rows, 1,100,564 unique IDs and 81 conflicting IDs. The prior 409 malformed-designation and 30-row grain-discrepancy findings remain open. | Non-commercial research use is permitted with attribution and component provenance. File acquisition is PASS; scientific cohort approval remains NOT_GRANTED. |
| DR24 native features | 56-slot schema is experimental and separate from the frozen 42-feature schema. DR24 Objects Table metadata is not a labelled training cohort. | Feature validation remains partial; no classification claim. |
| v0.2.0 production artifact | Issue #282 is closed as deferred post-Preview 6. The original artifact remains unauthenticated; no lab-smoke substitute is permitted. | Preserve the limitation; do not make recovery a Preview 6 blocker unless the Owner reopens scope. |
| Preview 6 application baseline, PR #329 / Issue #253 | PR #329 is merged. It adds a DR24-native feature-analysis demonstrator, Workbench Explorer, Windows installer, and documentation. Its own feature path keeps `classification_status=NOT_EVALUATED`. Current `ObservationService.get_observations()` still uses ALeRCE by default; `get_dr24_native_lightcurves()` is separate and raw-preserving. The normal DR24-to-model path is not accepted. Park source hierarchy is HATS primary and Zubercal supplementary, with distinct IDs/time/photometry semantics. | Product foundation exists; selectable, provenance-backed DR24 end-to-end analysis remains open. |
| Product hardening, PRs #400/#401 | PR #400 now redacts missing-manifest paths, evidence-artifact verification paths, and unreadable-evidence errors; Windows/POSIX regression tests are included. An initial run exposed an exception-handler regression (fixed) and Ruff formatting failures (corrected); latest exact-head CI is pending. PR #401 hides/disables downloads for older releases and when version comparison is unavailable. Its first exact-head CI failed only at Ruff formatting; formatting was corrected and the latest run is pending. The Windows Desktop Preview Build is also pending on the current head. | Do not mark product safety checks complete until latest exact-head CI, Windows build, and review pass. |
| Product / legal | Full worksheet target requires installed end-to-end behavior, clean target-machine evidence, and written Park evaluation/distribution terms. Issue #293 records proprietary ownership direction but not final legal terms. | Product and distribution gates remain open. |

This table is a planning snapshot, not a replacement for live exact-head revalidation before any gate closure.

## 6. Workstream A — dataset qualification and identity

**Objective:** approve a bounded, scientifically defensible labelled cohort and immutable, leakage-safe splits, or formally record that no candidate qualifies.

### A1. Source qualification

For each candidate, record exact revision, file hashes, data owner, source release, label origin, taxonomy, rights for research/training/redistribution/commercial use, time system, photometry semantics, identifier namespace, preprocessing, selection function, known conflicts, and permitted experimental role.

Candidate lanes:
- ZTF DR24 / IRSA: raw observation source, not a label source.
- StarEmbed ZTF_40k: conditional seven-class periodic-variable benchmark candidate; not a universal 15-class truth set.
- LEAVES DR1: conditional cross-survey supplementary benchmark; not homogeneous DR24 data.
- ALeRCE: frozen/live reference-system lane; not independent ground truth.
- ZTF BTS or other spectroscopic sources: potential class-specific reference lanes only after rights and source snapshot qualification.

Verify the published terms and any source-component notices against the declared non-commercial research use. Record the licence, terms URL, attribution, source revision, dataset hashes, permitted purpose and exclusions in the immutable source manifest. Do not request individual permission where the published terms already permit the intended use. Commercial use and redistribution require a separate later review.

### A2. Identifier and physical-source grouping

1. Preserve every source-native ID as an exact string or exact integer. Never round large integer identifiers through binary64.
2. Record namespace, catalogue, release, field/filter/partition context, coordinates, epoch, uncertainty, and source payload reference.
3. Keep catalog-entry identity separate from physical-source identity, detection, observation, transient event, dataset row, and analysis run.
4. Generate candidate associations using epoch-aware astrometry and uncertainty where available.
5. Record CONFIRMED, AMBIGUOUS, UNMATCHED, REJECTED, or DEFERRED_REVIEW states. Never force a nearest-neighbour match.
6. Require manually adjudicated independent reference samples before reporting match precision/recall.
7. Do not use `(source, id_source)` as a split key until the multi-OID relationships and source-native ID fidelity are resolved.
8. When identity remains uncertain, conservatively group all plausible aliases together or exclude them from cross-split use.

AOIC v0.1 is an architecture proposal, not a complete implemented registry. Keep Preview 6 work limited to the minimum WKS-02 identity association needed; defer the full identity lifecycle unless the Owner approves scope expansion.

### A3. Cohort construction

Create separate, immutable manifests for:
- publisher raw source snapshot;
- validated source subset;
- inclusion/exclusion ledger;
- taxonomy crosswalk;
- identity/alias groups;
- Training;
- Model-selection Validation;
- Calibration;
- Independent Test;
- OOD evaluation;
- anomaly evaluation.

Every row must retain source row ID, original source IDs, class/label origin, label confidence/status, source revision, observation reference, group ID, exclusion state/reason, and license/rights record.

Do not combine taxonomies to inflate sample size. Keep parent/leaf, ambiguous, unclassified, control, and negative labels distinct. A non-variable control sample is not automatically a confirmed negative class.

### A4. Split and leakage controls

- Group at the conservative physical-source hypothesis level.
- Use deterministic, documented split algorithms and seeds.
- Keep all observations and aliases of one group in one partition.
- Apply temporal cutoffs before feature extraction where the scientific question requires prospective prediction.
- Keep model-selection validation separate from calibration and final test.
- Freeze split manifests and hashes before model tuning.
- Run automated overlap checks at row, catalog-ID, source-ID, group-ID, and temporal levels.
- Publish a leakage report and exclusion ledger.

**Exit gate A:** source terms compatible with the declared non-commercial use, explicit target taxonomy, defensible source identity/grouping policy, accepted label provenance, fixed inclusion/exclusion ledger, and disjoint split manifests are independently reviewed. If scientific eligibility fails, record BLOCKED and do not train.

## 7. Workstream B — scientific chain

**Objective:** produce model-bound, reproducible scientific evidence for each WKS-03 through WKS-10 claim.

### B1. DR24 ingestion, QC, and features (WKS-01, WKS-03, WKS-04)

- Pin DR24 release, HATS partition/sample-selection algorithm, query, source schema, object IDs, and retrieval time.
- Run the deterministic 200-OID v3 sample on the current PR #385 head, then repeat on the same commit.
- Compare OID lists, manifest fields, raw payload hashes, epoch counts, filter/field/quadrant context, QC outputs, and missing/failure ledgers.
- The sample is spatially stratified and is not a probability sample unless the sampling design establishes that property.
- Do not claim physical-source uniqueness from OID count.
- Preserve raw HMJD, magnitude, magnitude error, color coefficient, catflags, and source-native metadata.
- Keep strict_clean and likely_usable as separate diagnostic policies. Evaluate sensitivity by class, band, cadence, magnitude, and observation count before approving a production policy.
- Separate QC eligibility, feature eligibility, and model eligibility.
- Independently validate the 56-slot DR24-native feature schema against numerical reference calculations and edge cases. Keep it separate from the v0.2.0 42-feature schema.
- Verify output determinism and numerical tolerances on pinned fixtures and source-backed runs.

**Exit gate B1:** exact-commit source-backed acquisition and same-commit repeat; reproducible QC and feature reports; numerical reference validation; explicit source limitations.

### B2. Model training and comparison (WKS-05)

Only start after Exit gate A passes.

- Register experiment protocol, taxonomy, features, CPU environment, package versions, seeds, hyperparameter search budget, and metric definitions before training.
- Train XGBoost and LightGBM on identical approved input data and object-grouped splits.
- Save model artifacts and SHA-256, configuration, training logs, software commit, data/split/feature hashes, class order, and environment manifest.
- Require a separately reviewable approval attestation bound to exact source/data hashes and purpose. Research-preview approval must never imply commercial training or redistribution approval.
- Report per-class precision/recall/F1/support, Macro F1, balanced accuracy, confusion matrices, confidence intervals, and failure examples.
- Compare against declared simple baselines.
- Do not report ALeRCE agreement as independent astrophysical accuracy.
- Keep the new model identity separate from v0.2.0.

**Exit gate B2:** independent reproducible comparison on an approved cohort, with no group/time/source leakage.

### B3. Calibration and uncertainty (WKS-06)

- Use a locked calibration partition not used for model fitting or model selection.
- Predeclare calibration methods and subgroup checks.
- Report reliability diagrams, Brier score, log loss, ECE, class-wise calibration, uncertainty intervals, and temporal/source-shift behavior.
- Bind every calibration artifact to exact model, feature, taxonomy, and calibration-data hashes.
- Do not call raw classifier scores calibrated probabilities.

**Exit gate B3:** calibrated probabilities and uncertainty supported by held-out evidence and reproducible artifacts.

### B4. Abstention (WKS-07)

- Define the operational meaning of insufficient evidence.
- Predeclare rejection policy and threshold-selection protocol using validation/calibration data only.
- Evaluate coverage-risk and selective-risk curves, class-wise coverage/error, missing-band, sparse-cadence, noisy, and OOD cases.
- Report reasons for abstention in API, report, and UI.
- Do not tune on final test data.

**Exit gate B4:** measurable risk reduction at declared coverage, with an explicit and tested abstention contract.

### B5. OOD and anomaly detection (WKS-08)

Treat these as separate methods and claims:
- OOD: deviation from the training distribution.
- Anomaly: unusual behavior relative to a scientifically declared reference population.
- Novelty prioritization: ranking for human follow-up, not proof of a new phenomenon.

For anomaly detection, define the scientific anomaly hypothesis, evaluation population, labels/adjudication process, statistical baselines, false-positive burden, sensitivity, robustness, and case-level review. Do not rename Isolation Forest OOD scores as astrophysical anomaly detection.

**Exit gate B5:** distinct anomaly method with independent or adjudicated evaluation and a documented false-positive burden. If the evidence is not available, retain NOT_MET/NOT_VERIFIED and do not claim discovery.

### B6. Explainability and independent evaluation (WKS-09, WKS-10)

- Bind SHAP/TreeSHAP outputs to exact model and feature-schema hashes.
- Run additivity, implementation sanity, perturbation, correlated-feature, seed/model stability, and subgroup checks.
- Explain individual predictions and global model behavior. State that SHAP explains model behavior, not physical causality.
- Use an untouched object-grouped independent test cohort.
- Add temporal and, where feasible, survey/source holdouts.
- Report class-wise metrics, confidence intervals, label uncertainty, population shift, and all exclusions.
- Preserve independent test data from model and threshold selection.

**Exit gate B6:** model-bound SHAP evidence and a locked independent evaluation report with explicit limits.

## 8. Workstream C — installed product and evidence

**Objective:** demonstrate the accepted scientific workflow through the installed Windows application and matching API/batch/report paths.

### C1. Contract and integration

- Freeze versioned contracts for source selection, raw observations, QC, features, dataset, model, calibration, abstention, anomaly, explanations, analysis run, and report.
- Keep DR24 explicit and selectable. Do not silently fall back to ALeRCE.
- Ensure GUI, API, and batch invoke the same validated application services.
- Keep raw source export separate from scientific analysis reports.
- Persist source, release, query, input hashes, software commit, feature/model/taxonomy/split versions, run ID, QC/exclusion ledger, output hashes, and status.
- Fail closed on missing model, unapproved dataset, invalid schema, incomplete retrieval, missing provenance, or unsupported inference path.
- Never generate mock predictions or synthetic confidence/anomaly values in a live demonstration.

### C2. Windows installation and runtime acceptance (WKS-11)

- Build from the exact candidate commit.
- Record installer SHA-256, signature status, build manifest, dependency lock, application/backend versions, and artifact identifiers.
- Install on a clean supported Windows machine without requiring Python, pip, Git, or terminal use.
- Verify launch, restart, workspace creation/open, API health, full workflow, failure states, uninstall, and user-data preservation.
- Record OS/build, machine resources, logs, screenshots/video, and acceptance script results.
- Hosted GitHub Windows runner evidence is not a substitute for target-machine or Park-machine acceptance.

### C3. API and batch parity (WKS-12)

- Test authentication/authorization where required, input validation, limits, timeout/retry behavior, empty/missing/malformed source responses, and error semantics.
- Compare GUI, single-object API, and batch outputs for the same pinned objects.
- Verify deterministic outputs within predeclared tolerances and identical provenance semantics.
- Record resource use and supported batch limits.

### C4. Reports and exports (WKS-13)

Reports and machine-readable exports must include:
- source and release;
- query and sample manifest;
- raw input hashes;
- QC policy and exclusions;
- feature schema and feature hash;
- model and calibration artifact hashes, if used;
- taxonomy and split references;
- predictions, probabilities, uncertainty, abstention, anomaly, and explanations only when supported;
- software commit and environment;
- limitations and validation status.

Test round-trip parsing, checksum verification, and reproducibility.

### C5. WKS-14 documentary crosswalk

- Preserve the original worksheet unchanged.
- Record its four phases, durations, budgets, and planned outputs.
- The submitted month-by-month grid has no phase start/end assignments. Do not invent month allocations, start dates, overlaps, or a replacement schedule.
- Map actual artifacts and evidence to the submitted phase outputs.
- Record deviations and incomplete outputs for Owner review.

The submitted plan states: Phase 1, 2 months / 1,500 million Rial; Phase 2, 1 month / 1,200 million Rial; Phase 3, 2 months / 1,600 million Rial; Phase 4, 1 month / 1,200 million Rial; total 6 months / 5,500 million Rial. These are submitted estimates, not verified actual spend or completion dates.

### C6. Documentation and commercialization (WKS-15)

- Maintain user manual, quick start, developer/API documentation, model card, data card, methods, limitations, release notes, upgrade/support instructions, and demonstrator script.
- Keep source-code, binary, dataset, catalogue, model, documentation, and dependency rights separate.
- The Owner's proprietary-ownership direction is recorded, but public repository visibility is not an open-source licence.
- Complete written limited Park evaluation/demo terms and third-party rights review before external distribution.
- Do not claim software registration, commercialization readiness, or legal approval without evidence.

**Exit gate C:** exact-commit installed application demonstration; GUI/API/batch parity; complete reports/exports; clean target-machine acceptance; documentation; rights/terms record.

## 9. Required end-to-end acceptance demonstration

Use a pinned sample manifest and the installed Preview 6 application. Demonstrate in this order:

1. Install and launch the application; create or open a workspace.
2. Select DR24 explicitly and retrieve pinned light curves.
3. Show source, release, object/filter context, raw row counts, hashes, missing data, and failures.
4. Inspect the raw light curve and QC report, including rejected rows and reasons.
5. Run versioned feature extraction and inspect schema, input hash, and output hash.
6. Load the approved model and show model/data/feature/taxonomy lineage.
7. Run classification and show only validated probabilities and uncertainty.
8. Demonstrate a justified abstention if the accepted policy supports it.
9. Run the separate anomaly method and show its evaluation context and limitations.
10. Open a SHAP explanation for an actual model result.
11. Run the same supported analysis through API and batch; compare outputs.
12. Export machine-readable results and a scientific report; verify hashes and provenance.
13. Present independent evaluation, split definition, Model Card, failure cases, and limitations.
14. Present the WKS-14 documentary crosswalk to the original worksheet.

If a capability is unavailable or not scientifically accepted, the application must state NOT_EVALUATED / NOT_VERIFIED / BLOCKED. Do not stage a fake result to satisfy the demonstration.

## 10. Dependency graph and execution order

```text
Owner scope + worksheet preservation
                 |
                 v
Source rights + source snapshots + label semantics
                 |
                 v
Exact IDs + identity groups + taxonomy + exclusion ledger
                 |
                 v
Frozen object-level Train / Validation / Calibration / Test splits
                 |
                 v
DR24 QC + independent feature validation
                 |
                 v
XGBoost / LightGBM training and fair comparison
                 |
        +--------+---------+
        |        |         |
        v        v         v
   Calibration Abstention  OOD / Anomaly
        |        |         |
        +--------+---------+
                 |
                 v
       SHAP + independent evaluation
                 |
                 v
       Stable scientific API contracts
                 |
                 v
       Installed GUI / API / batch / reports
                 |
                 v
       Clean target machine + Park evidence
                 |
                 v
       Final evidence audit and GO / NO-GO
```

Engineering contract and installer work may proceed in parallel, but it must not display unaccepted scientific outputs as live capabilities.

## 11. Work packages, owners, and deliverables

Owners below are roles, not claims that named external people have accepted assignments.

| Work package | Accountable role | Execution support | Deliverable | Exit condition |
|---|---|---|---|---|
| WP-00 Scope and evidence ledger | Project Owner | Scientific Documentation / QA | Current WKS-01–15 ledger and decision log | All claims mapped; no undocumented scope changes |
| WP-01 DR24 deterministic evidence | ZTF Data Specialist | Data Engineer / QA | Same-commit repeated v3 sample, raw hashes, QC and failure ledger | Exact source-backed evidence reviewed |
| WP-02 Label source and rights | Project Owner | Data Provenance / Legal reviewer | Source qualification and rights register | One approved source or explicit no-go |
| WP-03 Identity and grouping | Cross-Match Specialist | Astrometry / Data Engineer | ID fidelity report, ambiguity ledger, adjudicated sample, split-group contract | No unresolved cross-split aliases |
| WP-04 QC and feature correctness | Time-Series Statistician | Astroinformatics / QA | Numerical reference and sensitivity reports | Independent numerical review passes |
| WP-05 Model training | ML Scientist | MLOps | XGBoost/LightGBM artifacts and comparison report | Approved cohort and leakage-safe experiment |
| WP-06 Calibration and abstention | Statistical Validation Specialist | ML Scientist | Calibration and coverage-risk reports | Held-out evidence passes |
| WP-07 OOD and anomaly | Variable/Transient Astrophysicist | ML Scientist / Red Team | Separate OOD and anomaly reports | Distinct claims independently evaluated |
| WP-08 SHAP and independent test | Benchmark Specialist | ML Scientist / Red Team | SHAP stability and independent test reports | Model-bound evidence passes |
| WP-09 Product integration | Scientific Software Architect | Backend / Desktop / QA | Versioned contracts and E2E workflow | GUI/API/batch parity passes |
| WP-10 Windows acceptance | QA / Reliability Engineer | Desktop Engineer / Project Owner | Clean-machine test package | Target-machine evidence reviewed |
| WP-11 WKS-14/15 and legal package | Project Owner | Documentation / Legal | Phase crosswalk, manuals, rights/terms pack | Owner and legal review recorded |
| WP-12 Final red-team audit | Independent Red Team role | All workstream owners | Objection register and closure report | Every objection resolved or explicitly accepted as limitation |

## 12. Risks and fail-closed responses

| Risk | Response |
|---|---|
| No candidate dataset meets label and identity requirements | Do not train. Report unsupported classes and evidence gaps; request an Owner scope decision only if the worksheet target cannot be met. |
| Source IDs are lossy, ambiguous, or non-unique | Preserve raw tokens, quarantine ambiguous rows, and do not use unsafe split keys. |
| Cross-match is only positional | Mark POSITIONAL_CANDIDATE_ONLY; do not claim physical identity. |
| DR24 Object Table lacks transient-only objects | Limit claims to the reference-seeded DR24 Lightcurves population; do not claim full transient-alert coverage. |
| QC policy changes class/cadence representation | Keep raw rows, compare policies, quantify selection effects, and do not promote a diagnostic mask to production. |
| Calibration or abstention degrades under shift | Report subgroup/shift failure; use explicit abstention or block the claim. |
| OOD is mistaken for anomaly | Keep methods, metrics, and UI labels separate. |
| SHAP is misread as physical causality | State model-behavior interpretation limits. |
| CI source jobs are skipped | Keep evidence NOT_VERIFIED; obtain exact source-backed run and artifacts. |
| LSDB reports an 8.0 GB estimated catalogue size during bounded retrieval | Keep the sample bounded; measure peak memory and inspect query/partition execution before increasing sample size or running full-catalogue computations. |
| Windows runner differs from Park machine | Require target-machine acceptance and record environment. |
| Rights or distribution terms are incomplete | No external distribution or release. |

## 13. Project Owner actions required

The following cannot be completed by repository automation alone:

1. No further source permission decision is required for non-commercial research. The technical team must implement the source manifest, attribution and permitted-use controls. Commercial redistribution remains a separate future decision.
2. Provide access to a clean supported Windows target machine, or run the documented clean-install acceptance and return the evidence bundle.
3. Arrange domain-scientist adjudication for the manually reviewed identity and anomaly evaluation samples. The role-based think tank is not a substitute for independent human adjudication.
4. Confirm written Park evaluation/demo terms and any required confidentiality or distribution restrictions.
5. Approve any change to scientific target, taxonomy, cohort, acceptance threshold, cost, or scope before implementation.

No raw scientific datasets, credentials, or large private artifacts should be uploaded to GitHub.

## 14. Definition of Done

Phase Alpha / Preview 6 is ready for final review only when:

- The original worksheet remains unchanged and all 15 claims have a current, traceable disposition.
- The approved dataset has exact revision and hashes, label provenance, rights record, identity/grouping policy, inclusion/exclusion ledger, and immutable object-level splits.
- WKS-01, WKS-03, and WKS-04 have exact-commit source-backed and independently checked evidence.
- WKS-05 through WKS-10 have reproducible model-bound evidence on the approved cohort, or remain visibly BLOCKED/NOT_VERIFIED and prevent claims that depend on them.
- GUI, API, batch, reporting, and exports execute the same accepted workflow.
- WKS-11 through WKS-13 have clean target-machine evidence and reproducibility evidence.
- WKS-14 is a faithful documentary crosswalk; no blank month grid has been invented.
- WKS-15 documentation, proprietary ownership notices, third-party rights, and Park evaluation terms are reviewed.
- Exact-release-commit CI, CodeQL, Product Scope, required source-backed workflows, and Windows build checks pass; required jobs are not skipped.
- The independent red-team report has no unresolved critical objection.
- The Project Owner records the final GO/NO-GO decision.

**A blocked scientific claim cannot be converted to PASS by documentation, a demo, or an Owner waiver.** The Owner may narrow the release claims only through an explicit, traceable scope decision that remains consistent with the controlling worksheet and acceptance authority.

## 15. Immediate next actions

1. Complete the fixed-OID DR24 retrieval repeat on the exact 200-OID manifest from the v3 attempt-2 artifact. Compare raw epoch CSV hashes, per-OID epoch counts, payload summaries, QC summaries, source schema metadata and missing/failure ledgers across two runs. Workflow run 48102653872 is the first fixed-OID execution; its result is pending.
2. Diagnose the v3 sampling instability separately from Lightcurves retrieval. Attempts 2 and 3 selected the same 200 HEALPix strata and the same HATS partition per stratum, but selected OID lists had zero overlap. The sampler source blob and runtime versions matched. Do not call the v3 live-source sampler deterministic. See [the repeatability addendum](evidence/DR24_SKY_STRATIFIED_200_REPEATABILITY_ADDENDUM_2026-12-08.md).
3. Review the exact source-backed validation evidence in [the 2026-12-08 source-run report](evidence/PHASE_ALPHA_SOURCE_BACKED_VALIDATION_EVIDENCE_2026-12-08.md). DR24/ALeRCE acquisition, label-source snapshots, provenance probe and benchmark/lifecycle contracts passed in run 48101074395. The immutable historical reference passed in separate run 48013611385. Do not repeat the 1.18 GB archive acquisition unless its manifest or source bytes change.
4. Revalidate the group-safe StarEmbed derivative on exact pinned bytes. Preserve the DR23/DR14 lineage caveat and the publisher split-overlap restriction.
5. Resolve the 81 LEAVES conflicting source IDs under an explicit label policy. Preserve the original source labels and all conflict records.
6. Complete source-native identity and grouping qualification. Keep positional Gaia/DR24 associations as candidates until independent adjudication supports physical identity.
7. Keep real-data model training, calibration and independent testing blocked until a labelled cohort and immutable group-aware split manifests pass the fail-closed gates.
8. Independently validate DR24 QC and feature values beyond the bounded implementation checks. Keep diagnostic masks separate from production QC policy.
9. Continue product contract and installer work without enabling unvalidated classifier, uncertainty, or anomaly claims.
10. Refresh the acceptance manifest from exact-head artifacts. Preserve every skipped job as NOT_VERIFIED and retain the exact source, model, taxonomy, split, schema and provenance hashes.
11. Run target-machine acceptance and obtain the required Project Owner/legal evidence before any publication decision.

## 16. Evidence refresh — 2026-12-08

The following results supersede earlier statements that the source-backed jobs were still skipped or the third DR24 run was still in progress.

### 16.1 Source acquisition and provenance

[Scientific Validation run 48101074395](https://github.com/saeed92m/ztf-classifier/actions/runs/48101074395) completed successfully from the PR #399 source tree plus a documentation-only trigger commit. Its benchmark/lifecycle contract, StarEmbed/LEAVES snapshot, source provenance probe, and DR24/ALeRCE source-evidence jobs all passed.

- DR24 Objects Table: 150 rows, lexicographic HATS OID selection, response SHA-256 `4cc5827cd077252ceca99af587e4091e5cb5b4e7ca00a45d0d3a07bbfaaa52c7`.
- Live ALeRCE reference: 150 rows, response SHA-256 `5ecdeff0edc52bd7ba920acdf2a28847aa0ed7826d48c15671b1c3db493b8e7d`.
- StarEmbed: five pinned Parquet hashes matched; 42,585 rows.
- LEAVES: 1,112,515 rows; file SHA-256 matched the previous audit; 81 conflicting source IDs remain.
- Five registered source endpoints were reachable. Reachability is provenance evidence, not ground truth.

The immutable historical ALeRCE reference passed in separate [run 48013611385](https://github.com/saeed92m/ztf-classifier/actions/runs/48013611385). Its artifact manifest verifies the expected archive MD5, SHA-256 and all three required members. Run 48101074395 skipped this heavy stage; the previous successful immutable artifact is retained.

### 16.2 DR24 sampling repeatability

The third DR24 sample/QC run [48078531950](https://github.com/saeed92m/ztf-classifier/actions/runs/48078531950) completed successfully. It returned 200/200 OIDs and 26,607 epochs with no retrieval-accounting failures.

However, attempts 2 and 3 selected the same 200 strata and same HATS partition per stratum, but had zero OID overlap. Both used the same sampler source blob and runtime versions. The evidence does not distinguish remote partition content changes from LSDB/Dask seeded-sampling behavior. **WKS-01 remains PARTIAL; repeatability is NOT_VERIFIED.**

A fixed-OID retrieval experiment is running as [run 48102653872](https://github.com/saeed92m/ztf-classifier/actions/runs/48102653872). It reuses the exact OID manifest from attempt 2. Its purpose is to test Lightcurves payload stability separately from Object Table sample selection.

### 16.3 Scientific gate

Source acquisition and provenance now have PASS evidence. Scientific cohort approval remains NOT_GRANTED. StarEmbed split overlap and lineage limitations remain. LEAVES label conflicts remain unresolved. ALeRCE is reference-only. The 150-row DR24 source subset is unlabelled and lexicographic. No independent astrophysical truth cohort, locked calibration cohort or untouched independent test cohort is approved.

No real-data model training or independent model-performance validation was performed by run 48101074395. Exploratory model results from other branches do not replace these missing prerequisites.

**Current decision remains: Phase Alpha OPEN; Preview 6 NO-GO.** This evidence refresh closes the source-acquisition workflow gap. It does not close the scientific model-validation gate.
