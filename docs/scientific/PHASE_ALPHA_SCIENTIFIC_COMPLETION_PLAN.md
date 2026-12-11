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
- Do not promote an experiment to an accepted cohort or production model until cohort, source terms, taxonomy, source identity, quality policy and split evidence pass. Under the Project Owner's 2026-12-05 addendum, non-commercial exploratory runs may proceed on public/free sources when published terms support that use; record unresolved lineage and rights risks.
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
- Public/free data may be used for non-commercial research without a separate affirmative permission artifact for each source when published terms support the intended use. Record the actual terms, attribution, source revision and restrictions. The Project Owner decides ambiguous or restricted uses, commercial use, redistribution and scope changes. Technical reviewers cannot grant rights.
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
| A12 | Internal scientific red-team and owner disposition | Internal 16-role challenge report; dispositioned risks; owner decision; signed claim matrix | A0-A11 |

Gates are sequential where dependencies require it. Work that does not require a labelled cohort, such as source semantics, raw QC and deterministic feature tests, can proceed while source and rights questions are resolved. Owner-authorized non-commercial exploratory runs may proceed under the public-source policy, but they do not pass A5/A6 or qualify a production cohort. Accepted training and production claims still require source terms, taxonomy, identity, quality and split evidence.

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
4. Define source-role registry and record published terms, attribution, source revisions and any unresolved upstream rights/lineage. Do not require a separate affirmative permission artifact by default for public/free sources used for non-commercial research.
5. Validate DR24 time/photometry semantics and raw-preserving QC.
6. Validate 42 frozen features and 56-slot DR24 features separately.
7. Approve a bounded labelled cohort only after source terms, taxonomy, identity, quality and split gates. Keep owner-authorized exploratory experiments separate from cohort approval.
8. Register leakage-safe experiments before training.
9. Execute model, calibration, selective prediction, OOD, anomaly and SHAP studies only when prerequisites are satisfied.
10. Run independent red-team review and publish a complete evidence dossier.

## 23. Current decision

See the [2026-12-05 multidisciplinary decision review](PHASE_ALPHA_THINK_TANK_DECISION_REVIEW_2026-12-05.md) for the updated source portfolio, identity/cross-match protocol, source-backed workflow evidence, and execution plan. The review does not change any scientific gate to PASS.

**Phase Alpha is OPEN. Scientific validation is not complete.**

The immediate critical path is source qualification, label provenance, source semantics, QC and feature validation. The original v0.2.0 production-artifact recovery is explicitly deferred until after Preview 6 under issue #282; it is not an Alpha acceptance prerequisite. WKS-05 requires a separately identified model trained only after an approved labelled cohort and experiment protocol exist.

This plan does not declare a scientific PASS, production acceptance, release, merge or product-development GO. The Project Owner's 2026-12-05 addendum authorizes non-commercial exploratory research runs on public/free sources when published terms support the intended use. Such runs remain experimental until the Alpha exit criteria pass.

## Owner Mission Addendum — A2 Astronomical Object Identity Architecture (2026-12-06)

The 2026-12-06 Owner Mission Order expands A2 beyond the earlier narrow WKS-02 positional-association task. The complete scientific identity architecture is an Alpha deliverable. This supersedes older wording that deferred the full identity lifecycle until after Preview 6. It does not authorize Beta UI/product implementation.

### Required domain separation
The data model and APIs must distinguish:
1. **Physical astronomical source** — a hypothesized astrophysical entity with a stable internal identifier only when evidence supports the association.
2. **Catalog record** — a release-specific record in a named catalogue.
3. **Survey identifier** — a namespaced identifier such as ZTF OID, Gaia source_id, ASAS-SN identifier or SDSS objID.
4. **Detection** — a survey pipeline detection or alert instance.
5. **Observation** — a specific exposure/photometric or spectroscopic measurement.
6. **Transient event** — an event hypothesis with its own temporal and classification lineage.

An OID, catalogue ID, coordinate pair or nearest positional match is not, by itself, proof of physical identity.

### Required identity contract
- Stable internal `object_id` is separate from all external identifiers.
- Preserve namespaced identifiers, source release, source epoch, coordinates, uncertainties, proper motion, retrieval provenance and original values.
- Represent candidate associations with method, separation, epoch propagation, uncertainty model, candidate rank, multiplicity and ambiguity.
- Preserve `CONFIRMED`, `PROBABLE`, `AMBIGUOUS`, `UNMATCHED`, `REJECTED` and `SUPERSEDED` states; do not force a match.
- Support one-to-many and many-to-one relationships. Do not collapse multiple ZTF OIDs across filter/field/quadrant without a validated association.
- Keep an append-only association decision history. Any future merge/split must be auditable and reversible.
- Human adjudication must retain reviewer, evidence, decision time and rationale; human consensus is not automatically ground truth.
- Hashes establish byte-level integrity, not astrophysical identity correctness.

### Minimum Alpha validation
- Deterministic fixtures for exact ID, namespaced ID, duplicate ingestion, one-to-many, many-to-one, crowded fields, high proper motion, missing proper motion, epoch mismatch, uncertainty overlap, ambiguous and unmatched cases.
- Validate astrometric propagation with uncertainty handling; do not rely on fixed-radius nearest-neighbour matching as the sole rule.
- Measure precision, recall and ambiguity rates on a manually adjudicated sample whose reference labels are independent of the matching inputs.
- Link every accepted identity group to the exact source records and observations used in dataset splits.
- No identity association may enter the accepted training cohort until the identity ledger and its validation evidence pass.

### Current evidence and status
- Gaia DR4 pilot: 123/129 DR24 OID rows have a unique positional candidate within 1 arcsec of a propagated Gaia candidate; six remain ambiguous. All rows retain `physical_identity_confirmed=false`.
- ALeRCE/DR24 pilot: all 100 sample rows have candidates within 10 arcsec, but 85 have multiple OIDs within 1 arcsec and 80 have multiple filter codes.
- Therefore A2 remains PARTIAL. The full identity contract and independent validation are not complete.
- Existing issue [#249](https://github.com/saeed92m/ztf-classifier/issues/249) must be updated to reflect this newer Owner scope. Preserve the earlier narrow WKS-02 decision as historical.
