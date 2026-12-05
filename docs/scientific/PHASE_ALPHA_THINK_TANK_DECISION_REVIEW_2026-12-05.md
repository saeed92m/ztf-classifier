# Phase Alpha — Multidisciplinary Think-Tank Decision Review

**Document ID:** ZTF-ALPHA-REVIEW-2026-12-05  
**Review date:** 2026-12-05  
**Review branch:** `research/phase-alpha-think-tank-review-20261205`  
**Repository baseline inspected:** `main` at `56f502f70e82eaa03c36dc8fa58c643a27da4917`  
**Purpose:** define the scientifically valid route to close Phase Alpha.  
**Disposition:** **OPEN — critical evidence gates remain blocked.**  
**Authority:** this document records a role-based technical review. It does not claim that 16 external specialists participated or endorsed the conclusions.

---

## 1. Executive decision

There is no scientifically valid shortcut that turns the current source portfolio into a complete, independently validated 15-class training cohort.

The review recommends a **separated, multi-source evidence portfolio**:

1. **ZTF DR24** supplies real survey observations. It is not a label source.
2. **The frozen ALeRCE v0.2.0 set** remains a historical reference benchmark. It is not independent ground truth.
3. **Gaia DR4 classifier results** can support a separately governed weak-label or candidate-prioritisation study. They cannot serve as independent truth. The table is licensed CC BY-NC 3.0 IGO.
4. **ZTF Bright Transient Survey (BTS)** is the strongest current candidate for an independent spectroscopic reference lane for supported extragalactic transient classes. Its exact snapshot, source identity, selection function, and reuse terms still require qualification.
5. **OGLE catalogues** can support a limited variable-star research lane. The inspected OGLE terms permit non-commercial scientific or educational use only.
6. **PLAsTiCC** can test software and methods on labelled simulations. It is not real ZTF data and cannot establish performance on the ZTF sky.
7. **StarEmbed and LEAVES** remain conditional. Their current source, time, identity, taxonomy, and rights blockers prevent admission to a production training cohort.

These sources must not be concatenated into one flat label table. They have different observing systems, selection functions, class definitions, evidence quality, and use terms.

**Recommended route:** first complete source-native DR24 light-curve validation and an independent BTS transient test lane. Build variable-star coverage in a separate lane only after source-specific rights and identity checks. Keep Gaia as weak-label evidence. Use PLAsTiCC only for simulation tests. Map only exact, reviewed labels to the frozen project taxonomy. Keep all unmatched or ambiguous labels as unmapped.

The Alpha plan already defines gates A0–A12. The current state does not satisfy the exit criteria. The correct action is to close each gate with evidence, not to change its acceptance rule.

## 2. Review method and think-tank governance

The review uses the project's documented 16-role structure:

| Role | Review finding / required control |
|---|---|
| 1. Chief Scientist / Time-Domain Astronomy PI | Define the scientific claims before selecting data. Do not claim a universal 15-class classifier from a class-limited cohort. |
| 2. ZTF Survey/Data Specialist | Separate public from private DR24 observations. Preserve native time, filter, error, and flag semantics. |
| 3. Variable/Transient Astrophysicist | Keep variable-star, AGN, and transient taxonomies distinct until a domain expert approves each mapping. |
| 4. Time-Series Statistician | Use physical-source groups, predeclared endpoints, uncertainty intervals, and adequate class support. |
| 5. Astroinformatics/Data Engineer | Pin exact files, source revisions, query text, schemas, hashes, and exclusion ledgers. |
| 6. Cross-Match/Catalog Specialist | Resolve ZTF object identities across filter, field, and quadrant. Propagate astrometry to the correct reference-image epoch. |
| 7. ML Scientist | Compare XGBoost and LightGBM on identical objects, features, splits, and tuning budgets. |
| 8. Benchmark/Scientific Validation Specialist | Keep training, calibration, and independent evaluation disjoint. Do not use a reference classifier as the independent evaluator of a model trained against it. |
| 9. Scientific Software Architect | Keep the frozen 42-feature baseline separate from the experimental DR24-native 56-slot path. |
| 10. Backend Engineer | Preserve source-native records and per-record provenance in every API and batch operation. |
| 11. MLOps/Security Specialist | Store large data outside Git. Hash and version all manifests and model artifacts. |
| 12. QA/Reliability Engineer | Treat fixtures as software tests only. Require source-backed and end-to-end evidence for scientific claims. |
| 13. Scientific UX Specialist | Show the source, confidence limitations, uncertainty, and abstention reason. |
| 14. Product Manager | Do not advertise a scientific capability before the relevant acceptance evidence exists. |
| 15. Scientific Documentation Specialist | Maintain the source register, taxonomy crosswalk, model card, and evidence matrix. |
| 16. Independent Red Team | Attempt to falsify identity matches, labels, splits, calibration, anomaly claims, and source generalisation. |

This is a **desk review by role**, based on repository documents, retrieved artifacts, and external source documentation. It is not a substitute for named domain-expert sign-off. The project's decision-rights rule remains in force: scientific acceptance requires the Chief Scientist, the relevant domain specialist, and the Benchmark/Validation Specialist. The Project Owner decides rights and scope. The Red Team may block an unsupported claim.

The uploaded Cosmic Intelligence Network specification is consistent with this rule: individual contributions, aggregated assessments, expert review, and scientifically validated labels are separate states. Community consensus must not be promoted automatically to ground truth. CIN is a future, separately governed subsystem. It is not an Alpha shortcut and is not part of this implementation.

## 3. Fresh source-backed evidence — 2026-12-05

### 3.1 Workflow run 47499531414

The source-backed Scientific Validation workflow ran against main commit `56f502f70e82eaa03c36dc8fa58c643a27da4917`. All four jobs completed successfully:

- benchmark and cumulative lifecycle contracts;
- DR24 and ALeRCE source-backed acquisition;
- source-provenance acquisition and gate-readiness checks;
- immutable historical ALeRCE reference acquisition.

This establishes that the tested acquisition and contract jobs ran successfully. It does not establish a labelled training cohort, physical-source identity, scientific model performance, calibration, anomaly validity, or independent evaluation.

### 3.2 DR24 metadata smoke sample

The job retrieved 150 unique rows from the IRSA DR24 Objects Table HATS OID index.

- Response SHA-256: `4cc5827cd077252ceca99af587e4091e5cb5b4e7ca00a45d0d3a07bbfaaa52c7`
- Query manifest SHA-256: `99523518e0e395a1f980d4e1c77c4305abf2757ea0199a3822bb71d28c2c30ae`
- Partition manifest SHA-256: `6e3a51185fede2660bd0d0479fc85270fcb6215e50b75c6c5d781b1341122806`
- Selection: first 150 OIDs in lexicographic order.
- All 150 rows came from one spatial partition: `Norder=3, Npix=257`.
- The sample covers approximately RA 3.87–4.85 degrees and Dec -29.61 to -29.54 degrees.
- The `ngoodobsrel` median is 1; 75% of rows have at most 42 good released observations.

**Disposition:** valid connectivity and schema-smoke evidence only. It is not sky-representative, cadence-representative, or a scientific feature sample. Do not use it to estimate coverage, class performance, or survey-wide distributions.

The next DR24 sample must be predeclared and stratified over the actual public-survey footprint. The sampling unit must be the ZTF object record, with known inclusion probabilities or explicit stratum weights. Include sky cells, released-observation-count bands, and available filter/program metadata. Preserve the random seed and the full selected-ID list. Use a separate, deliberately selected edge-case sample for QC tests. Do not combine the two samples when estimating population rates.

### 3.3 Live ALeRCE response

The live query returned 150 unique OIDs and eight predicted classes:

| Class | Rows |
|---|---:|
| Periodic-Other | 53 |
| E | 25 |
| LPV | 23 |
| YSO | 20 |
| CEP | 14 |
| RRL | 11 |
| CV/Nova | 3 |
| SNIa | 1 |

The response contains two classifier-version values: `lc_classifier_1.1.13` (143 rows) and `hierarchical_rf_1.1.0` (7 rows).

Response SHA-256: `5ecdeff0edc52bd7ba920acdf2a28847aa0ed7826d48c15671b1c3db493b8e7d`.

**Disposition:** live reference-system monitoring only. The response is not ground truth. The mixed version values need explanation and a version-pinned query before any model/reference comparison. The eight observed classes do not provide a complete 15-class cohort.

### 3.4 Frozen historical reference retrieval

The historical archive download passed the declared MD5 check and its SHA-256 was recorded:

- Archive: `files_for_lc_classifier_SanchezSaez2020.tar.gz`
- MD5: `f0c8c47fb530613718a3cf0c4678a3e4`
- SHA-256: `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`
- Required archive members were present:
  - `labeled_set_lc_classifier_SanchezSaez_2020.csv`
  - `features_for_lc_classifier_20200609.csv`
  - `ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv`

The workflow artifact contains the archive manifest, not the full historical archive contents. This run therefore verifies the pinned download and required member names. It does not re-audit the row contents or prove scientific label validity.

### 3.5 DR24 identity constraint

The IRSA DR24 tutorial states that ZTF object IDs are defined per filter, field, and quadrant. A single astrophysical source can therefore appear as multiple ZTF object IDs. The `ObjRA` and `ObjDec` coordinates are inherited from the input reference-image seed catalogue for the corresponding field, readout channel, and filter.

This means:

- an OID is not automatically a unique physical-source identity;
- one astrophysical source can map to multiple OIDs;
- Gaia matching must use the reference-image astrometric epoch, not an assumed epoch;
- a fixed-radius nearest-neighbour match is not enough to confirm identity.

## 4. Source portfolio decision

| Source | Evidence role | Label status | Rights position found | Alpha decision |
|---|---|---|---|---|
| ZTF DR24 public light curves | Real observation input | No class labels | IRSA public-data terms apply only to eligible public products; exclude private/proprietary observations | **Admit as observation source** after exact public-sample pinning and source-semantic QC |
| Frozen ALeRCE v0.2.0 | Historical benchmark/reference | Weak/reference labels | Exact redistribution and downstream use terms need to remain recorded separately | **Keep frozen and reference-only**; do not use as independent test truth |
| Live ALeRCE TAP | Reference-system monitoring | Classifier outputs | Public endpoint does not itself prove redistribution rights | **Reference-only**; pin classifier version and query |
| Gaia DR4 `vari_classifier_result` | Weak-label/candidate-prioritisation source | Supervised classifier scores; not independent truth | CC BY-NC 3.0 IGO | **Conditional research-only lane**; exclude from commercial training unless rights are separately granted |
| ZTF BTS/TNS | Independent transient reference candidate | Spectroscopic classifications for supported events; not complete for all source classes | Public availability does not settle reuse rights for every TNS classification table or third-party export | **Prioritise a transient-only independent test lane** after exact snapshot, terms, identity, and taxonomy checks |
| OGLE variable-star catalogues | Specialist variable-star reference | Catalogue and survey classifications; strength differs by class | OGLE Atlas terms specify non-commercial scientific or educational use only | **Conditional non-commercial research lane**; not commercial training data |
| PLAsTiCC | Simulation and software-method benchmark | Known simulated labels | Zenodo record declares CC BY 4.0 | **Use only for simulation tests**; never report as real ZTF validation |
| StarEmbed ZTF_40k | Periodic-variable benchmark candidate | Seven-class dataset labels | Publisher's declared licence does not settle all upstream component terms | **Keep conditional**; current split, lineage, time, and rights blockers remain |
| LEAVES DR1 | Cross-survey supplementary candidate | Catalogue-derived labels with mixed provenance | Aggregate licence does not settle all upstream component restrictions; Gaia DR3 component is NC | **Keep conditional**; no approved training or independent test cohort |

### 4.1 Gaia DR4: permitted and prohibited roles

Gaia DR4 documentation describes supervised scores for 48 variability classes and subclasses, produced by up to four classifiers for nearly 278 million candidate variables. The `vari_classifier_result` table contains 315,099,329 rows and 54 columns. A source may appear in multiple rows because multiple classifiers are used. Only a subset of approximately 26 million sources receives a single best-class assignment.

The table exposes `classifier_name`, `classifier_best_class_name`, `classifier_best_class_prob`, and `used_in_training`.

Use policy:

- retain the exact `classifier_name` and source release;
- filter out `used_in_training=true` for any held-out comparison;
- choose one documented classifier/version per experiment;
- preserve all source-level probabilities and native Gaia taxonomy;
- deduplicate only after classifier and source identity are explicit;
- do not map class labels to the project's 15 classes without a reviewed ontology;
- do not use Gaia's own classifier output as independent truth for a model trained or tuned against it.

Filtering `used_in_training=false` is necessary for a less contaminated comparison. It does not make the output independent astrophysical truth. The Gaia paper documents training-label inheritance, class imbalance, classifier memorisation for small classes, and calibration limitations.

The table's CC BY-NC 3.0 IGO licence prevents treating it as a generally commercially reusable source. Any non-commercial experiment must remain separated from commercial training artifacts, and any future use must pass a source-specific rights review.

### 4.2 BTS: use only as a transient reference lane

The BTS page reports 11,871 spectroscopically confirmed transients brighter than 19 mag as of the 2026-12-05 indexed page, including 11,727 supernovae and 144 other transients. Its counts are dynamic.

BTS is useful for transient classes with suitable spectra and taxonomy. It is not a representative sample of all ZTF detections, Galactic variables, AGN, or all 15 project classes. Magnitude limits, follow-up capacity, sky coverage, and spectroscopic selection create selection effects. The BTS page also notes that subtype assignments are less complete than basic type assignments and that class totals can overlap hierarchically.

Qualification steps:

1. Obtain an immutable BTS/TNS snapshot and exact source terms.
2. Preserve spectrum/classification origin, observation date, source publication, classification quality, and provisional/final state.
3. Match exact ZTF identifiers where available; use coordinates only as a secondary identity route.
4. Audit the corresponding DR24 observations and reference-image epoch.
5. Keep ambiguous, multiple, and unmatched associations separate.
6. Freeze an independent transient test subset before model development.
7. Report BTS-only performance separately and only for supported classes.

Do not merge BTS type labels into the full project taxonomy by string replacement. For example, a TDE or an unclassified transient has no exact corresponding class in the frozen 15-class order and must remain unmapped or unknown.

### 4.3 OGLE: limited variable-star lane

The inspected OGLE Atlas terms state that its content may be used only for non-commercial scientific or educational activities. It can be considered for a separate variable-star benchmark after pinning the catalogue release, exact files, label semantics, and source coordinates.

Do not use it in a commercial training path. Do not assume that a catalogue type name is equivalent to a project class. Keep each OGLE subclass and its source paper in the label provenance.

### 4.4 PLAsTiCC: simulation-only lane

The PLAsTiCC Zenodo record declares CC BY 4.0 and identifies the dataset as the unblinded simulation challenge data. The associated challenge describes realistic LSST simulations, not real observed ZTF light curves.

Use it to test:

- feature and model pipeline interfaces;
- XGBoost/LightGBM comparison code;
- group-split and manifest generation;
- calibration and selective-prediction tooling;
- anomaly and SHAP software behavior.

Do not use it to claim ZTF performance, real-sky anomaly discovery, or transferability to DR24. Any experiment must be labelled `SIMULATION_ONLY` in its registry and output.

## 5. Label ontology: frozen classes and mapping rules

The repository test contract confirms this frozen class order:

1. AGN
2. Blazar
3. CEP
4. CV/Nova
5. DSCT
6. E
7. LPV
8. Periodic-Other
9. QSO
10. RRL
11. SLSN
12. SNII
13. SNIa
14. SNIbc
15. YSO

The order and names must not change in this review.

A separate, versioned crosswalk must record, for each source-native label:

- source and release;
- source-native class string and hierarchy;
- evidence type (spectroscopic, expert, catalogue, classifier, or simulation);
- target project class, or `UNMAPPED`;
- mapping rationale and reviewer;
- ambiguity and quality flags;
- rights status;
- whether the row is eligible for training, calibration, or independent evaluation.

Rules:

- An exact spectroscopic Type Ia label may map to `SNIa` after identity and quality review.
- A secure Type II spectrum may map to `SNII`; preserve IIb/IIn and other subtype strings as source metadata.
- Secure Type Ib/Ic labels may map to `SNIbc`; preserve the subtype.
- SLSN labels may map to `SLSN` only after the source's subtype definition is checked.
- Gaia or OGLE variable-star labels may map to `CEP`, `DSCT`, `E`, `LPV`, `RRL`, `YSO`, or another class only when the source-native definition supports an exact scientific match.
- Generic `AGN`, `QSO`, and `Blazar` labels are related but not interchangeable. Preserve their hierarchy.
- Generic `variable`, `transient`, `other`, ambiguous, or low-confidence labels remain `UNMAPPED` or `UNKNOWN`.
- No label is created from a ZTF light curve alone, an ALeRCE prediction, a Gaia classifier prediction, or a community majority vote.

Do not force complete 15-class coverage if the sources do not provide defensible labels. Report class support and unsupported classes. Any narrower accepted claim requires an explicit Project Owner scope decision and a revised claim matrix.

## 6. Source identity and cross-match protocol

### 6.1 Establish the correct coordinate epoch

Before matching Gaia to ZTF:

1. Identify the precise reference-image seed catalogue and epoch used for each DR24 `fieldid`, `rcid`, and `filterid`.
2. Verify the frame, coordinate convention, and positional uncertainty for that seed catalogue.
3. Propagate Gaia astrometry to that reference-image epoch. Use the source's proper motion and the available covariance information. Include parallax and radial velocity only when the source and the required parameters support them.
4. Do not substitute the light-curve observation times for the reference-image epoch. The DR24 object coordinates are seed-catalogue coordinates.

### 6.2 Probabilistic association

A candidate association must use more than a fixed nearest-neighbour radius.

For each candidate pair, retain:

- angular separation;
- propagated position and epoch;
- positional covariance from both catalogues;
- Mahalanobis positional residual;
- local source density;
- candidate likelihood and competing candidates;
- proper-motion and parallax quality;
- blend/confusion flags;
- field, quadrant, and filter identifiers;
- the adopted acceptance threshold and its validation evidence.

Use a probabilistic or likelihood-ratio method. Estimate false-association rates with position-shift or control-field experiments that preserve local sky density. Measure completeness and reliability separately. Select a threshold before inspecting model performance.

### 6.3 Identity grouping

A verified physical source can have multiple ZTF OIDs across filters and field/quadrant boundaries. Build an identity-group manifest only for associations that pass the reviewed identity rule.

- Preserve every original OID.
- Preserve all candidate associations and ambiguity.
- Do not collapse OIDs based on nearest distance alone.
- Do not treat a Gaia source ID as proof of one-to-one ZTF identity.
- Split train, calibration, and test by physical identity group, not by light-curve row or OID alone.
- If identity is uncertain, exclude the record from supervised cohort construction or hold it in a separate ambiguous lane.

### 6.4 Manual and negative controls

The cross-match validation sample must include:

- high-confidence matches;
- crowded-field matches;
- sources near field/quadrant boundaries;
- high-proper-motion sources;
- multiple-candidate matches;
- unmatched catalogue sources;
- position-shift negative controls;
- independently reviewed examples from more than one sky-density regime.

Report match reliability by source type, sky density, magnitude, and astrometric quality. A single global precision value is not sufficient.

## 7. DR24 observation, QC, and feature validation

### 7.1 Public-data scope

DR24 includes public and private programme products. The Alpha default must be restricted to explicitly eligible public observations. Do not assume all DR24 products are public. Do not include i-band observations in a public-only cohort without verifying the programme origin; the current DR24 source documentation identifies i-band epochs as private-survey time.

### 7.2 Required light-curve evidence

The current 150-row Objects Table sample is metadata-only. It does not complete WKS-01.

The next source-backed test must retrieve actual rows from the DR24 Lightcurves HATS catalogue and preserve:

- OID, filter, field, and readout channel;
- the original `hmjd`, `mag`, `magerr`, `clrcoeff`, and `catflags` arrays;
- row and epoch counts;
- query text, source release, retrieval time, and payload hash;
- missing and failed retrievals;
- observation eligibility and public/private status where available.

Do not change the native time scale, magnitude system, or flags during acquisition. Any derived transformation must have a separate versioned field and numerical tests.

### 7.3 QC policy

Keep the raw observations unchanged. Derive named QC views with explicit bit-level flag rules.

Test at least:

- null or non-finite time, magnitude, and uncertainty;
- zero or negative uncertainty;
- duplicate timestamps and epochs;
- invalid or missing filters;
- empty and single-epoch light curves;
- extreme outliers;
- quality-bit combinations;
- sparse cadence and seasonal gaps;
- observation-count and magnitude-dependent exclusions.

Report exclusion counts by reason, class where labels exist, sky region, filter, and source. Compare strict and permissive policies. Do not adopt one flag threshold as a universal truth without a sensitivity report.

### 7.4 Feature contracts

Keep two feature paths distinct:

- frozen v0.2.0: 42 features in `final_feature_set_v0.2`;
- experimental DR24-native feature schema: 56 slots.

Validate the 42-feature contract against its frozen source artifact. Validate the experimental schema independently against DR24-native inputs, with units, time cutoffs, missing-value rules, and numerical reference tests. Never align the two schemas by position, renaming, or imputation.

## 8. Cohort and experiment qualification

A candidate cohort passes only when every relevant source and object passes the following sequence:

| Gate | Required evidence | Fail-closed result |
|---|---|---|
| C-01 Source pin | Release/revision, file list, query, retrieval date, SHA-256 | BLOCKED |
| C-02 Rights | Separate research, training, redistribution, and commercial-use decisions | BLOCKED |
| C-03 Label validity | Native label, origin, quality, hierarchy, and independent evidence type | BLOCKED |
| C-04 Identity | Verified object association, alternatives, ambiguity, and unmatched ledger | BLOCKED |
| C-05 Observation integrity | DR24 programme eligibility, time, photometry, and QC report | BLOCKED |
| C-06 Taxonomy | Reviewed mapping to the frozen 15-class contract or explicit UNMAPPED state | BLOCKED |
| C-07 Split integrity | Physical-source group manifest and zero overlap across partitions | BLOCKED |
| C-08 Selection function | Sky, magnitude, cadence, filter, source, and class distributions | BLOCKED |
| C-09 Reproduction | Code commit, environment, commands, hashes, outputs, and logs | BLOCKED |

A single approved row does not make an entire source eligible. Store inclusion and exclusion decisions per record.

### 8.1 Required data partitions

For a supervised experiment, create disjoint physical-source groups for:

- training;
- model-selection validation;
- calibration;
- final independent test.

The final test set must remain untouched until model, features, thresholds, and calibration are frozen. Where data volume permits, add a future-time holdout and a separate source/survey holdout. Do not tune on the independent set.

### 8.2 Minimum sample adequacy

Do not set a fixed minimum count without a statistical reason. Before data acquisition or evaluation:

1. define the primary endpoint;
2. define the desired confidence-interval width or minimum detectable difference;
3. estimate class prevalence and the number of independent physical-source groups;
4. account for clustering and source-level duplicates;
5. define how rare and unsupported classes are reported;
6. calculate power or precision before examining model outcomes.

As an illustration only, a Wilson 95% interval for a class recall near 0.8 needs about 245 independent test objects to reach an approximate half-width of 0.05. This is not a universal sample-size rule. The actual requirement depends on the expected metric, prevalence, dependence, and desired claim.

The frozen 150-object v0.2.0 benchmark, with 10 objects per class, is a reproducibility reference. It is not enough to support precise population-level class claims.

## 9. Model, calibration, uncertainty, anomaly, and explanation criteria

These steps begin only after the cohort and split gates pass.

### 9.1 XGBoost and LightGBM comparison

- Use the same eligible objects, feature definitions, folds, training budget, and compute limits.
- Group by physical source.
- Keep the feature schema and class order fixed within each experiment.
- Record software versions, hyperparameters, seeds, and model hashes.
- Report per-class precision, recall, F1, support, confusion matrix, macro metrics, balanced accuracy, log-loss, and appropriate one-vs-rest PR-AUC.
- Report object-level bootstrap confidence intervals and paired model differences.
- Record runtime and memory use.
- Do not pick a model based only on overall accuracy.

### 9.2 Calibration and uncertainty

Fit calibration on a dedicated calibration partition, not on training or final test data. Evaluate:

- reliability diagrams;
- multiclass Brier score and log-loss;
- class-wise calibration where support permits;
- calibration uncertainty and subgroup stability;
- performance under time, sky, cadence, and source shift.

Temperature scaling or another method is acceptable only if the held-out evidence supports it. A probability must not be displayed as calibrated until the calibration artifact and evaluation report are pinned to the exact model.

### 9.3 Abstention

Define the rejection rule before final evaluation. Report:

- coverage-risk curves;
- risk at declared coverage levels;
- per-class coverage;
- low-evidence, missing-band, sparse-cadence, and out-of-domain cases;
- reasons for abstention.

Do not equate low classifier confidence with an astrophysical anomaly.

### 9.4 OOD and scientific anomaly

Keep separate outputs for:

- class prediction uncertainty;
- out-of-distribution detection;
- astrophysical anomaly score.

A scientific anomaly method requires its own hypothesis, controls, evaluation sample, false-positive analysis, and reproducible case review. A generic Isolation Forest or OOD score does not prove anomaly discovery. Simulation results must remain simulation-only.

### 9.5 SHAP

Explain the exact model and feature schema used for the prediction. Test additivity, numerical consistency, perturbation stability, feature-randomisation/model-sanity, correlated-feature behavior, and subgroup stability. SHAP explains model behavior. It does not prove causal astrophysics.

## 10. Updated Phase Alpha gate assessment

This is the evidence status after reviewing the repository and the 2026-12-05 source-backed run.

| Gate | Current status | What is still required |
|---|---|---|
| A0 Claim inventory and baseline lock | PARTIAL | Re-run and archive the exact baseline artifact audit; preserve the frozen class order and 42-feature schema |
| A1 Source qualification and rights | BLOCKED for labelled cohort | BTS/TNS terms, Gaia/OGLE lane approvals, StarEmbed/LEAVES resolution, and exact source pins |
| A2 Identity and taxonomy | BLOCKED | Reference-image epoch, probabilistic cross-match, physical-source groups, and reviewed class crosswalk |
| A3 Time, photometry, and QC | PARTIAL | Real DR24 light-curve retrieval, public-programme filtering, bit-aware QC, and sensitivity evidence |
| A4 Feature validation | PARTIAL | Numerical and temporal validation of both the frozen 42-feature path and experimental 56-slot path |
| A5 Cohort qualification | BLOCKED | Rights-cleared, label-qualified, identity-verified cohort with adequate independent class support |
| A6 Experiment registration | BLOCKED for real-data experiment | Freeze approved cohort, splits, model protocol, metrics, seeds, and independent test before training |
| A7 Model comparison | BLOCKED | Run XGBoost and LightGBM on approved real observations and compare on locked splits |
| A8 Calibration and selective prediction | NOT_VERIFIED | Held-out calibration, uncertainty, and coverage-risk evidence tied to the exact model |
| A9 OOD/anomaly/novelty | NOT_VERIFIED | Separate methods and an appropriate real-data evaluation set |
| A10 Explainability | NOT_VERIFIED for real model | SHAP sanity and stability report for the accepted model |
| A11 Independent/generalisation study | BLOCKED | Untouched spectroscopic/source/time holdouts with class-specific evidence |
| A12 Red Team and sign-off | NOT_COMPLETE | Independent challenge, objection disposition, and required scientific sign-off |

The current source-backed run does not change these statuses to PASS. It proves bounded retrieval and manifest checks only.

## 11. Ordered execution plan to close Alpha

### Workstream 1 — source and rights

1. Keep DR24 as the real observation source and explicitly pin public-programme observations.
2. Request or obtain the exact BTS/TNS snapshot and terms for the transient-only independent reference lane.
3. Prepare a separate Gaia DR4 weak-label lane. Do not put it into a commercial cohort.
4. Prepare a separate OGLE variable-star research lane only after its non-commercial use is approved for this project.
5. Keep StarEmbed and LEAVES excluded until each unresolved upstream right, identity, and label issue is resolved.
6. Use PLAsTiCC only to test pipeline code and method behavior on simulations.

### Workstream 2 — identity and taxonomy

1. Obtain DR24 reference-image metadata and epochs by field, readout channel, and filter.
2. Implement a reproducible probabilistic match with positional covariance and local sky density.
3. Establish a reviewed identity-group manifest.
4. Write the source-native-to-project taxonomy crosswalk.
5. Preserve ambiguous, hierarchical, and unsupported labels as such.

### Workstream 3 — DR24 observations and features

1. Replace the current lexicographic smoke selection with a deterministic sky-stratified sample.
2. Retrieve real DR24 light curves for that sample and hash the original payload.
3. Build a separate edge-case QC sample.
4. Quantify strict and permissive QC selection effects.
5. Validate all 42 frozen features and the 56-slot experimental schema independently.

### Workstream 4 — qualified cohort and experiments

1. Apply the source qualification gates record by record.
2. Freeze a manifest with exact input hashes, labels, identity groups, exclusions, rights, and taxonomy.
3. Register disjoint train, validation, calibration, and independent test groups.
4. Predeclare endpoints and class support requirements.
5. Train XGBoost and LightGBM only after the above gates pass.
6. Evaluate calibration, abstention, anomaly, SHAP, and independent generalisation on the locked protocol.

### Workstream 5 — Red Team and sign-off

1. Attempt to falsify the cross-match and inspect negative controls.
2. Search for source, object, temporal, and feature leakage.
3. Recompute reports from pinned manifests.
4. Review rare classes and selection effects.
5. Close every critical objection or leave the affected claim blocked.
6. Obtain the required named scientific approvals and Project Owner rights/scope decisions.

## 12. Decision register

| Decision | Status | Reason |
|---|---|---|
| Preserve v0.2.0 benchmark and 42-feature contract | CONFIRMED | Frozen repository contracts and scientific plan |
| Use DR24 as raw observation source | APPROVED WITH SCOPE LIMITS | Public/private and source-semantic controls remain required |
| Use ALeRCE as independent truth | REJECTED | It is a reference classifier and weak-label source |
| Use Gaia DR4 classifier labels as ground truth | REJECTED | Supervised outputs with inherited training-label bias |
| Use Gaia DR4 in a separate non-commercial weak-label lane | CONDITIONAL | CC BY-NC 3.0 IGO and scientific limitations |
| Use BTS as a transient-only independent test candidate | CONDITIONAL | Spectroscopic value is strong; snapshot, rights, identity, and selection still require qualification |
| Use OGLE in a separate non-commercial variable-star lane | CONDITIONAL | Terms restrict use to non-commercial scientific or educational activity |
| Use PLAsTiCC to prove ZTF performance | REJECTED | Simulated LSST challenge data are not real ZTF observations |
| Use CIN consensus as training truth | REJECTED | Community consensus is an annotation, not automatically validated truth |
| Train a real-data Preview 6 model now | NO-GO | A5 and A6 are blocked |
| Declare Phase Alpha complete now | NO-GO | A1, A2, A5, A7, A11, and A12 remain blocked or incomplete |

## 13. Risks and mitigations

| Risk | Consequence | Mitigation |
|---|---|---|
| Classifier outputs reused as labels | Circular validation and inflated performance | Keep weak-label lanes separate; require an independent reference |
| Unverified cross-match | Wrong physical-source labels and split leakage | Epoch-aware probabilistic matching, controls, and manual adjudication |
| ZTF OID treated as astrophysical identity | Same source can cross data partitions | Build physical-source groups across filter, field, and quadrant |
| Survey selection bias | Misleading population performance | Report per-source and per-stratum results; use independent samples |
| Non-commercial data enters a commercial path | Rights breach and unusable commercial artifact | Separate registries and enforce operation-specific rights gates |
| Synthetic data reported as observational validation | False scientific claim | Enforce `SIMULATION_ONLY` lineage |
| Small class support | Unstable recall, precision, and calibration | Predeclare power and confidence-interval targets |
| UI exposes uncalibrated confidence | Misleading scientific interpretation | Gate display by model/calibration artifact identity |
| Human consensus treated as truth | Correlated annotation bias | Blind tasks, repeated independent responses, expert review, preserved disagreement |

## 14. Required experiment manifest fields

Every cohort or model experiment must pin at least:

- experiment ID and protocol version;
- Git commit and working-tree state;
- source names, releases, URLs/DOIs, rights and permitted operations;
- exact retrieval time, query, files, schemas, and SHA-256 hashes;
- original source IDs and physical-source identity groups;
- cross-match method, epoch, covariance, thresholds, alternatives, and negative-control results;
- source-native labels, label evidence type, taxonomy version, and mapping decisions;
- inclusion/exclusion reason codes;
- observation time, filter, programme, quality and QC policy;
- feature schema, order, units, cutoff and feature hashes;
- split assignments, grouping policy, seeds and overlap audit;
- model library versions, configuration, compute environment and model hashes;
- calibration and abstention artifacts;
- predictions, metrics, confidence intervals, failure cases and limitations;
- execution commands, logs, reviewer decisions and approvals.

Large raw datasets remain outside Git. Git stores code, policies, manifests, hashes, and reports.

## 15. External references

Primary and authoritative sources reviewed on 2026-12-05:

1. [Gaia DR4 documentation, release 1.0 (30 November 2026)](https://gea.esac.esa.int/archive/documentation/GDR4/).
2. [Gaia DR4 Section 15.4 — General classification](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_cls/).
3. [Gaia DR4 `vari_classifier_result` table metadata, columns, row count, DOI, and licence](https://gaia.aip.de/metadata/gaiadr4/vari_classifier_result/).
4. Chornay et al., [Gaia Data Release 4: Supervised Classification of Variable Sources](https://arxiv.org/abs/2612.02893).
5. [IRSA ZTF DR24 HATS light-curve tutorial](https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/).
6. [ZTF DR24 release notes](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf).
7. [ZTF Bright Transient Survey](https://sites.astro.caltech.edu/ztf/bts/bts.php).
8. [OGLE Atlas terms of use](https://ogle.astrouw.edu.pl/atlas/terms.html).
9. [PLAsTiCC unblinded dataset, Zenodo DOI 10.5281/zenodo.2539456](https://zenodo.org/records/2539456).
10. Budavári & Szalay, [Probabilistic Cross-Identification of Astronomical Sources](https://doi.org/10.1086/587156).

---

## Final disposition

**Phase Alpha remains OPEN.** The scientifically defensible path is now explicit. The next critical actions are: (1) obtain an immutable and rights-reviewed BTS/TNS snapshot, (2) establish DR24 reference-image epochs and object identity groups, and (3) replace the biased lexicographic smoke sample with an auditable sky-stratified light-curve sample.

No scientific gate is marked PASS by source retrieval alone. No real-data training should begin until the cohort and experiment-registration gates pass. No baseline, production model, main branch, or release is changed by this review.


## 2.1 Think-tank operating model from the supplied project source

The supplied 16-seat proposal defines capacity for 16 specialist roles; it does not require all 16 roles to attend every working session. Its recommended meeting pattern is:

- 7–9 roles for recurring decisions and project priority;
- 3–5 roles for focused specialist reviews;
- 6–10 roles for cross-disciplinary brainstorming;
- all 16 roles for stage reviews and red-team evaluation.

The Founder / Project Owner is a separate decision role, not one of the 16 specialist seats. This review follows that separation: scientific specialists advise on scientific validity, engineering roles advise on implementation, and the Project Owner retains scope, resource, and rights decisions.

## 2.2 CIN cannot replace source qualification in Alpha

The supplied Cosmic Intelligence Network architecture is a proposed independent subsystem. Its specification separates:

1. raw individual contributions;
2. quality-controlled contributions;
3. aggregated community assessments;
4. expert annotations and adjudications;
5. research-ready annotations;
6. scientifically validated evidence.

Its minimum quality controls include independently validated gold-standard tasks, repeated independent assessments, blind presentation where practical, task-specific contributor calibration, and preservation of disagreement. Consensus algorithms must be evaluated against expert-reviewed references. A fixed number of votes does not guarantee reliability.

The CIN specification explicitly states that community consensus does not automatically become scientific ground truth and that annotations must not be introduced into the frozen benchmark merely because the community agrees.

**Alpha decision:** do not implement CIN, use community voting, or generate new human labels as a shortcut to close A1/A2/A5/A11. CIN may later create a separately governed annotation source. Before any model use, it needs its own validation study against appropriate independent references, with reliability, task-presentation sensitivity, selection bias, correlated errors, and generalisation measured. Raw contributions and aggregated results must remain separate and traceable.

This respects the source document's stated relationship: ZTF Classifier and CIN must remain independently useful, and neither may treat the other as an unquestionable source of truth.


## 2.3 Binding Park scope and the Phase Alpha boundary

The submitted Technology Park worksheet AP-02-140503 was inspected directly (Section 2-10). It describes public ZTF observations, public labelled data with provenance, preprocessing and feature engineering, XGBoost/LightGBM, calibrated confidence and abstention, anomaly assessment, SHAP, independent validation, and a reproducible software workflow. The worksheet does not approve a particular third-party label source or imply rights to any external dataset.

The latest Project Owner decisions recorded in Issue #158 on 2026-12-02 and 2026-12-03 bind the Preview 6 target as follows:

- Preview 6 must implement and demonstrate all 15 worksheet claims in the actual installable Windows application.
- WKS-14 is documentary traceability to the submitted worksheet's phases, outputs, durations, and actual deviations. It is not a new software feature or an internal schedule.
- The submitted worksheet must remain unchanged. Do not invent phase start/end dates or overlaps.
- The accepted Preview 5.5 UI/UX is frozen as the reference baseline.
- The older 100,000-light-curve target is not a Preview 6 worksheet acceptance gate.
- No capability passes because a UI label, mock, detached notebook, fixture-only test, or green CI exists. Exact-version end-to-end evidence is required.

This review addresses the scientific Phase Alpha prerequisites and decision gates only. It does **not** close the complete Preview 6 acceptance target, change the worksheet, alter the UI baseline, or authorise release. External source lanes in this review are conditional options for a worksheet-required claim; they are not a separate data-expansion programme. Do not download or adopt a source until its use is necessary, its exact rights and version are verified, and its role is recorded.


## 3.6 Existing LEAVES / ASASSN-V evidence — important prior work

The repository's current source register contains a more advanced bounded association audit than the 2026-12-05 metadata smoke described above. This prior evidence must be retained and used as the starting point for the next identity work; it must not be replaced by the 150-row metadata probe.

### Pinned source file and label limits

- NADC LEAVES DR1 record declares CC BY 4.0.
- The audited label CSV is 34,523,288 bytes with SHA-256 \`ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8\`.
- The published collection combines ASAS-SN, Gaia DR3 and ZTF DR2. Its label construction is catalogue-based and uses source-specific classifier/selection criteria; it is not a homogeneous spectroscopic truth set.
- The Gaia DR3 component is separately labelled CC BY-NC 3.0 IGO. The aggregate LEAVES CC BY 4.0 statement does not resolve the upstream Gaia component rights. Keep GaiaID records out of a commercial lane pending written rights clarification.
- The CSV has 1,112,515 ID/band label rows and 1,100,564 unique IDs. The publisher's total of 1,112,545 light curves uses a different count grain. The 30-count difference is unresolved and must not be described as 30 missing physical sources.
- The file audit retains 81 conflicted ASASSN-V IDs and 409 unparseable source designations. The current register records 474,813 eligible ASASSN-V IDs after these exclusions. Preserve all excluded IDs and reason codes.

### Stratified 90-source cross-match pilot

The previous PR #338 audit ran a fixed sample of 90 ASASSN-V sources, ten per each of nine variable-star leaf classes: CEP, DSCT, EA, EW, M, ROT, RRAB, RRC, and SR.

- 470 unique DR24 OID candidates were returned.
- There were zero query errors and zero shared OIDs across the 90 sampled source IDs.
- 47/90 sources had at least one candidate within 10 arcsec.
- 41/90 had at least one candidate within 1 arcsec.
- 38 of those 41 had multiple candidates within 1 arcsec.
- Six sources had candidates only in the 1–10 arcsec interval.
- 43 sources had no candidate within 10 arcsec.

This is a balanced pilot across nine catalogue leaf classes, not a representative sky sample and not a full 15-class dataset. The high rate of multiple close candidates is direct evidence that nearest-neighbour matching is not adequate.

### Fixed 100-source pilot and light-curve retrieval

A separate fixed sample of 100 ASASSN-V IDs (seed \`20261130\`) was deliberately not stratified. It returned 701 DR24 candidate OIDs:

- 64/100 source IDs had at least one candidate within 10 arcsec.
- 50/100 had a candidate within 1 arcsec.
- 44 of those 50 had multiple candidates within 1 arcsec.
- Only six had exactly one candidate within 1 arcsec; five of these also had additional candidates in the 1–10 arcsec interval.
- 146 eligible g/r candidates within 1 arcsec had \`ngoodobsrel > 0\`; 16 i-band candidates were excluded from that g/r probe.

A bounded light-curve probe retrieved 10/10 selected OIDs and 3,668 epochs. Of these, 3,096 had \`catflags == 0\`. Epoch counts matched Objects Table metadata. All pilot records retained \`identity_confirmed=false\`.

A same-filter diagnostic retrieved two \`zg\` OIDs for each of five sources. Each pair had different field/rcid values and 0.034–0.133 arcsec separation. This confirms that OID multiplicity must be handled; it does not prove a physical association.

**Disposition:** these results raise the existing WKS-02 evidence from a metadata-only smoke to a documented, bounded source audit and light-curve retrieval pilot. They do not approve the cohort. Physical identity is not confirmed, proper motion was not propagated, label conflicts and parse failures remain excluded, sample selection is incomplete, and source-native catalogue labels remain weaker than spectroscopic confirmation.

**Next correct action:** use the stratified 90-source result as the fixed validation set for a new, epoch-aware probabilistic association method. Retain the existing 100-source result only as a separate, non-representative diagnostic. Compare match reliability and completeness across crowding and class strata. Preserve ambiguous/multiple/unmatched cases. Do not train until rights, label semantics, identity groups and leakage-safe splits all pass.
