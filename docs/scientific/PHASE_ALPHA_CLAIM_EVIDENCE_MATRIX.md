# Phase Alpha — Scientific Claim and Evidence Matrix

**Document ID:** ZTF-ALPHA-MTX-001  
**Status:** Initial audit matrix — open and subject to exact-head revalidation  
**Parent:** ZTF-ALPHA-SCI-001  
**Rule:** Status describes available evidence, not task completion.

## Status vocabulary

- **PASS:** the exact claim passed its declared scientific acceptance test and has inspectable evidence.
- **PARTIAL:** a bounded part passed; the full claim is not established.
- **BLOCKED:** a required prerequisite is absent or disallowed.
- **NOT_VERIFIED:** code or a proposal exists, but the required scientific evidence is absent.
- **NOT_MET:** the current method does not satisfy the claim.
- **OUT_OF_SCOPE:** explicitly excluded by the approved scope; do not silently reintroduce.

A CI job that is skipped is not a PASS. A test fixture is not external scientific evidence. A source retrieval is not a label validation. A model output is not ground truth.

## Claim matrix

| Worksheet claim | Scientific question | Audited status | Alpha work required | Minimum acceptance evidence |
|---|---|---|---|---|
| WKS-01 — DR24 ingestion | Are source-native observations retrieved completely and interpreted correctly? | PARTIAL | Pin source release/query/schema; verify object and epoch identity; preserve raw payload; audit retrieval completeness, missingness and source failures | Exact source/query manifest, object and payload hashes, source-native identifiers, reproducible retrieval report, failure and missing-record ledger |
| WKS-02 — labelled data and provenance | Are labels valid for the stated scientific target and usable under published terms? | BLOCKED | Use qualified non-commercial sources; reconcile source lineage, taxonomy, duplicates, identity and label semantics; keep ALeRCE as reference lane | Source terms decision, exact revision/hashes, taxonomy, label provenance, exclusions, ambiguity ledger and independent source review |
| WKS-03 — preprocessing and QC | Do QC rules reject invalid measurements without creating unacceptable scientific selection bias? | PARTIAL | Validate DR24 flag semantics; compare strict and permissive policies; study missingness, cadence, calibration and class-dependent exclusions | Raw-preserving audit, QC policy version, per-reason counts, sensitivity report, numerical edge tests and selection-bias analysis |
| WKS-04 — feature engineering | Are features mathematically correct, reproducible and appropriate for the declared observation regime? | PARTIAL | Validate frozen 42-feature baseline and experimental 56-slot DR24 schema independently; check units, cutoffs, eligibility and numerical stability | Feature definitions, source columns, units, reference implementation/fixtures, temporal leakage audit, output hashes and per-feature validation report |
| WKS-05 — XGBoost/LightGBM | Do models generalize on an approved labelled cohort under a fair experiment? | BLOCKED | Approve labelled cohort first; register split and search protocol; compare both models on identical inputs and tuning budget | Approved cohort, split hashes, leakage report, model hashes, class-wise metrics, confidence intervals and independent test report |
| WKS-06 — calibration and uncertainty | Do predicted probabilities and uncertainty estimates correspond to observed outcomes? | NOT_VERIFIED for Preview 6 | Separate calibration from test data; measure class-wise and subgroup calibration; evaluate under temporal/source shift | Locked calibration split, reliability diagrams, Brier/log-loss, calibration uncertainty and shift analysis |
| WKS-07 — abstention | Can the system safely reject predictions when evidence is insufficient? | NOT_VERIFIED end-to-end | Predeclare abstention rule; measure accepted-prediction risk against coverage; test sparse, noisy, missing-band and OOD inputs | Versioned policy, coverage-risk curves, per-class results, failure cases and independent test evidence |
| WKS-08 — anomaly detection | Does a distinct method identify scientifically meaningful anomalies rather than merely unfamiliar inputs? | NOT_MET | Define anomaly hypothesis and evaluation population; compare statistical baselines and candidate methods; quantify false-positive burden; require follow-up evidence | Distinct anomaly method, labelled/expert-reviewed evaluation, false-positive analysis, robustness study and case-level evidence |
| WKS-09 — explainability/SHAP | Are explanations faithful, stable and correctly limited to model behavior? | NOT_VERIFIED | Evaluate exact accepted model/schema; run sanity, additivity, perturbation and stability checks; inspect correlated features | Reproducible SHAP artifacts, sanity/stability reports, subgroup analysis and interpretation limits |
| WKS-10 — independent evaluation | Does performance hold on objects and observations not used in training, selection or calibration? | NOT_VERIFIED | Use object-grouped, temporal and source/survey holdouts; assess label quality and population shift | Locked independent cohort, group/time leakage report, per-class metrics, confidence intervals and reproducible report |

## Cross-cutting scientific controls

| Control | Required for | Acceptance evidence |
|---|---|---|
| Baseline immutability | WKS-04 to WKS-10 | Hash-verified v0.2.0 dataset, feature schema, model identity and class order; no mutation |
| Label ontology | WKS-02, WKS-05, WKS-10 | Versioned taxonomy and explicit mapping states; no forced class mapping |
| Physical-source identity | WKS-01, WKS-02, WKS-05, WKS-10 | Source IDs, identity groups, match ambiguity and object-level split manifest |
| Temporal causality | WKS-03, WKS-04, WKS-05, WKS-10 | Cutoff-aware feature audit and future-observation leakage report |
| Selection bias | WKS-02, WKS-03, WKS-05, WKS-10 | Inclusion/exclusion ledger and source/class/cadence subgroup analysis |
| Reproducibility | All scientific claims | Commit, environment, source hashes, configs, seeds, manifests, outputs and command logs |
| Independent challenge | All final claims | Red-team report and explicit disposition of every objection |

## Phase boundary

WKS-01 through WKS-10 contain the primary scientific evidence path. Engineering work may be needed to make these tests executable, but it must remain limited to scientific evidence generation during Alpha.

WKS-11 through WKS-13 and WKS-15 are primarily product/engineering acceptance claims and are assigned to Phase Beta, except that their scientific input/output contracts must be defined during Alpha.

WKS-14 is documentary traceability to the original worksheet. It is not a scientific software feature and does not authorize a new internal execution calendar.

## Immediate blockers

1. No labelled Preview 6 cohort is approved.
2. StarEmbed's DR23/DR14 source-lineage discrepancy remains; raw split overlap must remain visible separately from any group-safe derivative. The publisher-declared MIT terms support non-commercial experiments.
3. LEAVES terms are compatible with non-commercial research under CC BY 4.0 and the Gaia component's CC BY-NC 3.0 IGO notice. Label conflicts, identifier quality and taxonomy require resolution.
4. Legacy v0.2.0 production-weight authentication remains unresolved but is explicitly deferred until after Preview 6 by Issue #282; it is not an Alpha acceptance gate unless the Project Owner reopens that scope. Preserve the limitation and do not substitute the lab-smoke artifact.
5. DR24 QC policies are diagnostic, not production-approved.
6. The DR24-native feature schema has not been independently validated as a model input.
7. No Preview 6 independent model evaluation is established.
8. Calibration, abstention, anomaly and SHAP evidence is incomplete or absent.

## Prohibited shortcuts

- Do not train on unapproved labels.
- Do not promote ALeRCE outputs to ground truth.
- Do not merge source taxonomies to increase sample count.
- Do not use random row splits when object identity or repeated observations can cross splits.
- Do not select thresholds on the final test set.
- Do not use OOD as a synonym for astrophysical anomaly.
- Do not call SHAP a causal explanation.
- Do not call skipped source-backed jobs successful validation.
- Do not change the v0.2.0 baseline to make a new data source fit.

## Review record

This matrix is a role-based 16-specialty review plan. It is not a record of external expert participation. Each claim must receive named reviewer sign-off and evidence links before its status changes.


## Source qualification update — 2026-12-03

See [Phase Alpha Scientific Source Qualification Register](PHASE_ALPHA_SOURCE_QUALIFICATION_REGISTER.md) for the detailed source findings and acceptance gates.

Newly verified external-source constraints:
- DR24 mixes Public and Private Survey epochs. All i-band epochs in DR24 are from Private Survey time.
- Objects Table collapsed metrics can include unreleased epochs; `nobsrel` and `ngoodobsrel` describe released epochs. The public lightcurve population must not be inferred from all-program counts.
- DR24 `hmjd` is heliocentric-based and exposure-midpoint; `mag` assumes g-r=0 in AB; `magerr` excludes zeropoint/systematic uncertainty; `catflags` must remain bit-aware.
- The Objects Table is reference-image seeded and is not a complete single-epoch transient catalogue.
- StarEmbed is a seven-class periodic-variable benchmark candidate. Its held-out `anom` split is a known-class OOD experiment, not evidence of generic astrophysical anomaly discovery. Source lineage and exact upstream reuse terms remain open.
- LEAVES is a multi-survey dataset (ASAS-SN, Gaia DR3 and ZTF DR2), not raw DR24. NADC lists CC BY 4.0; Gaia DR3 variability-classifier results separately display CC BY-NC 3.0 IGO. Both are compatible with non-commercial research when attribution and component provenance are retained.

These findings refine the source plan. They do not change any claim to PASS. WKS-01 remains PARTIAL, WKS-02 and WKS-05 remain BLOCKED, and WKS-03/WKS-04 remain PARTIAL until project-native source-backed evidence is generated and reviewed.


## Exact-head evidence refresh — 2026-12-08

This section refreshes evidence only. It does not change the audited statuses above, the acceptance criteria, or the frozen v0.2.0 baseline.

### WKS-01 — DR24 ingestion remains PARTIAL

- PR #376 retrieved 129/129 requested DR24 OIDs and 52,347 epochs in 13/13 batches. A second retrieval returned the same OID set and byte-identical epoch CSV, summary, QC, and returned-ID payload hashes.
- The 129-OID sample came from a 41-source positional candidate set. It is not a representative population sample and does not establish physical identity.
- PR #385 current head `6080f703463c0e7fe2224f5f256a4b0a845162d4`: exact-head engineering CI run 47920372796 passed all eight jobs. Exact-head Scientific Validation run 47920372890 skipped source-backed provenance, immutable ALeRCE, and DR24/ALeRCE jobs.
- Source-backed run 47920364097 completed successfully on the exact head: 200/200 OIDs, 200 unique order-3 HEALPix strata, 20/20 batches, 15,494 epochs, and zero missing OIDs. It reported no epoch-count mismatches, filtercode/filterid mismatches, zero-epoch OIDs, or ngoodobsrel-exceeds-payload OIDs. Artifact 16112150153 was downloaded; ZIP and internal epoch/QC/summary/sample hashes were independently recomputed and match the manifest. The sample explicitly records physical_identity_confirmed=false and scientific_status=COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL. Attempt 2 and the repeatability limitation are recorded in the next bullet.
- Run attempt 2 completed 20/20 batches and returned 200/200 OIDs with 21,375 epochs and zero missing, zero-epoch, epoch-count mismatch, filtercode/filterid mismatch, or ngoodobsrel-exceeds-payload OIDs. Artifact 16114557677 was downloaded and independently hashed. Its OID-list fingerprint is `791800b35badc86f798d8ba8ea6dc6c39905b2e3b4efeca9189da767ff3b43d7`. Attempt 1 recorded 15,494 epochs; its artifact is no longer available for direct OID-list comparison. Exact repeatability is therefore NOT_VERIFIED. A third run using the same sampler code and seed is in progress.

A detailed, reproducible artifact audit with exact ZIP/internal hashes, source URI, runtime versions, sampling frame, QC counts, and limitations is recorded in [DR24_SKY_STRATIFIED_200_QC_AUDIT_2026-12-08.md](evidence/DR24_SKY_STRATIFIED_200_QC_AUDIT_2026-12-08.md).

The 200-OID run repeatedly emitted an LSDB warning that the estimated catalog size is 8.0 GB. The bounded retrieval completed, but peak memory was not recorded. This remains a performance/reliability follow-up, not a data-completeness failure.

### WKS-02 — labelled data and provenance remains BLOCKED

- Label-source acquisition run [48015310026](https://github.com/saeed92m/ztf-classifier/actions/runs/48015310026) completed successfully. It downloaded all five Parquet files at pinned StarEmbed revision `33046797fb619f93a991aa4e38a9dc36f27e2d24`; all five SHA-256 values matched the registry. It also downloaded the LEAVES DR1 CSV; its 34,523,288-byte file hash matched the previous audit. See [the source snapshot evidence](evidence/PHASE_ALPHA_LABEL_SOURCE_SNAPSHOT_2026-12-08.md).
- This is source acquisition and file-integrity evidence only. The raw publisher split remains unsuitable for object-level evaluation; the group-safe derivative still requires exact-byte revalidation. LEAVES retains 81 conflicting source IDs. Neither dataset is approved as an independent truth set or an accepted Preview 6 cohort.
- PR #388 exact-head audit reports 123,496 archive rows across 15 catalogue classes and 117,587 lexical `(source, id_source)` pairs. 5,699 pairs map to multiple ALeRCE OIDs.
- The audit records `split_key_approval=NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY` and `training_approval=NOT_GRANTED`.
- Oh2015: 1,599/1,599 source IDs recovered against source-native SDSS DR7 objID candidates with coordinate corroboration; two published tokens remain ambiguous.
- Gaia DR2: 30,763/32,320 rows recovered; 1,557 rows (1,506 unique tokens) remain unresolved; six TAP batches returned HTTP 503; two tokens remain ambiguous.
- No source-native ID recovery or positional association is treated as physical identity without independent adjudication. ALeRCE remains a reference-system lane, not independent astrophysical ground truth.

### WKS-03 and WKS-04 — QC and feature engineering remain PARTIAL

- PR #376's raw-preserving QC comparison found that strict_clean and likely_usable changed selected epoch counts or feature values for 33/129 OIDs.
- The 56-slot DR24-native feature probe had 52.8% null OID-feature cells.
- The 200-OID raw-preserving QC diagnostic reported 15,494 epochs: 13,556 catflags=0, 1,938 nonzero catflags, 1,865 flags >=32768, and 23 zero-magerr rows. All catflags values were finite/integer; all HMJD, magnitude, and magnitude-error values were finite; no negative magerr values were observed. No rows were filtered. These counts do not approve a production QC policy.
- These are bounded diagnostic findings. They do not approve a production QC mask or validate the 56-slot schema as a model input. Independent numerical reference validation and broader sample validation remain required.
- The 56-slot experimental schema remains separate from the frozen 42-feature v0.2.0 contract.

### WKS-05 through WKS-09 — model claims remain unaccepted

- PR #379 reports exploratory three-seed StarEmbed results: XGBoost Macro F1 0.7871 ± 0.0068 and balanced accuracy 0.8080 ± 0.0068; LightGBM Macro F1 0.7829 ± 0.0025 and balanced accuracy 0.7812 ± 0.0026. StarEmbed source-generation lineage remains unresolved; its publisher-declared MIT terms permit non-commercial research experiments, but the dataset is not independent truth.
- The same experiment reports weak RRd conformal coverage: 42.2–44.6% for XGBoost and 27.7–31.3% for LightGBM at target miscoverage 10%. This does not establish accepted Preview 6 calibration or abstention.
- Isolation Forest OOD ROC-AUC was 0.628–0.638. This is an exploratory OOD result, not astrophysical anomaly detection.
- No accepted Preview 6 model, locked calibration cohort, end-to-end abstention evaluation, distinct evaluated anomaly method, or model-bound SHAP evidence is established.

### WKS-10 — independent evaluation remains NOT_VERIFIED

- PR #378 Gaia DR4 pilot found 123/129 DR24 OID candidate rows positionally consistent within 1 arcsec of a unique propagated Gaia candidate; six remained ambiguous and 27/554 Gaia candidates had incomplete covariance inputs.
- All 129 rows retained `physical_identity_confirmed=false`. This is cross-match evidence, not an independent labelled test cohort.

### Product claims and phase boundary

- PR #329 is merged and provides a DR24-native feature-analysis demonstrator, Workbench Explorer, and Windows installer foundation. The feature path explicitly reports `classification_status=NOT_EVALUATED`.
- Current `ObservationService.get_observations()` still uses ALeRCE by default. `get_dr24_native_lightcurves()` is a separate raw-preserving path; the normal selectable DR24-to-model workflow is not accepted.
- The Park source hierarchy is DR24 HATS primary and Zubercal DR20 supplementary. Their identifiers, time systems, photometry, error scaling, and flags remain distinct; do not join or merge them without validated cross-match and parity evidence.
- PR #398's corrected Astrometry contract commit `201054bfda84e22bf5b44c91126a283929f9328f` passed exact-head push and PR CI runs 47929917179 and 47929928322, with 880 passed, 14 skipped, and 12 warnings. This validates software contracts only, not physical identity.
- The full Preview 6 worksheet target remains governed by `PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md` and requires all 15 worksheet claims to remain visible with exact-release evidence. This scientific matrix still describes the Alpha scientific path; it does not replace the Preview 6 product acceptance ledger.
- The technical dossier's 100,000-lightcurve target is not interchangeable with OID counts or unique physical-source groups. Its phase and counting unit remain for Project Owner confirmation.

**Current disposition:** Phase Alpha remains OPEN. No WKS claim is promoted to PASS by this refresh. Preview 6 remains NO-GO until the full worksheet evidence and target-machine acceptance are complete.


## Evidence refresh — 2026-12-08

The source-acquisition evidence has been refreshed. This update does not promote any worksheet claim to PASS.

### WKS-01 — DR24 ingestion remains PARTIAL

- Source-backed acquisition run [48101074395](https://github.com/saeed92m/ztf-classifier/actions/runs/48101074395) passed: 150 DR24 Objects Table rows and 150 live ALeRCE reference rows, with query manifests and response hashes.
- The immutable historical reference passed in [run 48013611385](https://github.com/saeed92m/ztf-classifier/actions/runs/48013611385).
- The 200-OID DR24 sample/QC run [48078531950](https://github.com/saeed92m/ztf-classifier/actions/runs/48078531950) returned 200/200 OIDs and 26,607 epochs with no retrieval-accounting failures.
- Attempts 2 and 3 selected the same 200 strata and the same HATS partition per stratum, but the OID lists had zero overlap. The sampler source blob and runtime versions matched.
- Fixed-OID retrieval repeat run [48102653872](https://github.com/saeed92m/ztf-classifier/actions/runs/48102653872) completed. Artifact 16190043949 (ZIP SHA-256 `bef8ae766b120cb5ea4d9de91fd2daa291e80e45e491164b0672749e979ef959`) was downloaded and independently compared with attempt-2 artifact 16114557677 (ZIP SHA-256 `d223b9926a3dcb3f8b21faa17fd7c5cc0e974c1d49630df18e93458aa1e778a5`). The exact 200-OID lists, schema hash, 200 per-OID canonical payload hashes and 21,375 epoch rows match; both runs completed 20/20 batches with zero missing, failed, zero-epoch, epoch-count mismatch or filtercode/filterid mismatch records. Fixed-OID Lightcurves retrieval repeatability is PASS for this manifest and these two runs. The aggregate sorted OID-to-payload-hash fingerprint is `498fe464c0cefa5e859b15621cfb1682ff9d6bb4e7393cf1c68f4303322a411b`.
- Root cause identified in the exact LSDB `v0.10.4` source: `HealpixDataset.random_sample` seeds Python `random`, but performs row allocation with `numpy.random.multinomial` and row selection with pandas `DataFrame.sample` without seeded `random_state`. This explains why the existing `seed` did not control the selected OID. It does not establish that remote Object Table partition contents were immutable.
- PR #385 candidate v4 at head `26fb7cdeda2c6f9a2d4974b52c8d5359d0f7051b` uses deterministic SHA-256 OID ranking and records selected-partition content fingerprints. Its exact-head contract job passed 28 tests; CodeQL and Product Scope Audit passed; the scientific contract job passed while source-backed jobs were skipped. The first live DR24 sample/QC job is still running. A second same-commit source-backed run remains required. Object Table sampler repeatability remains NOT_VERIFIED; WKS-01 remains PARTIAL.

### WKS-02 — labelled data and provenance remains BLOCKED

- StarEmbed's five pinned file hashes match the registered revision. Publisher split overlap and the DR23/DR14 lineage caveat remain unresolved.
- LEAVES DR1 snapshot contains 1,112,515 rows and 81 conflicting source IDs. No automatic label selection has been applied.
- ALeRCE remains a reference system, not independent astrophysical ground truth.
- No approved, representative, independent labelled cohort is available.

### WKS-03 and WKS-04 — QC and feature engineering remain PARTIAL

- Source acquisition and bounded raw-preserving QC completed. The latest 200-OID run did not apply row filtering.
- Sampling repeatability remains unresolved. Production QC policy, selection-bias analysis and independent numerical feature validation remain open.
- The experimental DR24-native schema remains separate from the frozen v0.2.0 feature contract.

### WKS-05 through WKS-10 — model claims remain unaccepted

- Existing StarEmbed metrics are exploratory catalogue-label results. They do not establish independent astrophysical truth or DR24 transfer.
- No approved training cohort, locked calibration cohort or untouched independent test cohort exists.
- Calibration, abstention, anomaly detection, SHAP and independent model performance remain NOT_VERIFIED or BLOCKED.

**Disposition:** source acquisition PASS; scientific cohort approval NOT_GRANTED; model validation NOT_EVALUATED. Phase Alpha remains OPEN and Preview 6 remains NO-GO.
