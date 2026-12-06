# Phase Alpha — 16-Role Second-Round Evidence Review

**Document ID:** ZTF-ALPHA-16R-R2-2026-12-05  
**Date:** 2026-12-05  
**Review type:** Internal, role-based second-round review  
**Status:** Review completed; Phase Alpha remains OPEN  
**Parent:** `PHASE_ALPHA_16_ROLE_INTERNAL_REVIEW_2026-12-05.md`  
**Evidence window:** PRs #372, #376, #377, #378, #379 and their pinned workflow artifacts

> This is an internal role-based review. It does not mean that 16 people or external specialists participated. The roles below are simulated technical perspectives based on repository evidence and independently inspected workflow artifacts. They are not external endorsements.

## 1. Executive decision

The previous 16-role review is materially stronger after the new experiments. The team now has three useful, artifact-backed results:

1. A three-seed StarEmbed experiment on one fixed seven-class cohort.
2. A 129-OID ZTF DR24 full-lightcurve retrieval and raw-payload QC pilot.
3. An epoch-aware Gaia DR4 positional association pilot for the same DR24 candidate set.

These results close bounded engineering and experiment questions. They do not close Phase Alpha.

**Decision: BLOCKED / OPEN. No WKS claim is promoted to PASS.**

The highest-priority next task is the deterministic sky-stratified DR24 population sample already tracked by Issue #375. The 129-OID sample is conditioned on an ASAS-SN cross-match and nine known classes. It cannot estimate DR24 population quality or selection bias.

Do not start another StarEmbed training run now. The three-seed comparison is sufficient to measure model-seed sensitivity on the current fixed split. The next model work should address RRd weakness under a predeclared validation-only plan. Keep the final test set untouched.

## 2. Evidence inspected and integrity checks

### 2.1 DR24 full-lightcurve artifact

- Workflow: [47551108668](https://github.com/saeed92m/ztf-classifier/actions/runs/47551108668)
- Artifact: `15946711240`
- ZIP SHA-256: `3da31936abe7170c442d4845a83377ad70d14e92e730825f94ff6e1f74d027f6`
- Independent local SHA-256 verification: MATCH
- Sample manifest: 90 ASAS-SN objects, nine class strata, producing 129 distinct DR24 OIDs from 41 source IDs.
- Selection: DR24 g/r candidate rows, separation <= 1 arcsec, and `ngoodobsrel > 0`.

Verified from the downloaded artifact:

- 129 requested OIDs; 129 returned; zero missing OIDs.
- 13 indexed batches; batch size at most 10.
- 52,347 epoch rows.
- All 129 payload row counts match catalogue `nepochs`.
- All HMJD, magnitude and magnitude-error values are finite.
- All magnitude errors are positive.
- Zero duplicate HMJD values within an OID.
- filterid 1 = g: 22,068 epochs; filterid 2 = r: 30,279 epochs.
- Strict-clean `catflags == 0`: 45,715 rows (87.33%).
- Bit-15-clear diagnostic: 46,765 rows (89.34%).
- 1,050 rows have nonzero flags while bit 15 is clear.
- 28 OIDs have fewer than 50 epochs; 51 have fewer than 100.
- Median per-OID baseline: 2,654.85 days; median per-OID median cadence: 2.00 days.

Interpretation:

The retrieval and raw-preserving QC path works for this bounded sample. The QC fractions are diagnostics. They are not approved production thresholds. The sample is class-stratified and cross-match-selected, not a representative sky-stratified sample. Its results cannot be generalized to the DR24 population.

### 2.2 Gaia DR4 association artifact

- Workflow: [47552521812](https://github.com/saeed92m/ztf-classifier/actions/runs/47552521812)
- Artifact: `15946551424`
- ZIP SHA-256: `78de8872e686bcb8ab9d9ddc41f4df517311059618e57431e371074412e34ece`
- Independent local SHA-256 verification: MATCH
- Gaia candidates: 554 rows for 41 ASAS-SN sources.
- Gaia classifier labels used: false.
- Proper motion was applied to 527 candidate rows.

Verified result:

- 40 sources have one Gaia candidate within 1 arcsec.
- One source has multiple Gaia candidates within 1 arcsec.
- 123 of 129 DR24 OID rows are within 1 arcsec of a unique Gaia candidate propagated to J2000.
- Six OID rows remain ambiguous.
- All 129 output rows retain `physical_identity_confirmed=false`.

Interpretation:

This is positional consistency, not physical identity. The DR24 object-position epoch is not established by the candidate table. The ASAS-SN source-position uncertainty is not present. The current uncertainty combination omits covariance terms. A 30-arcsec search cone may miss extreme proper-motion objects. No candidate can enter an accepted training identity ledger from this result alone.

### 2.3 StarEmbed model artifacts

Artifacts downloaded and independently re-hashed:

| Seed | Workflow | Artifact | ZIP SHA-256 |
|---:|---:|---:|---|
| 42 | 47550493219 | 15945303762 | `b0f8e5affbe65387b33fe269f0c6403e54c3be81403d0980c666696001028b39` |
| 43 | 47552155565 | 15946760478 | `4453070d95b428b60a034a8aeb43b54b5958c34e089e1378e8c7bb1f8be39410` |
| 44 | 47552155565 | 15946351980 | `b827f3c921bb84860b97995d293078bb590c7e6e4e95416c3c9ecf188a8cae89` |

All three artifacts use:

- Dataset revision: `33046797fb619f93a991aa4e38a9dc36f27e2d24`.
- Source-manifest SHA-256: `2c117947af8fc2c137fd948235208a4bfa97a9f3123b5bd48acd1ed3dae3efd6`.
- 52 features and the same seven-class order.
- The same cohort counts: 27,996 train; 3,967 validation; 7,953 test; 1,039 OOD.
- Identical source-ID hashes for temperature, abstention and conformal validation roles.
- The same object-level split and the same curated exclusions.

I recalculated the three-seed means and sample standard deviations from the three downloaded `model_metrics.json` files. They match the report.

| Metric | XGBoost mean ± SD | LightGBM mean ± SD |
|---|---:|---:|
| Accuracy | 0.8965 ± 0.0012 | 0.9036 ± 0.0006 |
| Balanced accuracy | 0.8080 ± 0.0068 | 0.7812 ± 0.0026 |
| Macro F1 | 0.7871 ± 0.0068 | 0.7829 ± 0.0025 |
| Weighted F1 | 0.8998 ± 0.0012 | 0.9042 ± 0.0007 |
| Log loss | 0.3104 ± 0.0002 | 0.2912 ± 0.0024 |
| Multiclass Brier | 0.1596 ± 0.0004 | 0.1455 ± 0.0015 |
| ECE, 15 bins | 0.0077 ± 0.0019 | 0.0057 ± 0.0011 |

These are descriptive statistics across model seeds. They are not confidence intervals. The three runs share one source revision, one fixed split and one test set. They measure model-seed sensitivity, not source shift, sampling uncertainty or cross-survey generalization.

Class-level warnings:

- RRd mean F1: XGBoost 0.4848; LightGBM 0.4278.
- RRd test support: 83 objects.
- At target miscoverage 10%, RRd conformal coverage: XGBoost 42.2–44.6%; LightGBM 27.7–31.3%.
- Marginal conformal coverage is near 90%. This does not establish class-conditional coverage.
- Isolation Forest OOD ROC-AUC: 0.6277–0.6379. Confidence-based OOD ROC-AUC is also weak.
- The publisher's `anom` split contains known catalogue classes held out from the in-distribution taxonomy. It is not a general astrophysical anomaly reference.
- SHAP rank stability is 0.9979–0.9990 and additivity error is below 8.2e-6. Sanity, perturbation, correlated-feature and subgroup tests remain open.

The per-run `run_manifest.json` files still contain `multi_seed_reproducibility=false`. The aggregate report demonstrates that three seeds were compared, but the aggregate status is not written back into the immutable per-run artifacts. Keep this distinction explicit. Do not edit or relabel the historical artifacts.

The seed-43/44 training workflow uploaded both artifacts, then failed in a post-run assertion because it expected the wrong manifest status. The assertion was corrected in the current workflow source. The corrected heavy workflow was not rerun. Therefore, artifact generation is verified, but a clean end-to-end rerun of the corrected multi-seed workflow is not verified.

The StarEmbed source manifest declares MIT for the pinned dataset. It also records that source-generation lineage is unresolved: the dataset audit says ZTF DR23, while an upstream query script points to ZTF DR14 and a different dataset namespace. The run manifests record `source_generation_lineage_fully_reconstructed=false` and `source_rights_fully_cleared=false`. This is not evidence that the declared MIT use is prohibited. It is a real provenance and upstream-rights limitation. Keep this model experimental and do not claim full lineage or independent truth.

## 3. Second-round role findings

| # | Exact role from the think-tank charter | Second-round finding | Decision |
|---:|---|---|---|
| 1 | Chief Scientist / PI | Evidence supports a seven-class catalogue-labelled variable-star experiment. It does not support the 15-class production claim or transient-discovery claims. | PARTIAL |
| 2 | ZTF Survey & Data Specialist | HATS indexed retrieval and raw-payload checks passed for 129 OIDs. Public-release eligibility, representative sky coverage and population selection bias remain open. | PARTIAL |
| 3 | Variable & Transient Astrophysicist | The StarEmbed OOD split is not a scientifically defined rare-transient/anomaly set. | NOT_MET |
| 4 | Astronomical Statistics & Time-Series Specialist | Overall model-seed variation is small. RRd performance and class-conditional conformal coverage are poor. Test support is imbalanced. | PARTIAL |
| 5 | Astroinformatics & Big-Data Engineer | Artifact hashes, OID counts, batch records and payload row counts are reproducible for the bounded pilots. The DR24 sample design is not population-representative. | PARTIAL |
| 6 | Cross-Matching & Astronomical Catalog Specialist | 123/129 positional matches are unique within 1 arcsec after Gaia propagation; six remain ambiguous. Epoch and uncertainty evidence is insufficient for identity confirmation. | BLOCKED |
| 7 | Senior AI & Machine Learning Scientist | XGBoost leads in balanced accuracy and macro F1; LightGBM leads in accuracy, weighted F1, log loss and Brier score. No universal winner is established. | PARTIAL |
| 8 | Scientific Validation & Benchmark Design Specialist | Fixed-split, three-seed comparison is verified. Source lineage, label semantics and independent cross-survey evaluation are not. | BLOCKED |
| 9 | Senior Scientific Software Architect | The 52-feature, seven-class experiment remains separate from the frozen 42-feature, 15-class production registry. This is the correct architecture boundary. | PASS — architecture separation only |
| 10 | Senior Backend & Platform Engineer | No accepted Preview 6 model endpoint or integrated inference workflow is demonstrated by these experiments. | NOT_VERIFIED |
| 11 | MLOps, DevOps & Infrastructure Security Specialist | Artifact hashes and isolated branches are sound. The corrected multi-seed heavy workflow has not been rerun; PR #379 has only a Scientific Validation workflow at its exact head. | PARTIAL |
| 12 | QA & Reliability Engineer | Contract tests pass. Source-backed jobs are skipped in the PR validation workflows. A skipped job is not scientific validation. | PARTIAL |
| 13 | Scientific UX/UI Designer | No new model result is integrated into the frozen Preview 5.5 workbench. Uncertainty and provenance presentation remain unverified. | NOT_VERIFIED |
| 14 | Product Manager & Commercialization Strategist | The work is useful laboratory evidence, but the usable Preview 6 prototype and worksheet acceptance remain incomplete. | PARTIAL |
| 15 | Scientific Documentation & Technical Communication Specialist | The evidence and limitations are now recorded. The second-round review must remain linked to exact artifacts and workflow runs. | PARTIAL |
| 16 | Independent Evaluator & Red Team Member | The main risks remain source-lineage ambiguity, unconfirmed identities, nonrepresentative DR24 sampling, RRd undercoverage, weak OOD detection and no independent cross-survey evaluation. No independent external review has occurred. | BLOCKED |

## 4. CI and repository state

At the time of this review:

- PR #372: CI, Scientific Validation, Product Scope Audit and CodeQL completed successfully at its exact head. The three source-backed Scientific Validation jobs were skipped.
- PR #376: all four workflow groups completed successfully at its exact head. The source-backed acquisition and historical-reference jobs in Scientific Validation were skipped. Its separate DR24 retrieval workflow produced the verified artifact above.
- PR #377: CI, Scientific Validation, Product Scope Audit and CodeQL completed successfully. Source-backed Scientific Validation jobs were skipped.
- PR #378: all four workflow groups completed successfully. Source-backed Scientific Validation jobs were skipped. Its separate Gaia workflow produced the verified artifact above.
- PR #379: the exact-head Scientific Validation contract job passed. The source-backed jobs were skipped. No exact-head CI, CodeQL or Product Scope Audit run was found. The earlier seed-43/44 heavy workflow failed after artifact upload and was not rerun after the assertion fix.

All five PRs remain open and unmerged. PRs #376–#379 are drafts. No main-branch change, merge, tag or release was made. Main remains at `56f502f70e82eaa03c36dc8fa58c643a27da4917`.

## 5. Updated claim disposition

| Claim | Status | Second-round reason |
|---|---|---|
| WKS-01 — DR24 ingestion | PARTIAL | Full light curves are retrieved for 129 OIDs. The sample is cross-match/class selected, not a sky-stratified public-population sample. |
| WKS-02 — labelled data and provenance | BLOCKED for accepted cohort | StarEmbed training was exploratory and authorized for non-commercial research. The source lineage, catalogue-label limits, physical identity and independent reference requirements remain unresolved. |
| WKS-03 — preprocessing and QC | PARTIAL | Raw-preserving QC and two diagnostic flag policies are measured. Feature-specific flag effects and population selection bias are not. |
| WKS-04 — feature engineering | PARTIAL | The 52-feature StarEmbed path is measured for one source. DR24-native features and the frozen 42-feature baseline are separate and not fully validated by this experiment. |
| WKS-05 — XGBoost/LightGBM | BLOCKED for accepted cohort | Three-seed results exist on one catalogue-labelled cohort. No accepted Preview 6 cohort or independent cross-survey test exists. |
| WKS-06 — calibration and uncertainty | PARTIAL | Temperature scaling, bootstrap and marginal conformal results are measured. RRd class coverage is poor. |
| WKS-07 — abstention | PARTIAL | Risk/coverage is measured on the fixed experiment. Sparse, missing-band, noisy and independent OOD conditions remain untested. |
| WKS-08 — anomaly detection | NOT_MET | Current OOD metrics are weak and do not evaluate a defined astrophysical anomaly target. |
| WKS-09 — explainability | PARTIAL | SHAP additivity and rank stability are measured. Sanity, perturbation, subgroup and correlated-feature tests remain open. |
| WKS-10 — independent evaluation | NOT_VERIFIED | No qualified independent cross-survey test set has been evaluated. |

No WKS claim is PASS. The internal software-architecture role's PASS applies only to keeping the experimental registry separate from production. It does not promote any scientific claim.

## 6. Red-team decisions and execution order

### Priority 1 — Issue #375: representative DR24 sample

Proceed with the existing issue. Do not reuse the 129-OID ASAS-SN candidate list as a population sample.

Required sampling design:

1. Define the sampling frame as public/released DR24 objects with explicit release eligibility.
2. Use fixed equal-area sky strata, not the adaptive HATS leaf partitions as if they were equal-area sample units.
3. Record the population/coverage mask, stratum definition, seed, inclusion probability or sampling weight, selected OIDs and coordinates.
4. Preserve sparse, single-band, multi-band, crowded-field and partition-boundary cases.
5. Keep a separate diagnostic subset for missing or empty retrievals. Do not silently replace failed selections.
6. Retrieve a bounded sample in indexed batches and preserve every raw epoch.
7. Report QC and missingness by spatial stratum, filter, field/quadrant, cadence, magnitude and observation count.
8. Validate feature calculations separately from the frozen v0.2.0 42-feature contract.
9. Keep classification `NOT_EVALUATED`. The sample has no labels.

### Priority 2 — Identity ledger

Use the Gaia pilot only as a candidate ledger. Establish the DR24 position epoch and the source-coordinate uncertainty model. Preserve all six ambiguous OID rows. Do not promote any row to confirmed identity without additional evidence.

### Priority 3 — RRd diagnosis

Do not run more random seeds. Use training and validation data only to investigate class support, feature distributions, label quality, confusion pathways and class-conditional coverage. Predeclare the comparison. Keep the current test set locked. If the issue cannot be corrected without changing the scientific target or taxonomy, retain abstention and report the limitation.

### Priority 4 — Independent transient/anomaly evidence

Keep supervised variable-star classification, known-class OOD detection and astrophysical anomaly discovery as separate claims. Define the anomaly hypothesis and false-positive budget before selecting a method. The current StarEmbed `anom` split cannot serve as the anomaly truth set.

### Priority 5 — Prototype integration

Do not connect the experimental model to the production registry. Define a separate experimental API contract only after the data/identity/feature interfaces are stable. Preserve Preview 5.5 UI/UX and the v0.2.0 42-feature contract.

## 7. Scope and governance

- Preview 6 purpose remains `NONCOMMERCIAL_RESEARCH_PREVIEW`.
- Public/free data may be used for non-commercial research when the published terms support the intended use. Record actual terms, attribution, version, source IDs and hashes.
- The StarEmbed dataset card declares MIT. Its upstream generation lineage is unresolved. This review does not infer that use is prohibited, and it does not claim that all upstream rights are fully cleared.
- Gaia DR4 astrometry is used under its declared CC BY-NC 3.0 IGO terms with attribution. Gaia classifier labels were not used.
- Do not redistribute datasets, derived datasets, model weights or artifacts unless the exact terms permit it.
- Preserve the frozen v0.2.0 baseline and Preview 5.5 UI.
- CPVS membership discrepancy remains a separate audit and does not block Preview 6.
- The original v0.2.0 production model artifact remains deferred under Issue #282. Do not substitute an experimental artifact.

## 8. Final internal opinion

The team has verified useful acquisition, QC, positional-association and model-experiment capabilities. The next bottleneck is not more generic model training. It is representative DR24 sampling, source identity, scientifically valid labels, and independent evaluation.

**Proceed with Issue #375. Keep Phase Alpha OPEN. Do not promote a model, close a scientific gate, merge, or release from this review.**
