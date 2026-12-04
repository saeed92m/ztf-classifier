# ZTF Classifier — Phase Alpha Scientific Completion Plan

**Document ID:** ZTF-ALPHA-SCI-001  
**Status:** Proposed execution baseline — not a validation result  
**Scope:** Preview 6 scientific-method and evidence completion  
**Priority:** First project priority  
**Protected baseline:** v0.2.0

## 1. Purpose

Phase Alpha establishes whether Preview 6 scientific claims are correct, reproducible, independently supported and appropriately limited.

Phase Alpha is complete only when:
1. The scientific question and intended use of every claim are explicit.
2. Every data source, label, identity association and transformation has traceable provenance.
3. Every feature has a defensible definition, unit, eligibility rule and numerical validation.
4. Every model result is produced under a predeclared, leakage-controlled experiment.
5. Calibration, uncertainty, abstention, OOD, anomaly detection and explainability are evaluated as distinct claims.
6. Independent evaluation supports the exact scope of each performance claim.
7. Results can be reproduced from pinned inputs, code, configuration and artifacts.
8. Unsupported claims remain BLOCKED or NOT_VERIFIED. Documentation or CI cannot promote them to PASS.

This plan is a work specification. It does not establish that any gate has passed.

## 2. Governance and non-negotiable rules

- Scientific correctness, reproducibility, traceability and independent validation take priority over implementation speed.
- Protect the v0.2.0 baseline: 150 benchmark objects, 15 ALeRCE reference classes, 10 objects per class, 42 frozen features, final_feature_set_v0.2, the established XGBoost baseline identity, historical cutoff 59447.224132 and diagnostics schema 1.1. Verify each item against its artifact before relying on it.
- ALeRCE labels are reference/weak labels, not independent astrophysical ground truth.
- The DR24-native 56-slot feature path is a separate experimental schema. Do not coerce it into the 42-feature baseline by renaming, position or imputation.
- DR24 metadata-only records are not labelled examples. Do not create synthetic, inferred or model-generated labels and present them as ground truth.
- Do not train until the cohort, rights, taxonomy, source identity, quality policy and split manifest are approved.
- Do not use the final test set for feature selection, threshold selection, model selection or calibration.
- No single metric, green CI workflow, successful retrieval, UI screenshot or successful package build proves scientific validity.
- Preserve raw observations and raw annotations. Identify filtered, normalized and aggregated forms separately.
- Do not weaken a scientific criterion to make a test or workflow pass.
- Preserve the accepted Preview 5.5 UI/UX.
- Keep scientific computation CPU-only.
- Human consensus, crowdsourced annotation, model agreement and expert adjudication are separate evidence types. None becomes ground truth without a documented reference and validation process.

## 3. Think-tank review model

The project has a documented 16-role multidisciplinary think-tank framework. This plan assigns Phase Alpha responsibilities to those roles. This is a role-based review structure. It does not claim that 16 external specialists have participated, voted or endorsed the plan.

### 3.1 Scientific review roles

1. Chief Scientist / Time-Domain Astronomy PI — owns the scientific question, intended use and claim boundaries.
2. ZTF Survey/Data Specialist — validates release semantics, source products, observation metadata and survey selection effects.
3. Variable/Transient Astrophysicist — validates class definitions, astrophysical interpretation and follow-up requirements.
4. Time-Series Statistician — validates irregular sampling, uncertainty, statistical tests and experimental design.
5. Astroinformatics/Data Engineer — validates lineage, acquisition, schema, reproducibility and scale.
6. Cross-Match/Catalog Specialist — validates physical-source identity, coordinate matching, ambiguity and catalogue provenance.
7. ML Scientist — designs model comparisons, training controls and statistical learning analysis.
8. Benchmark/Scientific Validation Specialist — owns independent evaluation, leakage controls, uncertainty intervals and acceptance evidence.
9. Scientific Software Architect — checks that scientific contracts map to software interfaces without conflating science and engineering acceptance.
10. Backend Engineer — advises on executable data and experiment interfaces; does not approve scientific claims.
11. MLOps/Security Specialist — checks artifact identity, run isolation and provenance.
12. QA/Reliability Engineer — converts scientific contracts into regression and acceptance tests; a test pass is not scientific sign-off.
13. Scientific UX Specialist — checks uncertainty, provenance and limitation presentation without changing the frozen UI.
14. Product Manager — checks that claims match the approved worksheet and intended users.
15. Scientific Documentation Specialist — maintains canonical methods, data/model cards and decision records.
16. Independent Red Team — challenges assumptions, attempts to falsify claims and reports unresolved risks.

### 3.2 Decision rights

- Scientific acceptance requires the Chief Scientist, relevant domain specialist and Benchmark/Validation Specialist.
- Data rights require a documented Project Owner decision after source-terms review. Technical reviewers cannot grant rights.
- The Red Team can block a claim by identifying missing or contradictory evidence.
- The Project Owner approves scope, resources and consequential changes.
- Engineering readiness is assessed separately in Phase Beta.

## 4. Current evidence baseline

These are repository-documented findings at the audited main revision. Recheck them against the exact working commit before execution.

| Area | Current evidence | Alpha disposition |
|---|---|---|
| v0.2 benchmark | Manifest records 150 objects, 15 classes and 42 features; ALeRCE reference labels | Preserve as historical baseline; not independent ground truth |
| v0.2 features | Frozen 42-feature contract and provenance documentation exist | Verify source artifacts and exact numerical reproduction |
| v0.2 model artifact | Model Card says the original schema-1.0 artifact has not been recovered and independently authenticated; issue #282 remains open | Do not claim production model availability until authenticated |
| DR24 source | Objects Table probe has metadata fields and no labels | Use for source, identity and data-contract tests only |
| DR24 features | Separate 56-slot schema; experimental; classification status NOT_EVALUATED | Validate features independently; do not pass to v0.2 model |
| DR24 QC | strict_clean and likely_usable are diagnostic policies | Study sensitivity and scientific impact before model approval |
| LEAVES DR1 | Candidate with taxonomy, identity, row-count, label-conflict and upstream-rights questions | Conditional candidate; not approved |
| StarEmbed ZTF_40k | Pinned source audit exists; duplicate/split isolation and source-lineage/rights questions remain | Strong candidate for a separate variable-star benchmark; not approved |
| ALeRCE | Useful reference-system lane; label exports require provenance and rights review | Reference agreement only unless stronger evidence is approved |
| Calibration/conformal | Software components exist in v0.2 contracts | No Preview 6 DR24 performance evidence established |
| OOD/anomaly | OOD and scientific anomaly are separate concepts | OOD must not be called astrophysical discovery |
| SHAP | No complete Preview 6 end-to-end validation package established | NOT_VERIFIED until evaluated |
| Independent evaluation | No accepted independent labelled cohort established | BLOCKED |
| Source-backed CI | Workflow steps can pass while evidence-acquisition jobs are skipped | Inspect job-level outcomes and artifacts; skipped is not passed |

## 5. Dataset strategy and source qualification

### 5.1 Separate data roles

Assign every source an explicit role for each experiment:
- TRAINING_LABEL_SOURCE
- CALIBRATION_SOURCE
- INDEPENDENT_TEST_SOURCE
- REFERENCE_SYSTEM
- RAW_OBSERVATION_SOURCE
- UNLABELLED_DISCOVERY_SOURCE
- OOD_OR_ANOMALY_EVALUATION_SOURCE
- DIAGNOSTIC_ONLY

A source may support multiple experiments only when each role has separate manifests, eligibility rules and leakage controls. A source is never ground truth because it is public or contains a label column.

### 5.2 Source options

#### Option A — StarEmbed ZTF_40k

Potential value:
- Labelled multi-band variable-star dataset with published train, validation, test and separate OOD splits.
- Useful for a clearly scoped variable-star classification and OOD benchmark.
- Provides a route to test source-specific feature extraction and model generalization.

Risks:
- The project audit reports duplicate source IDs and an ID overlap between Train and Test in the raw package.
- A group-safe derived candidate exists, but it is not an accepted cohort.
- The paper describes a DR23 origin while a public preparation script references a DR14 HATS source. The released files' actual lineage must be reconciled with the authors or primary build artifacts.
- The host's displayed licence does not by itself resolve all upstream catalogue rights.
- Labels cover a limited variable-star taxonomy, not the full Preview 6 class set.
- Time and feature representation must be reconciled before comparison with native DR24 features.

Feasibility: **High as a candidate external benchmark; conditional for training; not a universal 15-class truth set.**

Required actions:
1. Pin exact dataset revision and all file hashes.
2. Reconcile source-release lineage from primary generation evidence.
3. Verify catalogue-specific licence and redistribution/model-training rights.
4. Re-run duplicate and split-overlap audits from exact pinned bytes.
5. Preserve publisher raw splits; create a separate group-safe derivative with an exclusion ledger.
6. Audit MJD/time-scale, band alignment, uncertainty semantics and preprocessing.
7. Predeclare supported class and OOD scope.
8. Reserve an untouched independent test split.

#### Option B — LEAVES DR1

Potential value:
- Public variable-star light-curve collection combining multiple surveys and taxonomies.
- Candidate overlap with a subset of the frozen variable-star classes.
- Useful as a separate cross-survey robustness study if provenance is clear.

Risks:
- The project audit reports 81 cross-band label conflicts, 409 unparseable identifiers and a 30-row discrepancy against publisher totals.
- Gaia-derived records have separate upstream-rights concerns.
- Its light curves are preprocessed and multi-survey; they are not raw DR24 observations.
- Its taxonomy is not equivalent to the project's 15-class taxonomy.
- A catalogue label or classifier probability is not automatically spectroscopic or expert-confirmed truth.

Feasibility: **Moderate as a supplementary variable-star benchmark; low as a direct DR24 training cohort until identity, taxonomy and rights are resolved.**

Required actions:
1. Retrieve exact official source bytes and compute SHA-256.
2. Reconcile row counts and source-component membership.
3. Isolate records with clear source lineage and acceptable rights.
4. Preserve conflicted, ambiguous and unparseable records in an exclusion/ambiguity ledger.
5. Establish a versioned taxonomy crosswalk with an astrophysicist.
6. Do not flatten parent labels and leaf labels.
7. Keep LEAVES photometry separate from DR24 native observations.
8. Approve a bounded pilot before large retrieval or training.

#### Option C — Native ZTF DR24 observations

Potential value:
- Primary source for source-native light curves, observational provenance and DR24 feature validation.
- Supports acquisition, temporal semantics, photometric fields, quality flags and reproducibility tests.

Limits:
- The Objects Table probe is unlabelled.
- DR24 light curves are observations, not astrophysical class labels.
- A DR24 OID is not automatically a unique physical source across filters, fields or quadrants.
- DR24 photometry has documented caveats: hmjd is heliocentric-based and exposure-midpoint; mag assumes zero colour in the AB system; magerr excludes some calibration/systematic uncertainties; clrcoeff carries a colour term; catflags encodes quality conditions.

Feasibility: **High for raw-data, QC and feature validation; insufficient for supervised model evaluation without a separate label source.**

Required actions:
1. Pin DR24 release, query, schema and returned artifact hashes.
2. Preserve source-native identifiers and observation rows.
3. Test time, band, magnitude, error and quality semantics.
4. Compare QC policies and quantify their effects on each feature.
5. Use independent labelled sources only through separately audited identity associations.
6. Retain unmatched and ambiguous records.
7. Never fabricate labels for DR24 metadata.

#### Option D — ALeRCE reference lane

Potential value:
- Historical baseline reference and live reference-system comparison.
- Useful for drift monitoring and controlled agreement analysis.

Limits:
- Class predictions are not independent astrophysical ground truth.
- The 150-object baseline is small and balanced.
- Current service output and historical snapshots are different evidence.

Feasibility: **High as a reference-system lane; unsuitable as the sole independent test set.**

Required actions:
1. Keep historical snapshot and live TAP output separate.
2. Pin API/table, query, timestamp, response hash and schema.
3. Label all outputs as reference predictions.
4. Report agreement and disagreement, not ground-truth accuracy.
5. Do not train on reference predictions unless a separate weak-supervision experiment is approved and independently evaluated.

#### Option E — Gaia DR4 supervised variability catalogue

Potential value:
- Official Gaia DR4 was released on 2026-12-02 and covers 66 months of observations from 2014-07-25 to 2020-01-20.
- Its variability release reports 27 million classified stars grouped into 36 published best classes, derived from a larger set of 48 trained variability classes.
- The Gaia DR4 supervised-classification paper documents the training, validation, feature construction and class taxonomy.
- The classifier input is Gaia photometric time series, mean spectrophotometry and astrometry. This is a separate survey/instrument input path from ZTF photometry and may support a bounded cross-survey weak-label study.
- ESA DR4 usage instructions state that Gaia data are open and free to use with the required ESA/Gaia/DPAC credit.

Limits:
- Gaia DR4 training labels are drawn from cross-matches to literature catalogues; they inherit catalogue selection bias, contradictory labels and misclassification.
- Previous Gaia data releases are included in the literature cross-match. Gaia outputs are not independent spectroscopic truth.
- The paper reports that no separate independent validation set was available after model selection, and notes overconfident scores for some classes.
- Gaia uses 158 Gaia-specific features. These are not the frozen ZTF v0.2.0 42-feature schema or the experimental DR24 56-slot schema.
- The Gaia taxonomy differs from the frozen project taxonomy. A versioned class crosswalk is required.
- The Gaia observation window overlaps only part of the ZTF DR24 observing period; time overlap does not establish physical-source identity.

Feasibility: **High as a public weak-label source candidate; not approved for model training or independent evaluation.**

Required actions:
1. Use the official ESA Gaia archive as the authoritative source. Pin exact DR4 table, release, query, timestamp, schema and file hashes.
2. Keep the Gaia source paper's literature labels, Gaia classifier outputs and independent spectroscopic confirmations in separate fields.
3. Build a deterministic ZTF DR24 cross-match sample with proper-motion propagation, coordinate uncertainties, nearest and second-nearest candidates, and an ambiguity ledger.
4. Measure unmatched and ambiguous rates. Do not assume a fixed one-arcsecond radius proves identity.
5. Preserve original Gaia class scores and apply the paper's documented calibration limitations.
6. Recompute ZTF features from ZTF observations; never substitute Gaia feature values into the frozen ZTF feature contract.
7. Approve an explicit class mapping and out-of-scope policy with the scientific reviewers.
8. Keep Gaia classifier predictions out of the independent test set if they are used as training pseudo-labels.
9. Record the required ESA/Gaia/DPAC acknowledgements and cite the release and supervised-classification papers.

Current disposition: **PREQUALIFIED FOR A SMALL, READ-ONLY SOURCE AND CROSS-MATCH AUDIT; TRAINING_APPROVAL=NOT_GRANTED; INDEPENDENT_GROUND_TRUTH=NOT_ESTABLISHED.** See `docs/scientific/GAIA_DR4_LABEL_SOURCE_PREQUALIFICATION_2026-12-04.md`.

### 5.3 Recommended data portfolio

Do not force one source to satisfy every scientific purpose.

1. Frozen v0.2 benchmark: protected regression/reference lane.
2. DR24: raw-observation, QC and feature-reproduction lane.
3. StarEmbed: conditional independent variable-star benchmark after lineage and rights approval.
4. LEAVES: supplementary cross-survey benchmark after source-component and rights approval.
5. ALeRCE: reference-system comparison lane.
6. Expert-adjudicated subset: only if a defined scientific question requires labels that existing catalogues cannot provide.

A source-specific benchmark is preferable to an invalid merged taxonomy. Report performance separately by source, taxonomy, survey and observation regime.

## 6. Label and taxonomy governance

For every label, record:
- source and release;
- original identifier;
- label field and original value;
- taxonomy version;
- label-generation method;
- confidence/probability and selection threshold, if supplied;
- source publication;
- expert or catalogue provenance;
- rights and reuse status;
- ambiguity and conflict status;
- mapping to project classes and scientific rationale.

Rules:
- Preserve original labels.
- Keep parent classes, leaf classes, subclasses and unknown classes distinct.
- Use explicit one-to-one, one-to-many, many-to-one, unsupported and ambiguous mapping states.
- Never map an unsupported class to the nearest available class only to increase sample size.
- Preserve unknown and abstention outcomes.
- Do not treat model-derived labels as independent truth.
- Maintain source-specific taxonomies when a defensible crosswalk is unavailable.

Expert adjudication requires documented evidence, reviewer expertise, review date, rationale and disagreement history. Majority vote alone is not expert adjudication.

## 7. Physical-source identity and cross-match policy

Distinguish:
- survey-native record ID;
- filter-specific or field-specific light-curve ID;
- catalogue source ID;
- coordinate-based association;
- inferred physical-source group ID.

Matching policy:
1. Preserve original IDs and coordinates.
2. Define coordinate epoch, frame, units and uncertainty.
3. Define match radius from astrometric uncertainty and scientific context.
4. Use uncertainty-aware matching where appropriate.
5. Detect one-to-many and many-to-one associations.
6. Keep confirmed, ambiguous, unmatched and rejected outcomes separate.
7. Use proper motion or epoch propagation where relevant.
8. Record candidates, separations, scores, thresholds and software version.
9. Do not use spatial proximity alone as proof of physical identity.
10. Group related records before splitting data to prevent object leakage.

Acceptance evidence: pinned match manifest, per-record decision, ambiguity ledger, reproducible matching code and independent spot-check.

## 8. Time-series and photometry semantics

For every source adapter, define:
- time column, scale, reference and exposure convention;
- time correction and coordinate assumptions;
- photometric system and zero-point assumptions;
- magnitude versus flux semantics;
- uncertainty definition and excluded systematic terms;
- filter/band identifiers;
- quality-flag bit definitions;
- duplicate epoch policy;
- observation ordering;
- upper limits and non-detections;
- calibration and colour-correction policy.

DR24-specific checks:
- Do not rename HMJD to MJD.
- Treat HMJD as heliocentric-based and exposure-midpoint.
- Preserve mag, magerr, clrcoeff and catflags separately.
- Do not assume magerr includes calibration systematics.
- Test negative, zero, NaN and infinite errors.
- Compare strict-clean and likely-usable selection without changing raw data.
- Evaluate source-level quality bits, not only the cloud/moon bit.
- Keep i-band support limitations explicit.

Acceptance evidence: source-document mapping, unit tests, hand-calculated fixtures, independent numerical checks and per-policy sensitivity reports.

## 9. Quality-control methodology

QC must be multi-dimensional, not a single Boolean.

Required dimensions:
- schema validity;
- finite numeric values;
- physical plausibility;
- measurement uncertainty;
- catalogue flags;
- epoch count;
- temporal baseline;
- cadence and gaps;
- duplicate timestamps;
- band coverage;
- source identity confidence;
- photometric calibration context;
- image-level evidence availability.

Required studies:
1. Raw-preserving audit: no source row is silently deleted.
2. Policy comparison: strict, permissive and feature-specific eligibility policies.
3. Sensitivity analysis: quantify changes in feature distributions, class balance and downstream metrics.
4. Missingness analysis: overall, by class, band, time and source.
5. Selection-bias analysis: identify populations preferentially removed.
6. Failure taxonomy: malformed, insufficient, ambiguous, low-quality and source-unavailable states.
7. Repeatability: same pinned input and policy produce identical outputs.

Do not choose a QC threshold by optimizing performance on the final test set.

## 10. Feature validation

### 10.1 Frozen v0.2 feature contract

- Preserve exactly 42 features and their order.
- Verify the canonical feature list from the existing Parquet source.
- Verify each feature's definition, unit, source columns, minimum observations, missing-value behavior and temporal cutoff compatibility.
- Verify the historical cutoff and future-observation exclusions.
- Reproduce feature values from pinned raw inputs.
- Compare numerical outputs against an independent implementation or hand-computed fixtures where possible.
- Test invariance, edge cases and deterministic ordering.
- Do not edit the baseline schema to fit new DR24 data.

### 10.2 DR24-native 56-slot contract

Treat ztf-dr24-native-feature-v1 as a separate schema and experiment.
- Validate each feature mathematically and numerically.
- Verify filter-specific semantics and eligibility.
- Verify single-OID, filter, field and quadrant constraints.
- Test missing-band and insufficient-epoch behavior.
- Validate period-search bounds, frequency grid, aliasing and false-alarm behavior.
- Quantify sensitivity to quality policy, cadence and time baseline.
- Confirm no cross-band colour feature is emitted unless physically supported.
- Keep classification_status=NOT_EVALUATED until a compatible, separately validated model exists.

### 10.3 Feature acceptance tests

For each feature, record:
- mathematical definition and reference;
- physical/statistical meaning;
- units and expected range;
- source columns and provenance;
- required sample size;
- missingness behavior;
- outlier behavior;
- temporal causality;
- numerical tolerance;
- test fixtures;
- stability under resampling/noise;
- known failure modes.

## 11. Leakage-safe experiment design

Before training, register an experiment protocol containing:
- scientific question and intended use;
- source manifests and hashes;
- inclusion/exclusion criteria;
- physical-source grouping;
- class taxonomy and crosswalk;
- preprocessing and feature schema;
- model candidates and search space;
- random seeds;
- split strategy;
- metrics and uncertainty intervals;
- calibration strategy;
- stopping/selection rule;
- test-set access policy;
- expected outputs;
- responsible reviewer.

Split rules:
1. Group all observations and aliases belonging to the same physical source before splitting.
2. Prevent duplicate and near-duplicate records across splits.
3. Prevent overlapping temporal windows from crossing splits where they could leak information.
4. Use time-aware splits for prospective discovery use.
5. Use source/survey holdouts to test domain transfer.
6. Keep training, model-selection validation, calibration and final test roles separate.
7. Lock the final test set before model selection.
8. Record every exclusion and split assignment in a manifest.

Preferred design:
- grouped training set;
- grouped model-selection validation set or nested grouped cross-validation;
- separate calibration set;
- locked independent test set;
- optional temporal or survey-shift test set.

The exact design depends on cohort size and scientific use. Do not prescribe arbitrary fixed percentages before examining group counts and class support.

## 12. Model evaluation

Only begin after the cohort gate is passed.

Compare XGBoost and LightGBM only when both use the same approved cohort, split, feature contract and tuning budget. Include a simple baseline classifier and scientifically justified reference baselines.

Report:
- class support and exclusions;
- confusion matrix;
- per-class precision, recall and F1;
- macro-F1 and balanced accuracy;
- precision-recall measures where appropriate;
- log loss and Brier score for probabilistic outputs;
- confidence intervals using source-group-aware resampling;
- failure examples and subgroup analysis;
- training and inference provenance;
- compute and resource requirements.

Do not report a single accuracy number without class-wise results and data context.

## 13. Calibration, uncertainty, conformal prediction and abstention

Treat these as separate claims.

Calibration:
- Fit calibration only on a dedicated calibration set.
- Never calibrate on the final test set.
- Report reliability diagrams, Brier score, log loss and suitable calibration-error measures.
- Inspect class-wise and subgroup calibration.
- Quantify uncertainty in calibration estimates.
- Evaluate calibration under temporal and source shift.

Predictive uncertainty:
- State whether uncertainty represents model uncertainty, measurement uncertainty, class ambiguity or distribution shift.
- Do not collapse these into one unexplained confidence value.
- Test sparse, noisy, missing-band and out-of-domain records.

Conformal prediction:
- Define exchangeability assumptions and where they may fail.
- Measure empirical coverage and set size on held-out data.
- Evaluate class-conditional behavior where sample sizes permit.
- Report coverage under temporal/source shift separately.

Abstention/selective prediction:
- Predeclare the abstention rule.
- Report coverage-risk curves and error among accepted predictions.
- Evaluate by class and data-quality stratum.
- Preserve unknown, insufficient-evidence and abstained states.
- Do not select thresholds using final test labels.

## 14. OOD, scientific anomaly and novelty

These are different concepts:
- OOD detection identifies inputs that differ from the model's training distribution.
- Scientific anomaly detection identifies observations or behavior that are unusual under a defined astrophysical/statistical model.
- Novelty prioritization ranks candidates for further investigation.

Required plan:
1. Define the scientific anomaly question before selecting an algorithm.
2. Identify a suitable labelled or expert-reviewed anomaly evaluation set.
3. Establish simple statistical baselines.
4. Compare suitable unsupervised or semi-supervised methods under the same protocol.
5. Measure false-positive burden and review capacity.
6. Test sensitivity to cadence, noise, missingness and source artifacts.
7. Investigate top-ranked cases with independent observational/catalogue evidence.
8. Preserve negative and inconclusive outcomes.
9. Never describe a high score as a discovery without follow-up evidence.

A distinct anomaly method is required for WKS-08. An OOD score alone does not satisfy it.

## 15. Explainability and SHAP

SHAP output explains model behavior. It does not prove causal astrophysics.

Required checks:
- Explain the exact accepted model and feature schema.
- Preserve per-object and cohort-level provenance.
- Check additivity and numerical consistency.
- Test stability under perturbations and resampling.
- Run feature-randomization or model-sanity checks.
- Inspect correlated and redundant feature effects.
- Compare explanations across classes and source subgroups.
- Document unreliable explanations.
- Avoid causal language without a separate causal design.

## 16. Independent and transfer evaluation

Evaluate generalization at multiple levels:
- held-out physical objects;
- future observation periods;
- separate survey/catalogue sources;
- different cadence and depth regimes;
- different quality strata;
- supported versus unsupported taxonomic classes.

Report each domain separately. Do not average away severe domain-specific failure.

If labels are weak or catalogue-derived, describe the result as agreement with that reference. Independent astrophysical accuracy requires a more defensible reference, such as validated expert or spectroscopic evidence appropriate to the target class.

## 17. Statistical power and sample-size adequacy

Do not choose sample size by convention alone.

Before each evaluation:
1. Define the primary endpoint and minimum scientifically meaningful effect.
2. Estimate expected class prevalence and source-group counts.
3. Calculate uncertainty and power for the intended comparison.
4. Account for clustering by physical source and repeated observations.
5. Predefine treatment of rare classes.
6. Report wide intervals and insufficient power honestly.
7. Avoid post-hoc claims based on underpowered classes.

If the cohort cannot support a claim, narrow the claim or obtain more eligible data. Do not lower the scientific standard.

## 18. Reproducibility package

Every accepted experiment must retain:
- experiment ID and protocol version;
- Git commit and dirty-state flag;
- environment and locked dependencies;
- source URLs/DOIs, exact revisions and retrieval timestamps;
- raw file and object-manifest hashes;
- schema and taxonomy versions;
- identity and cross-match manifests;
- inclusion/exclusion and QC ledgers;
- feature manifest and feature hashes;
- split manifest and random seeds;
- model configuration and artifact hash;
- calibration/conformal/abstention configuration;
- per-object predictions and diagnostics;
- metrics and uncertainty intervals;
- failure cases;
- execution command and logs;
- reviewer decisions and limitations.

Large source data remain outside Git. Store manifests, checksums and evidence references in Git.

## 19. Phase Alpha work packages and gates

| Gate | Work package | Exit evidence | Dependency |
|---|---|---|---|
| A0 | Claim inventory and baseline lock | Claim-to-evidence matrix; verified baseline manifest; immutable references | None |
| A1 | Source qualification and rights | Pinned source manifests; rights decisions; source-role registry | A0 |
| A2 | Identity and taxonomy | Versioned label semantics; identity/match ledger; ambiguity report | A1 |
| A3 | Time, photometry and QC | Source-semantic contract; QC sensitivity report; raw-preserving tests | A1 |
| A4 | Feature validation | Feature-by-feature report; numerical fixtures; hashes | A3 |
| A5 | Cohort qualification | Approved labelled cohort, class support, exclusions and rights | A1-A4 |
| A6 | Experiment registration | Locked splits, leakage report, predeclared metrics and test policy | A5 |
| A7 | Model comparison | Reproducible model artifacts and independent class-wise results | A6 |
| A8 | Calibration and selective prediction | Calibration, uncertainty, conformal and coverage-risk reports | A7 |
| A9 | OOD/anomaly/novelty | Separate methods, evaluation datasets and false-positive analysis | A5-A6 |
| A10 | Explainability | SHAP sanity, stability and limitation report | A7 |
| A11 | Independent/generalization study | Temporal/source holdouts and independent reference evidence | A7-A10 |
| A12 | Scientific red-team and sign-off | Independent challenge report; dispositioned risks; signed claim matrix | A0-A11 |

Gates are sequential where dependencies require it. Work that does not require a labelled cohort, such as source semantics, raw QC and deterministic feature tests, can proceed while source and rights questions are resolved. Model training cannot bypass A5 and A6.

## 20. Phase Alpha exit criteria

Phase Alpha may be declared complete only if:
- All scientific claims have a clear status and evidence reference.
- The protected v0.2.0 baseline has been verified and remains unchanged.
- Every accepted source has a pinned identity, version, rights status and scientific role.
- Every label and taxonomy mapping has explicit provenance and ambiguity handling.
- Every feature used in an accepted experiment passes numerical, temporal and provenance checks.
- Every split has object-group and temporal leakage evidence.
- Model metrics include class-wise results and uncertainty intervals.
- Calibration, conformal prediction and abstention have independent evaluation.
- OOD and scientific anomaly are separate and each has its own evaluation.
- SHAP explanations pass sanity and stability checks.
- Independent evaluation supports the stated scope.
- Reproduction from recorded manifests succeeds.
- Red Team review has no unresolved critical scientific objection.
- Claims without evidence remain blocked and are not described as completed.

If a required source, rights decision or independent reference is unavailable, Phase Alpha remains open for the affected claim. A narrower defensible scope may be proposed, but it requires an explicit Project Owner decision and must not silently weaken the approved worksheet.

## 21. Phase boundary: Alpha versus Beta

Phase Alpha may require small engineering changes needed to produce scientific evidence: adapters, deterministic fixtures, provenance manifests, experiment runners and validation reports.

Phase Alpha does not authorize:
- new user-facing product features;
- redesign of accepted UI/UX;
- large-scale product architecture changes;
- production model replacement;
- release publication;
- training on unapproved or synthetic labels.

Phase Beta owns the remaining engineering work required to make scientifically accepted methods reliable, installable, secure, maintainable and complete in the product.

## 22. Immediate execution order

1. Verify the protected v0.2.0 dataset, feature schema, class order and historical cutoff. Record the production-artifact recovery as deferred under issue #282; do not reconstruct or substitute it.
2. Build a claim-to-evidence matrix from the Park worksheet and current implementation.
3. Reconcile source audit records for StarEmbed and LEAVES; do not acquire large datasets yet.
4. Define source-role registry and rights decision records.
5. Validate DR24 time/photometry semantics and raw-preserving QC.
6. Validate 42 frozen features and 56-slot DR24 features separately.
7. Approve a bounded labelled cohort only after source, rights, taxonomy and identity gates.
8. Register leakage-safe experiments before training.
9. Execute model, calibration, selective prediction, OOD, anomaly and SHAP studies only when prerequisites are satisfied.
10. Run independent red-team review and publish a complete evidence dossier.

## 23. Current decision

**Phase Alpha is OPEN. Scientific validation is not complete.**

The immediate critical path is source qualification, label provenance, source semantics, QC and feature validation. The original v0.2.0 production-artifact recovery is explicitly deferred until after Preview 6 under issue #282; it is not an Alpha acceptance prerequisite. WKS-05 requires a separately identified model trained only after an approved labelled cohort and experiment protocol exist.

No training run, scientific PASS, release, merge or product-development GO is authorized by this document.


## 24. Execution addendum — LightGBM and Preview 6 experiment engine (2026-12-04)

A separate engineering foundation is under review in PR #367:

- LightGBM is added as a second experimental model family. It does not replace XGBoost.
- The frozen v0.2.0 XGBoost trainer and 42-feature contract remain unchanged.
- The Preview 6 runner uses source-group-aware stratified folds, explicit class order, deterministic CPU settings and canonical SHA-256 checks for dataset content, feature schema, taxonomy and split assignments.
- The runner accepts only a training/model-selection cohort. Calibration and independent-test manifests remain separate and are hash-referenced.
- The training gate requires explicit cohort, rights, identity, taxonomy, split, calibration, independent-test and Project Owner approvals.
- Synthetic fixtures test software behavior only. They are not astronomical training or validation data.
- The current CI skip and warning causes are recorded in the associated think-tank review and cycle record. Two avoidable warnings have targeted, output-preserving fixes. Starlette/httpx2 and Astropy warnings remain under review.
- The user-provided hardware context is recorded. The current CPU-only policy remains in force; no GPU or hosted GPU resource has been used.

**Status:** implementation submitted for review; CI validation pending. WKS-05 remains BLOCKED. No astronomical model training is authorized until the cohort and experiment gates pass.


## 25. Execution addendum — Preview 6 uncertainty and explainability primitives (2026-12-04)

A separate engineering extension is under review in PR #367. It does not change the frozen v0.2.0 calibration, conformal, or inference paths.

### WKS-06 — Calibration

- Added a Preview 6 temperature-scaling primitive for an arbitrary declared class order.
- Calibration state records model-content, ordered feature-schema, calibration dataset, sample-ID and prediction hashes.
- The fitter requires a locked calibration split and rejects overlap with the supplied training and independent-test sample IDs.
- The artifact records raw and calibrated log loss, multiclass Brier score and top-label ECE.
- Applying the artifact checks model, feature-schema and class-order identity.

**Evidence status:** software primitive and synthetic tests submitted; no astronomical model or calibration cohort has been approved or evaluated. WKS-06 remains NOT_VERIFIED.

### WKS-07 — Abstention

- Added a Preview 6 confidence-threshold policy.
- Threshold selection uses a separately locked policy-selection cohort.
- The selection routine rejects overlap with training, calibration and independent-test sample IDs.
- The policy records the predeclared maximum risk and minimum coverage targets, observed selection-set coverage/risk, model hash, calibration artifact hash and feature-schema hash.
- Inference abstains for low confidence or invalid scientific evidence.

**Evidence status:** software primitive and synthetic tests submitted; no real-model coverage-risk curve or independent abstention evaluation exists. WKS-07 remains NOT_VERIFIED.

### WKS-09 — Explainability

- Added TreeSHAP evidence for XGBoost and LightGBM.
- The implementation hashes the serialized tree ensemble and verifies the ordered feature-schema digest.
- It checks the TreeSHAP reconstruction against raw model outputs and records the maximum absolute additivity error.
- The evidence records sample IDs, class order, feature order and a canonical evidence hash.

**Evidence status:** synthetic XGBoost and LightGBM tests submitted. No approved astronomical model has been explained. SHAP stability, class-wise interpretation and astrophysical review remain outstanding. WKS-09 remains NOT_VERIFIED.

### Remaining scientific blockers

- WKS-02: no approved rights-cleared and identity-qualified labelled cohort.
- WKS-05: no astronomical training run is authorized.
- WKS-06/07/09: code foundations only; no model-bound scientific evidence.
- WKS-08: no independently evaluated OOD detector or astrophysical anomaly method.
- WKS-10: no untouched independent astronomical test cohort or independent evaluation report.

**Decision:** these additions are engineering progress only. They do not change the Phase Alpha exit decision. Phase Alpha remains OPEN. No synthetic result may be described as astronomical performance, and no training gate may be bypassed.


## 26. Commercial data-rights audit — StarEmbed, Gaia DR4 and alternatives (2026-12-05)

A public-source rights audit is recorded in `docs/scientific/STAR_EMBED_COMMERCIAL_RIGHTS_AUDIT_2026-12-05.md`.

### StarEmbed

- The StarEmbed GitHub `LICENSE` is MIT and its README scopes that statement to code.
- The separate Hugging Face `StarEmbed/ZTF_40k` dataset card declares `license: mit`. This is a relevant uploader declaration, but it does not document the rights holder and licence chain for the embedded Catalina CSDR1 catalogue.
- The Catalina VizieR record `J/ApJS/213/9` has no visible dataset-specific licence identifier. CDS legal terms require compliance with the user licence specific to each dataset. The generic CDS statement about public-information datasets does not identify which licence applies to this record.
- The StarEmbed paper describes DR23, while the public data-preparation script points to a DR14 HATS source. The published split builder stratifies by class but does not group by physical source ID. The project audit has reported duplicate identifiers and split overlap.
- **Decision:** `commercial_use=NOT_CLEARED`; `training_approval=NOT_GRANTED`. Do not use the StarEmbed composite for commercial training or redistribution. Rights, provenance and leakage are separate blockers.

### Gaia DR4 correction

A prior prequalification note described Gaia as open/free with attribution. The official ESA licence and archive terms have now been checked directly and supersede any implication that Gaia is cleared for commercial use:

- Gaia data are distributed under **CC BY-NC 3.0 IGO**.
- ESA requires a detailed prior authorisation/licence request before any commercial use, including use that directly or indirectly generates financial gain.
- No ESA commercial authorisation is recorded.
- **Decision:** Gaia DR4 and Gaia-derived labels are not approved for commercial model training or commercial product use. Keep Gaia classifier outputs as weak labels, not independent ground truth.

### Rights-cleared auxiliary source

DESI DR1 is explicitly released under CC BY 4.0, and the official DESI documentation expressly permits commercial use with attribution and acknowledgements. Its `STAR/GALAXY/QSO` spectroscopic labels do not map directly to the project's 15 variable/transient classes. It may support a bounded source-type diagnostic; it does not replace WKS-02 approval for the primary classifier.

### ZTF public observations

IRSA states that most public datasets have no usage restrictions. DR24 also contains private-survey products. Use only the public-survey portion and preserve release and product provenance. ZTF public observations can continue to support unlabelled acquisition, QC and feature validation; they do not supply supervised labels.

**Updated Alpha disposition:** WKS-02 remains BLOCKED. WKS-05 remains BLOCKED. No training was performed. The source-rights audit does not close Phase Alpha.
