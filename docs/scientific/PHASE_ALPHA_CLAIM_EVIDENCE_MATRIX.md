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
| WKS-02 — labelled data and provenance | Are labels valid for the stated scientific target and legally usable? | BLOCKED | Qualify StarEmbed and LEAVES separately; reconcile source lineage, rights, taxonomy, duplicates and label semantics; keep ALeRCE as reference lane | Approved source and rights decision, exact revision/hashes, taxonomy, label provenance, exclusions, ambiguity ledger and independent source review |
| WKS-03 — preprocessing and QC | Do QC rules reject invalid measurements without creating unacceptable scientific selection bias? | PARTIAL | Validate DR24 flag semantics; compare strict and permissive policies; study missingness, cadence, calibration and class-dependent exclusions | Raw-preserving audit, QC policy version, per-reason counts, sensitivity report, numerical edge tests and selection-bias analysis |
| WKS-04 — feature engineering | Are features mathematically correct, reproducible and appropriate for the declared observation regime? | PARTIAL | Validate frozen 42-feature baseline and experimental 56-slot DR24 schema independently; check units, cutoffs, eligibility and numerical stability | Feature definitions, source columns, units, reference implementation/fixtures, temporal leakage audit, output hashes and per-feature validation report |
| WKS-05 — XGBoost/LightGBM | Do models generalize on an approved labelled cohort under a fair experiment? | BLOCKED for an accepted cohort; three-seed experiment completed | Approve labelled cohort first; retain the three-seed result; complete independent cross-survey evaluation | Approved cohort, split hashes, leakage report, model hashes, class-wise metrics, confidence intervals and independent test report |
| WKS-06 — calibration and uncertainty | Do predicted probabilities and uncertainty estimates correspond to observed outcomes? | PARTIAL — experimental evidence only | Complete class-wise and subgroup calibration; evaluate under temporal/source shift; validate on an accepted cohort | Locked calibration split, reliability diagrams, Brier/log-loss, calibration uncertainty and shift analysis |
| WKS-07 — abstention | Can the system safely reject predictions when evidence is insufficient? | PARTIAL — experimental risk/coverage measured | Test sparse, noisy, missing-band and OOD inputs; validate policy on an accepted independent cohort | Versioned policy, coverage-risk curves, per-class results, failure cases and independent test evidence |
| WKS-08 — anomaly detection | Does a distinct method identify scientifically meaningful anomalies rather than merely unfamiliar inputs? | NOT_MET | Define anomaly hypothesis and evaluation population; compare statistical baselines and candidate methods; quantify false-positive burden; require follow-up evidence | Distinct anomaly method, labelled/expert-reviewed evaluation, false-positive analysis, robustness study and case-level evidence |
| WKS-09 — explainability/SHAP | Are explanations faithful, stable and correctly limited to model behavior? | PARTIAL — experimental additivity/stability measured | Evaluate the accepted model/schema; complete sanity, perturbation and subgroup checks; inspect correlated features | Reproducible SHAP artifacts, sanity/stability reports, subgroup analysis and interpretation limits |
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

### WKS-14 — documentary crosswalk status (2026-12-06)

- A documentary crosswalk is drafted in [Preview 6 WKS-14 phase-to-evidence crosswalk](../acceptance/PREVIEW6_WKS14_PHASE_TO_EVIDENCE_CROSSWALK_2026-12-06.md).
- It records the four submitted phase names, durations (2, 1, 2 and 1 months), budgets (1,500, 1,200, 1,600 and 1,200 million Rials), stated outputs and current evidence deviations.
- The unaltered submitted worksheet remains the controlling source. Its 12-month grid has no phase start/end assignments. No month allocation, overlap or calendar date has been inferred.
- The submitted four worksheet phases are not the same as the project's internal Phase Alpha.
- **WKS-14 status: PARTIAL.** The documentary crosswalk is drafted. Project Owner review remains open.


## Immediate blockers

1. No labelled Preview 6 cohort is approved.
2. StarEmbed source lineage and upstream rights are unresolved; raw split overlap must remain visible separately from any group-safe derivative.
3. LEAVES source-component rights, label conflicts, identifier quality and taxonomy require resolution.
4. Legacy v0.2.0 production-weight authentication remains unresolved but is explicitly deferred until after Preview 6 by Issue #282; it is not an Alpha acceptance gate unless the Project Owner reopens that scope. Preserve the limitation and do not substitute the lab-smoke artifact.
5. DR24 QC policies are diagnostic, not production-approved.
6. The DR24-native feature schema has not been independently validated as a model input.
7. No Preview 6 independent model evaluation is established.
8. Calibration, abstention and SHAP have bounded experimental evidence but are not accepted for Preview 6. The current OOD detector is weak and does not satisfy the distinct astrophysical anomaly claim (WKS-08 remains NOT_MET).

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

This matrix is a role-based 16-specialty internal review plan. It is not a record of external expert participation. A role-based internal reviewer must challenge each claim and link evidence before a status changes. The Project Owner records the disposition. External specialist sign-off is not a prerequisite for delivery of the Preview 6 laboratory prototype; external review may follow prototype delivery.


## Source qualification update — 2026-12-03

See [Phase Alpha Scientific Source Qualification Register](PHASE_ALPHA_SOURCE_QUALIFICATION_REGISTER.md) for the detailed source findings and acceptance gates.

Newly verified external-source constraints:
- DR24 mixes Public and Private Survey epochs. All i-band epochs in DR24 are from Private Survey time.
- Objects Table collapsed metrics can include unreleased epochs; `nobsrel` and `ngoodobsrel` describe released epochs. The public lightcurve population must not be inferred from all-program counts.
- DR24 `hmjd` is heliocentric-based and exposure-midpoint; `mag` assumes g-r=0 in AB; `magerr` excludes zeropoint/systematic uncertainty; `catflags` must remain bit-aware.
- The Objects Table is reference-image seeded and is not a complete single-epoch transient catalogue.
- StarEmbed is a seven-class periodic-variable benchmark candidate. Its held-out `anom` split is a known-class OOD experiment, not evidence of generic astrophysical anomaly discovery. Source lineage and exact upstream reuse terms remain open.
- LEAVES is a multi-survey dataset (ASAS-SN, Gaia DR3 and ZTF DR2), not raw DR24. Its CC BY 4.0 landing-page statement does not by itself resolve every upstream component's rights; Gaia DR3 variability-classifier results display CC BY-NC 3.0 IGO. Component-level rights review is required.

These findings refine the source plan. They do not change any claim to PASS. WKS-01 remains PARTIAL, WKS-02 and WKS-05 remain BLOCKED, and WKS-03/WKS-04 remain PARTIAL until project-native source-backed evidence is generated and reviewed.


## Source-backed evidence reassessment — 2026-12-05

Review record: [Phase Alpha Think-Tank Decision Review](PHASE_ALPHA_THINK_TANK_DECISION_REVIEW_2026-12-05.md).

Workflow `47499531414` completed all four jobs on main commit `56f502f70e82eaa03c36dc8fa58c643a27da4917`. The run verified bounded retrieval and manifest checks for:
- 150 unique DR24 Objects Table OIDs;
- 150 live ALeRCE classifier outputs;
- the pinned frozen ALeRCE archive hash and expected member names;
- source endpoint reachability and contract/lifecycle checks.

This evidence does not qualify a labelled cohort.

Important limitations discovered:
- The DR24 sample used lexicographic OID selection. All 150 records were in one HATS spatial partition (`Norder=3, Npix=257`). It is a connectivity/schema smoke only.
- The live ALeRCE sample contains eight predicted classes and two classifier-version values. It is reference output, not ground truth.
- The frozen archive manifest verifies the archive hash and expected file names. The workflow artifact did not include the full archive for a new row-level audit.
- The current DR24 acquisition smoke retrieved Objects Table metadata, not the full HATS light-curve arrays.

**Status decision at the time of workflow 47499531414:** WKS-01 remained PARTIAL. WKS-02 remained BLOCKED. WKS-05 remained BLOCKED. WKS-10 remained NOT_VERIFIED. That workflow did not establish model training or independent scientific validation.

### New source-lane decisions

- Gaia DR4 `vari_classifier_result`: conditional non-commercial weak-label/candidate-prioritisation lane only; supervised scores are not independent truth; CC BY-NC 3.0 IGO.
- BTS/TNS: prioritised candidate for a spectroscopic transient-only independent reference lane; exact snapshot, rights, source identity and selection effects still require qualification.
- OGLE: conditional variable-star research lane; inspected Atlas terms restrict use to non-commercial scientific or educational activities.
- PLAsTiCC: approved for `SIMULATION_ONLY` software/method tests under its CC BY 4.0 dataset record; not real ZTF validation.

No new status is PASS. The source register and review document contain the detailed acceptance conditions.


## Experimental model evidence update — 2026-12-05

This update records the completed owner-authorized non-commercial StarEmbed experiment. It does not approve StarEmbed as a production cohort, change the frozen 15-class v0.2.0 baseline or establish independent astrophysical truth.

**Primary evidence:** workflow [47550493219](https://github.com/saeed92m/ztf-classifier/actions/runs/47550493219), artifact 15945303762, ZIP SHA-256 b0f8e5affbe65387b33fe269f0c6403e54c3be81403d0980c666696001028b39. The artifact was downloaded and inspected. Its manifest records the pinned dataset revision, five Parquet hashes, object-level split exclusions, validation-role hashes and output hashes.

- Cohort: 27,996 train; 3,967 validation; 7,953 test; 1,039 OOD/anomaly.
- Taxonomy: seven classes. Experimental feature schema: 52 features. This is not the 42-feature v0.2.0 schema.
- Duplicate/cross-split source IDs: one within-split duplicate and one train/test overlap. Both were excluded. No source-ID overlap remains in the curated cohort.
- Test Macro F1: LightGBM 0.7801; XGBoost 0.7797.
- Test balanced accuracy: LightGBM 0.7782; XGBoost 0.8014.
- Temperature scaling, bootstrap uncertainty, disjoint validation roles, split-conformal prediction and abstention risk/coverage were measured.
- At target miscoverage 10%, test marginal conformal coverage: LightGBM 89.64%; XGBoost 90.51%. Class-conditional coverage is not uniform. RRd coverage is only 27.7% for LightGBM and 43.4% for XGBoost.
- SHAP global-importance rank correlation across two disjoint 512-object test samples: 0.9979. Additivity maximum absolute error on 128 rows: 8.11 × 10^-6.
- OOD detection remains weak: Isolation Forest ROC-AUC 0.6277; confidence-based ROC-AUC 0.6543–0.6646. This is not an astrophysical anomaly detector.

### Updated claim dispositions

| Claim | Current status | Reason |
|---|---|---|
| WKS-01 | PARTIAL | The 129-OID full-lightcurve QC pilot completed: 129/129 OIDs returned, 52,347 epochs, and 129/129 payload counts match catalogue nepochs. Both g/r filters are represented. The sample remains class-stratified, not a representative sky-stratified DR24 population sample. |
| WKS-02 | BLOCKED for accepted cohort | Owner-authorized non-commercial experiment completed. Gaia–DR24 pilot now shows 123/129 OID rows within 1 arcsec of a unique Gaia candidate propagated to J2000; six rows remain ambiguous for one source. This is positional consistency only. StarEmbed source-generation lineage and upstream rights remain unresolved; labels are catalogue-derived; no physical identity is confirmed. |
| WKS-03 | PARTIAL | DR24 strict-clean and bit-15-clear QC sensitivity is measured: 87.33% and 89.34% retention in the pilot. Per-class retention varies. Population-level selection-bias analysis and feature-specific flag validation remain open. |
| WKS-04 | PARTIAL | Experimental 52-feature model input is validated for this dataset. The frozen 42-feature baseline and DR24-native schema remain separate. |
| WKS-05 | BLOCKED for accepted cohort | XGBoost and LightGBM have three-seed experimental results with stable overall metrics. No approved production cohort or independent cross-survey test exists. |
| WKS-06 | PARTIAL | Temperature scaling, bootstrap intervals and split-conformal marginal coverage are measured. RRd class-conditional coverage is poor. |
| WKS-07 | PARTIAL | Experimental risk/coverage is measured on a separate validation threshold subset. End-to-end sparse/noisy/OOD policy validation remains open. |
| WKS-08 | NOT_MET | The Isolation Forest and classifier-confidence results are OOD diagnostics only. They do not demonstrate astrophysical anomaly discovery. |
| WKS-09 | PARTIAL | SHAP additivity and two-sample rank stability are measured. Sanity, perturbation, subgroup and correlated-feature checks remain open. |
| WKS-10 | NOT_VERIFIED | No independent cross-survey evaluation with a qualified reference has been completed. |

**Important:** WKS-05 remains BLOCKED for an accepted cohort even though an exploratory model run completed. The Owner's public-source decision removes the blanket permission gate; it does not waive source lineage, label, identity, split or independent-evaluation requirements. No WKS claim is PASS.


### Gaia–DR24 three-way positional evidence update — 2026-12-05

Workflow 47550860542 generated artifact 15946081968 (ZIP SHA-256 53873e24f35134d2c6e586d67d58d5c783c17d0ee8daa8854995b696a581a877). The artifact was downloaded and inspected.

- 41 ASAS-SN sources and 129 DR24 OID rows were included.
- 40 sources had one Gaia candidate within 1 arcsec; one source had multiple Gaia candidates within 1 arcsec.
- 123 of 129 DR24 OID rows had a unique Gaia candidate and were within 1 arcsec of its propagated J2000 position.
- Six OID rows remain ambiguous because they belong to the source with multiple Gaia candidates.
- Gaia TAP returned HTTP 200. The workflow exited non-zero after artifact generation because the final console summary referenced obsolete report keys. The key defect was fixed in the follow-up branch commit.
- This result does not establish physical identity. The DR24 OID position epoch and ASAS-SN source-coordinate uncertainty remain unresolved.

WKS-02 remains BLOCKED for an accepted cohort. No source is marked identity_confirmed.


### Three-seed stability update — 2026-12-05

Follow-up PR #379 completed seeds 43 and 44 against the seed-42 experiment. The source revision, source-manifest hash, 52-feature schema hash, cohort counts, object-level split and validation-role hashes were identical across all three runs.

- XGBoost Macro F1: 0.7871 ± 0.0068; balanced accuracy: 0.8080 ± 0.0068.
- LightGBM Macro F1: 0.7829 ± 0.0025; balanced accuracy: 0.7812 ± 0.0026.
- RRd remains weak: mean F1 0.4848 for XGBoost and 0.4278 for LightGBM.
- At target miscoverage 10%, marginal conformal coverage is near 90%, but RRd class coverage is only 42.2–44.6% for XGBoost and 27.7–31.3% for LightGBM.
- Isolation Forest OOD ROC-AUC remains weak at 0.628–0.638.
- SHAP global-rank stability is 0.9979–0.9990; additivity error is below 8.2e-6.

The complete report and artifact hashes are in PR #379 and docs/scientific/PHASE_ALPHA_STAREMBED_MULTI_SEED_REPORT_2026-12-05.md.

This closes the one-seed stability gap for this fixed dataset and split. It does not establish source-independent reproducibility, independent astrophysical truth or cross-survey generalization. WKS-05 remains BLOCKED for an accepted cohort. No WKS claim is PASS.


### DR24 129-OID full-lightcurve QC result — 2026-12-05

Workflow 47551108668 completed successfully. Artifact 15946711240; ZIP SHA-256 3da31936abe7170c442d4845a83377ad70d14e92e730825f94ff6e1f74d027f6.

- 129/129 OIDs returned; no missing OIDs; 13 indexed batches completed.
- 52,347 epoch rows. All 129 payload row counts match catalogue nepochs.
- All rows have finite HMJD, finite magnitude and finite positive magerr. No duplicate HMJD rows were found within OIDs.
- filterid 1 = g and filterid 2 = r. There are 65 g OIDs and 64 r OIDs; 22,068 g epochs and 30,279 r epochs.
- Strict clean (catflags = 0): 45,715/52,347 rows (87.33%).
- Likely usable (bit 15 not set): 46,765/52,347 rows (89.34%).
- 5,582 rows (10.66%) have bit 15 set. A further 1,050 rows have nonzero flags while bit 15 is clear.
- Median per-OID epoch count: 255. The range is 6–2,007. Twenty-eight OIDs have fewer than 50 epochs.
- Median HMJD baseline: 2,654.85 days. Median per-OID median cadence: 2.00 days. Median per-OID maximum gap: 243.36 days.
- The 129 OIDs map to 41 sources in nine classes. Per-class epoch counts and QC retention differ.
- No raw row filtering or normalization was applied.

The result validates the bounded retrieval and raw-payload QC path. It does not validate the full DR24 population. The sample is class-stratified, not sky-stratified. The 129-OID pilot does not establish a production QC policy or a representative feature-selection policy.


## Source-backed feature validation reassessment — 2026-12-06

Cycle record: [DR24 native-feature independent audit](../process/cycles/phase-alpha-dr24-native-feature-independent-audit-20261206.json).

### WKS-01 — ingestion remains PARTIAL

- PR #376 retrieved 129/129 pinned OIDs in 13 batches and 52,347 epoch rows. The fixed candidate-list acquisition was repeated. The raw epoch CSV SHA-256 is `922033b22542c5831c1c514a7b687fee0df86373ae81db1fd78896e153d2e80d`.
- PR #380 adds a row-order-invariant selection rule: rank OIDs in each selected HATS partition by seeded SHA-256 and choose the minimum rank. The contract test passed on the updated branch.
- The previous two same-seed 200-OID runs had no overlapping OIDs despite matching selected cells and HATS partitions. The updated source-backed retrieval is still pending. Do not mark the sampling repeatability gate PASS until two independent acquisitions produce identical selected OID manifests and per-partition candidate hashes.
- The current 200-OID workflow must validate the new sample schema and candidate-hash fields before its source-backed run is accepted.

### WKS-02 — labelled data remains BLOCKED

- The frozen ALeRCE source audit covers 123,496 labelled objects and 15 catalogue classes. The archive SHA-256 is `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`; DOI: `10.5281/zenodo.4279623`; the recorded source rights metadata is CC BY 4.0.
- The namespaced `(source, id_source)` crosswalk contains 117,587 unique non-empty lexical pairs. 5,699 pairs map to multiple ALeRCE OIDs. No pair has conflicting class labels. These remain raw crosswalk candidates only; they are not confirmed physical-source identities or approved split keys.
- A lexical scan of the existing audit artifact found 33,901 row occurrences in scientific notation, 42,734 in decimal notation (including `.0`), and 46,861 non-numeric row occurrences. Numeric-format identifiers account for 76,635/123,496 rows (62.05%). This flags a possible upstream binary64 precision risk for large integer-valued identifiers. It does not prove that precision was lost. The current report does not associate aggregate token counts with source namespaces.
- The parser preserves the published `id_source` token as a string. It cannot restore precision lost before publication. Source-wise risk counters and explicit `NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY` split-key status have been added to PR #363. Exact-head source-backed results are pending. Do not approve any numeric-form pair as a leakage-group key until the source-native identifier is verified or a safe exclusion policy is accepted.
- In the 100-object DR24 positional audit, 1,332 candidate OID rows were returned and 88/100 objects had at least one candidate within 1 arcsec. The audit is diagnostic only. It does not confirm physical identity or grant training approval.
- The source audit disposition remains `STRUCTURE_VALID_REVIEW_REQUIRED`; `training_approval=NOT_GRANTED`. A reproducible inclusion/exclusion ledger, source-identity adjudication and accepted leakage-safe group split are still required.

### WKS-03 — QC remains PARTIAL

- The 129-OID DR24 pilot preserves all raw epochs and applies two separate diagnostic policies: `catflags == 0` and `catflags < 32768`.
- A checksum-pinned analysis of the QC comparison artifact (cycle `phase-alpha-dr24-qc-policy-sensitivity-reassessment-20261206`) found changes for 33/129 OIDs (25.58%). The median selected-epoch delta is 0; P75 is 1, P90 is 7.4, P95 is 38.8 and the maximum is 246. The summed per-OID epoch delta is 1,050.
- Sensitivity differs by filter: 23/64 `zr` OIDs (35.94%) changed, compared with 10/65 `zg` OIDs (15.38%). The maximum deltas were 246 (`zr`) and 124 (`zg`).
- Class-level changed OID counts were CEP 5/12, DSCT 2/11, EA 4/18, EW 6/20, M 2/4, ROT 4/10, RRAB 1/12, RRC 5/31 and SR 4/11. These are descriptive pilot values, not class prevalence estimates.
- Periodicity eligibility increased from 108/129 under `strict_clean` to 109/129 under `likely_usable`; one OID became eligible and none lost eligibility in this sample.
- The median delta hides a material upper tail. This diagnostic sample is source-selected, so it cannot approve either production QC policy. Flag-combination, magnitude, cadence, survey-context and broader selection-sensitivity work remains required.

### WKS-04 — feature validation remains PARTIAL

- The pinned extraction produced 258 feature records (129 OIDs × two QC policies) under the separate 56-slot schema `ztf-dr24-native-feature-v1`. Its source feature CSV SHA-256 is `ff508fdf3a9d4c1543183c449fa7a8961a7db13d712920cf85d52aad0cc2feb5`.
- An independent calculation from the 52,347 raw epoch rows recomputed 22 basic photometric/cadence values for 251 eligible OID-policy rows. All 5,522 scalar comparisons matched at `rtol=2e-10`, `atol=2e-12`; seven rows were below the basic-feature minimum. This supports the tested basic-feature definitions only.
- PR #376 adds the independent calculation as a reproducible script and regression tests. Exact-head source-backed run 47586518485 completed successfully. Artifact 15961122528 (ZIP SHA-256 `4a9b82ed186f3ed2f460931cb5b4356fe519a16d0737eda1128d588e852e2254`) contains the raw-to-feature audit. Its audit JSON SHA-256 is `c187b4d584398ef6e12119b801ee95af4b022fe95f4a95ede05b771a57183d06`.
- The independent NumPy audit compared 5,522 scalar values across 251 eligible OID-policy rows and 22 basic/cadence outputs. It found zero mismatches at `rtol=2e-10`, `atol=2e-12`; seven rows were below the basic-feature observation threshold.
- The independent SciPy weighted floating-mean Lomb–Scargle audit compared 18 OID-policy runs (one deterministic OID per source class under both QC policies). It found zero mismatches for best period, frequency, power, minimum period and maximum period. False-alarm probability was not independently checked.
- The 56-slot matrix is filter-specific and has approximately 52.8% null values. The OIDs map to 41 catalogue source IDs across nine classes. No source grouping or physical identity is applied. This schema is not approved for model input.

### WKS-05 through WKS-10 — no promotion

WKS-05 remains BLOCKED because no labelled Preview 6 cohort and source-group split are approved. WKS-06, WKS-07 and WKS-09 retain experimental-only evidence. WKS-08 remains NOT_MET. WKS-10 remains NOT_VERIFIED. No model training, calibration, abstention acceptance, distinct anomaly validation or independent Preview 6 model evaluation was performed by this reassessment.

**Status decision:** no WKS claim is promoted to PASS. Phase Alpha remains OPEN. Preserve the v0.2.0 baseline, the submitted acceptance criteria and all unresolved limitations.

## Owner Mission Addendum — 2026-12-06: Unified Phase Alpha Gate Matrix A0–A12

**Execution order:** Phase Alpha A0–A12 → Phase Beta → Preview 6 acceptance WKS-01–WKS-15. This 2026-12-06 Owner Mission Order supersedes older Preview 6-only scope restrictions where they conflict. CPVS remains a separate scientific audit and is not a Preview 6 blocker under the 2026-12-02 Owner decision.

| Gate | Status | Verified evidence at this checkpoint | Exit evidence still required |
|---|---|---|---|
| A0 — Scientific baseline and scope | PARTIAL | v0.2.0 manifest records 150 objects, 15 ALeRCE reference classes, 10/class, 42 features, cutoff 59447.224132, frozen class order and schema 1.1. The original `model_baseline_v0.2_production/artifact` is absent from the current repository tree and is not authenticated. Issue #282 defers recovery until after Preview 6. | Authenticate original artifact and hash before claiming it is available. Preserve the deferral unless the Owner changes it. Never substitute the lab-smoke artifact. |
| A1 — Data provenance and rights | IN_PROGRESS | DR24/IRSA, ALeRCE, StarEmbed, LEAVES and BTS/TNS source audits are in existing work. ALeRCE previous audit artifact records 123,496 rows and 15 classes. StarEmbed card declares MIT; upstream lineage remains unresolved. LEAVES declares CC BY 4.0; Gaia-derived components have CC BY-NC 3.0 IGO terms. | Pin exact versions/hashes, source-generation lineage, intended use, attribution and restrictions for each source. Resolve upstream component rights and BTS reuse terms before cohort approval. |
| A2 — Astronomical object identity | PARTIAL | Gaia/ASAS-SN/DR24 pilot: 123/129 OID rows have a unique Gaia positional candidate within 1 arcsec; six remain ambiguous. ALeRCE/DR24 pilot: 100/100 within 10 arcsec, 88 within 1 arcsec, 85 with multiple OIDs within 1 arcsec. All records retain `physical_identity_confirmed=false`. | Validate epoch propagation, uncertainties/covariance, multiplicity and ambiguity. Produce an auditable identity ledger. Positional consistency is not physical identity. |
| A3 — Data quality and preprocessing | PARTIAL | DR24 five-OID probe returned 2,069 epochs with no missing OIDs and matching catalogue epoch counts. The 129-OID diagnostic returned 52,347 epochs. Strict-clean and likely-usable QC policies produce material differences. | Validate time/photometry semantics, flags and missingness on a deterministic sky-stratified sample. Approve a versioned QC policy only after selection-bias analysis. |
| A4 — Feature engineering | PARTIAL | Frozen v0.2.0 contract has 42 features. DR24-native experimental schema has 56 slots. The 129-OID experiment reports about 52.8% null feature slots and QC-policy sensitivity. | Numerically validate every feature, unit, missingness rule and eligibility condition. Keep 42- and 56-feature contracts separate. |
| A5 — Dataset approval | BLOCKED | No Preview 6 training cohort has passed source, rights, label, taxonomy, identity and quality gates. ALeRCE labels are weak/reference labels, not independent astrophysical truth. | Approve a versioned cohort with source terms, label provenance, conflict exclusions, identity groups, hashes and class definitions. |
| A6 — Leakage prevention and experimental design | PARTIAL | PR #367 provides group-aware split contracts. StarEmbed experiments remove duplicate/cross-split source IDs and use disjoint validation roles. These are exploratory, one-source-lineage results. | Lock object/source-group, temporal and independent-source holdouts on an approved cohort. Record split hashes before final evaluation. |
| A7 — Model evaluation | BLOCKED for accepted cohort | PR #377/#379 ran three-seed XGBoost/LightGBM experiments on seven-class StarEmbed. Mean Macro F1: XGBoost 0.7871 ± 0.0068; LightGBM 0.7829 ± 0.0025. The cohort and source lineage are not approved. | Compare models on the same approved cohort and locked splits. Report class-wise metrics, confidence intervals, log loss, Brier score and independent test results. |
| A8 — Calibration and uncertainty | PARTIAL — experimental only | StarEmbed experiment reports temperature calibration and marginal conformal coverage. RRd class-conditional coverage is poor. | Re-evaluate calibration on a separate calibration cohort for the accepted model. Report class/subgroup and shift behavior. |
| A9 — Abstention | PARTIAL — experimental only | StarEmbed experiment reports selective risk/coverage near 80% coverage. | Validate coverage-risk curves and per-class risk on an accepted independent cohort. |
| A10 — OOD and anomaly detection | PARTIAL; anomaly NOT_MET | StarEmbed OOD ROC-AUC is weak (0.628–0.638). OOD is not an astrophysical anomaly label or discovery method. | Define a distinct anomaly hypothesis and evaluation population. Validate OOD separately from astrophysical anomaly detection. |
| A11 — Explainability | PARTIAL — experimental only | StarEmbed experiment reports SHAP rank stability of 0.9979–0.9990 and additivity error below 8.2e-6. | Repeat on the accepted model/schema; perform sanity, perturbation, subgroup and interpretation-limit checks. |
| A12 — Independent scientific validation | BLOCKED | No independent cross-survey evaluation or approved independent labelled cohort exists. | Run a locked object/source-disjoint and temporally independent evaluation with complete provenance and an independent challenge report. |

### Dependencies and gate rules
- A1, A2, A3 and A4 are prerequisites for A5.
- A5 and A6 are prerequisites for accepted A7.
- A7 is a prerequisite for accepted A8, A9 and A11.
- A10 requires a separate OOD and anomaly evaluation design; neither can be inferred from classifier confidence.
- A12 is the final scientific exit gate.
- No gate is PASS at this checkpoint. No percentage is reported because no approved weighted denominator exists.
- CPVS remains outside Preview 6 acceptance and is tracked separately.

### Current WKS crosswalk
- WKS-01 PARTIAL; WKS-02 BLOCKED; WKS-03 PARTIAL; WKS-04 PARTIAL.
- WKS-05 BLOCKED for an accepted cohort; exploratory StarEmbed model comparison is not acceptance.
- WKS-06, WKS-07 and WKS-09 have experimental evidence only; WKS-08 remains NOT_MET; WKS-10 is NOT_VERIFIED.
- WKS-11–WKS-13 are Phase Beta implementation work and must wait for Alpha exit. WKS-14/WKS-15 documentary drafts do not constitute final acceptance.

## A2 Identity Architecture — Required Alpha Deliverable

A2 covers the complete scientific identity model, not only a WKS-02 positional join. The implementation and validation must distinguish physical source, catalogue record, survey identifier, detection, observation and transient event. It must preserve namespaced IDs and support stable internal identity only when evidence justifies it.

The association ledger must retain epoch, astrometric uncertainty, proper motion, matching method, candidate rank, multiplicity, ambiguous/unmatched/rejected/superseded states and append-only decision history. One-to-many and many-to-one associations must remain explicit. A ZTF OID, catalogue ID or positional match must never be treated as proof of physical identity.

**A2 exit:** versioned identity schema/API contract; deterministic edge-case tests; epoch/uncertainty-aware matching; manually adjudicated independent validation sample with precision/recall/ambiguity metrics; provenance-linked identity groups; no forced association. Current Gaia and ALeRCE pilots are positional diagnostics only. A2 remains PARTIAL.


## Owner Policy Decision and Exact-Head ALeRCE Audit — 2026-12-07

The Project Owner has approved these governance policies. They define admission and acceptance rules; they do not pass a dataset, identity mapping or model.

1. **Dataset governance — conditional admission.** Maintain separate Benchmark, Experimental, Candidate Training and Approved Training roles. A source enters Approved Training only after its provenance, exact version, intended-use rights, identifiers, label limitations, quality and leakage controls pass review. Public availability alone does not grant every commercial or redistribution right.
2. **Astronomical identity — multi-source association with explicit uncertainty.** Keep physical sources, catalogue records, survey identifiers, ZTF OIDs, detections, observations and transient events distinct. Coordinates are evidence, not proof. Preserve many-to-many associations, source epoch/frame, uncertainty, method, provenance and ambiguity. Unresolved associations cannot define confirmed independent train/test objects.
3. **Independent model validation — mandatory multi-stage gate.** Preserve and reproduce v0.2.0. Require object-grouped leakage controls, untouched independent holdout, temporal and cross-source tests where valid, per-class metrics, calibration, uncertainty/abstention, and separate OOD and astrophysical-anomaly evaluations.

### Exact-head ALeRCE evidence — PR #388

Run [47692714176](https://github.com/saeed92m/ztf-classifier/actions/runs/47692714176), artifact ID `16008746669`, exact code `9d68de71df3f3e28629aecac766bc4be4a24709e`. Artifact SHA-256: `ae20c439cb9c5e3f492f71e8c7e0c06e33523de1889644901444b61ba27114f7`.

- Zenodo 4279623 v1 archive size 1,121,636,335 bytes; publisher MD5 matches; archive SHA-256 `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`.
- Labelled set: 123,496 rows, 123,496 unique ALeRCE OIDs, 15 classes; zero blank OID/label/source/id_source rows, duplicate OID groups or conflicting OID labels.
- All labelled OIDs occur in both companion tables (868,371 unique OIDs). This is archive crosswalk integrity, not independent identity or ground truth.
- 117,587 lexical `(source, id_source)` pairs; 5,699 pairs map to multiple ALeRCE OIDs; zero OIDs map to multiple pairs and zero pair-level class conflicts. Split-key approval remains NOT_APPROVED.
- Oh2015: 1,599/1,599 rows recovered; two tokens map to multiple source-native IDs.
- Gaia DR2: 30,763/32,320 rows recovered; 1,557 rows (1,506 unique tokens) unresolved after six TAP HTTP 503 batches; two tokens map to multiple source-native IDs.
- Source-native numeric ID fidelity remains NOT_VERIFIED. Physical-source identity remains NOT_ESTABLISHED.
- DR24 positional audit: 100 objects; 88 have at least one OID within 1 arcsec; 85 have multiple OIDs within 1 arcsec; 80 have multiple filter codes within 1 arcsec. No epoch propagation; candidates only.
- 152 reconstructed model input columns; exact name overlap with frozen v0.2.0's 42 features is zero. No automatic mapping is implied. Published notebook not executed; historical split has no fixed random_state.
- Zenodo dataset-level rights metadata declares CC BY 4.0; upstream catalogue terms and commercial/redistribution rights remain separate questions.
- Training approval remains NOT_GRANTED. WKS-02 remains BLOCKED for an accepted cohort.

The 2026-12-06 source-register statement that the exact-head audit was still running and that 261 Gaia rows remained unresolved is superseded by this completed exact-head result. The unresolved count is now 1,557 rows in the completed audit; the earlier result remains historical evidence from its earlier run.

### Engineering checks — exact tested commits

- PR #372 CI run 47697024234: 865 passed, 14 skipped, 9 warnings; all eight CI jobs passed.
- PR #385 CI run 47696695779: 888 passed, 14 skipped, 9 warnings; all eight CI jobs passed.
- PR #388 CI run 47692714208: 912 passed, 14 skipped, 9 warnings; all eight CI jobs passed.
- The corresponding Scientific Validation runs passed their local benchmark/lifecycle contract job, but source-provenance acquisition, source-backed DR24/ALeRCE execution and immutable historical ALeRCE verification were skipped. These CI results do not promote a scientific claim to PASS.

Phase Alpha remains OPEN. No WKS claim is PASS. Phase Beta remains deferred.
