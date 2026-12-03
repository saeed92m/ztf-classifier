# Preview 6 Scientific Method and Validation Protocol

**Document status:** Protocol baseline — ready for implementation and evidence collection; not a validation result  
**Product:** ZTF Classifier / Preview 6  
**Controlling acceptance source:** Park technology-park worksheet AP-02-140503  
**Scientific baseline:** v0.2.0 (immutable)  
**Protocol revision:** 1.0  
**Applies to:** scientific data, transformations, features, models, diagnostics, evaluation, and scientific reports

## 1. Purpose and governing rules

This protocol defines how Preview 6 scientific claims must be tested and accepted. It separates:
1. software correctness;
2. data and measurement validity;
3. model-performance evidence;
4. scientific interpretation;
5. installed-product acceptance.

Passing one layer does not imply passing another. A successful CI workflow, a working GUI, a plausible prediction, or agreement with another classifier is not by itself scientific validation.

The protocol is fail-closed. A missing source, missing artifact, failed test, skipped required test, ambiguous identity, unrecorded transformation, or unverified result cannot be interpreted as a pass.

No scientific acceptance threshold may be chosen after inspecting the final test results. Numerical thresholds that are not already defined by a frozen scientific contract must be justified on development/validation data, documented before final evaluation, and approved before the holdout is opened. This protocol does not invent such thresholds.

## 2. Scope and protected baselines

### 2.1 Frozen v0.2.0 reference

The existing baseline remains immutable:
- 150 benchmark objects;
- 15 ALeRCE reference classes, 10 objects per class;
- 42 features in `final_feature_set_v0.2`;
- XGBoost baseline identity `model_baseline_v0.2_production/artifact`;
- historical cutoff MJD 59447.224132;
- artifact diagnostics schema 1.1.

ALeRCE labels are reference/weak labels. They are not independent astrophysical ground truth. Any result on this benchmark must be described as agreement with the ALeRCE reference labels.

The production artifact must be independently authenticated before anyone claims that the original model can run. A schema-1.1 smoke artifact or a new model is not a silent replacement for the frozen production artifact.

### 2.2 DR24-native path

The experimental DR24-native feature path is a separate, versioned scientific contract. Its 56-slot schema must not be renamed, reordered, truncated, padded, or coerced into the frozen 42-feature v0.2 schema.

Until an approved labelled cohort, a compatible model artifact, and the required validation evidence exist, its classification status must remain `NOT_EVALUATED`.

### 2.3 Compute boundary

Scientific processing for this Preview 6 baseline is CPU-first. GPU/NPU readings are telemetry only. They must not be represented as scientific compute acceleration. A missing telemetry value is unknown, not zero or disabled.

## 3. Evidence classes and permitted claims

Every dataset, label, result, and report must declare its evidence role.

| Evidence role | Meaning | Permitted use | Not permitted |
|---|---|---|---|
| `ground_truth` | Independently established labels with traceable provenance | Supervised training/evaluation, subject to rights and quality approval | Treating uncertain catalogue labels as universal truth |
| `reference_system` | Output from an independent classifier or service | Agreement, drift, and reference comparison | Calling its output ground truth |
| `catalog_crossmatch` | Association with an external catalogue | Identity/context evidence with match uncertainty | Treating ambiguous matches as confirmed labels |
| `source_observation` | Raw or source-native survey measurements | Ingestion, QC, feature and reproducibility tests | Supervised evaluation without valid labels |
| `synthetic_test` | Generated or constructed test input | Unit, numerical, edge-case and failure-contract tests | Performance or discovery claims |
| `internal_prediction` | Output produced by this project | Debugging and operational diagnostics | Independent validation |

A source registry entry is not evidence that the source has been acquired, approved, or evaluated. Each active dataset must have a completed source manifest and an evidence package.

## 4. Dataset qualification and provenance

No model training or independent performance claim may begin until the dataset owner has approved the cohort.

For each source, record:
- publisher, canonical URL/DOI, exact release and immutable revision;
- retrieval time in UTC, retrieval method, query/parameters and source response;
- file names, sizes, SHA-256 hashes and archive/member hashes where applicable;
- licence, attribution, redistribution restrictions and training-use decision;
- schema version, field definitions, units, time system and null semantics;
- object identifiers and identifier namespace;
- label taxonomy/version, label source, label confidence and adjudication policy;
- exclusions, duplicates, unmatched and ambiguous records;
- original publisher split and any project-derived split;
- preprocessing code revision and environment lock hash.

Preserve original source files unchanged. Store derived tables separately. Do not place bulk survey data or restricted data in Git.

### 4.1 Identity and duplicate controls

The statistical unit for classification is the astronomical object, not an individual light-curve row. All observations and derived records for one object must remain in one split. Preserve source-native identifiers. A cross-match must record coordinate epoch, frame, angular tolerance, candidate multiplicity, separation and match decision. Ambiguous associations remain ambiguous; do not force a nearest-neighbour match.

### 4.2 Label qualification

A label is eligible only when its provenance, taxonomy, object association, confidence/uncertainty and rights are known. Conflicting labels must be retained and adjudicated by a documented rule or excluded with a reason. Weak labels may support a separately named weak-supervision experiment, but cannot satisfy an independent-ground-truth gate.

Training and evaluation eligibility are separate decisions. A dataset may be useful for exploratory analysis but not approved for training or final evaluation.

## 5. Ingestion, time and photometric semantics

Every source adapter must preserve source-native fields and record every transformation. Never silently rename a time field or infer a different time system.

For each observation, preserve or derive with explicit provenance:
- source object and observation identifiers;
- time value, time scale/system, reference and conversion implementation;
- filter/band and instrument/camera/field identifiers where supplied;
- flux or magnitude, uncertainty, units and calibration convention;
- quality flags and the exact inclusion policy;
- null, NaN, infinity and sentinel-value treatment.

A time conversion must identify input/output time systems, algorithm/library and version, precision, and reference convention. A photometric transformation must record its equation, coefficients, units, assumptions, and source. If a colour term or calibration correction is not applied, report that fact; do not imply corrected photometry.

DR24 HATS and Zubercal are distinct data products. Their identifiers, time semantics, calibration and coverage must not be treated as interchangeable. The primary source for a given experiment must be named in its manifest.

## 6. Quality control and preprocessing

QC policies must be named, versioned, configurable only through explicit parameters, and reproducible. Each run must report:
- input and output observation counts;
- rejected counts by reason and policy;
- duplicate and conflicting-observation counts;
- missing/invalid values by field;
- per-band coverage and cadence summaries;
- saturation, flag and uncertainty distributions where available;
- objects excluded and exact reasons.

Keep raw, QC-filtered and normalized observations as separate layers. Do not overwrite source data. The strict and permissive QC policies must not be mixed in one experiment without a declared policy comparison.

QC validation must include real source examples and controlled edge cases: empty input, one observation, sparse cadence, missing band, invalid uncertainty, non-finite values, duplicate timestamps, duplicate rows, malformed identifiers, out-of-range values and source/API errors.

QC thresholds must come from source documentation, a validated instrument policy, or a pre-registered experiment. A threshold selected only because it improves model scores is not acceptable.

## 7. Feature engineering contract

Every feature must have a versioned definition with:
- name and stable position;
- physical/statistical meaning;
- formula and implementation;
- units and expected range;
- required input fields and minimum data conditions;
- missing-value and numerical-stability behavior;
- time/band assumptions;
- provenance and code version.

Feature tests have four distinct layers:
1. deterministic unit tests against hand-computed numerical examples;
2. invariance tests where physically/statistically justified (for example, row-order invariance);
3. edge-case tests for sparse, malformed and non-finite input;
4. source-backed tests on pinned real observations.

Synthetic tests prove implementation behavior only. They do not establish that a feature is useful, unbiased, or scientifically valid on the ZTF population.

For every real-data feature run, retain input hash, output hash, feature schema ID, feature order hash, backend/version, parameters, object ID and QC policy. Report feature missingness, coverage and distributions by class/source/time where labels permit.

## 8. Experimental design and leakage prevention

Before training, create a signed-off experiment specification. It must state the scientific question, population, inclusion/exclusion criteria, evidence roles, features, target taxonomy, model candidates, split strategy, metrics, tuning budget, random seeds, acceptance criteria and planned analyses.

### 8.1 Split hierarchy

- Group by astronomical object before splitting. No object or duplicate observation may cross partitions.
- Where multiple catalogues or source releases overlap, detect object-level overlap before training and evaluation.
- Use a development/training partition for fitting, a validation partition for model and threshold selection, and a final holdout that remains untouched until the protocol is frozen.
- For temporal claims, use chronological cutoffs. Features must use only observations available at or before the declared prediction time. Later observations and labels must not leak into historical features.
- For generalization claims, add source-, field-, season- or survey-group holdouts as appropriate. State exactly which population the split represents.

A random row split is not an acceptable substitute for object-level isolation. Stratification does not override group isolation. If sample size prevents a defensible split, report the limitation and do not claim independent generalization.

### 8.2 Leakage audit

The audit must test:
- object and observation overlap;
- duplicate and near-duplicate records;
- target-derived or post-outcome features;
- future-time information;
- preprocessing fitted on holdout data;
- feature selection or tuning on final test outcomes;
- shared source files or derived artifacts across partitions;
- model checkpoint contamination.

Store the split manifest, group IDs, exclusions, seed, code revision and hash. A leakage failure blocks the affected metric and any downstream claim.

## 9. Model development and comparison

XGBoost and LightGBM are candidate model families, not assumed winners. Compare them on the same approved cohort, feature contract, split manifests and evaluation code. Record package versions, CPU settings, random seeds, hyperparameters, early-stopping rules and training logs.

Report:
- per-class precision, recall and F1;
- macro-F1 and balanced accuracy;
- confusion matrix and support counts;
- accuracy and weighted metrics as secondary context;
- confidence intervals or fold/repeat dispersion;
- class-wise error analysis and failure examples;
- training/inference time and resource use when relevant.

Do not compare scores produced by different populations, label roles, splits or preprocessing as if they were a controlled model comparison. A model must be compared with appropriate baselines, including simple or class-prior baselines. Model selection must use validation data only. The final holdout is evaluated once under the frozen protocol.

A high aggregate score cannot conceal a class with unacceptable performance. Acceptance requires review of per-class behavior and the intended use population. Thresholds must be set before final evaluation and justified by scientific use, not selected to make the result pass.

## 10. Probability calibration and uncertainty

Calibration, uncertainty, conformal prediction, OOD detection and scientific anomaly detection are different outputs. They must have separate names, methods, artifacts and validation reports.

### 10.1 Calibration

Fit calibration only on data separate from model fitting. Do not calibrate on the final holdout. Record method, parameters, calibration sample size, class support and data source. Report reliability diagrams, Brier score, log loss where appropriate, and class-wise calibration diagnostics. Compare calibrated and uncalibrated probabilities. Small-sample limitations and unsupported classes must be explicit.

### 10.2 Uncertainty

State the uncertainty method and what it measures. Distinguish model uncertainty, data/measurement uncertainty, class ambiguity and distribution shift. A confidence score is not automatically a calibrated probability. Report uncertainty behavior on correct, incorrect, sparse and shifted examples.

### 10.3 Conformal prediction

If conformal prediction is used, predeclare the nonconformity score, calibration partition, exchangeability assumptions, target miscoverage level, class-conditional or marginal guarantee, and handling of small classes. Report empirical coverage and prediction-set size on an untouched evaluation set. State that distribution shift can invalidate nominal coverage. Do not describe conformal sets as calibrated class probabilities.

## 11. Abstention and selective prediction

Abstention must be a distinct, operational decision. Specify the rule, inputs, thresholds, and reason codes. A rejected prediction must not be silently replaced with a forced class.

Evaluate:
- coverage (fraction receiving a prediction);
- selective risk/error at each coverage level;
- risk–coverage curve and area summary where appropriate;
- per-class coverage and error;
- rejection rates by data quality, uncertainty and shift;
- false acceptance of unreliable predictions;
- behavior at boundary and missing-data cases.

Choose operating points on validation data and freeze them before final evaluation. Report the trade-off; do not optimize only for low error while hiding low coverage.

## 12. OOD detection and scientific anomaly detection

OOD detection asks whether an input differs from the model's training distribution. Scientific anomaly detection asks whether an observation or object is unusual under a defined astrophysical or statistical model. These are not equivalent.

Each method must state:
- target anomaly/OOD definition and intended population;
- algorithm, score direction, fit data and version;
- features and normalization;
- reference distribution and contamination assumptions;
- threshold selection method;
- known failure modes and expected false positives.

Evaluate with labelled or independently adjudicated positive and negative cases where possible. Include injected/constructed edge cases only as software tests, and label them synthetic. Report precision/recall, false-positive rate, detection rate, ranking metrics and uncertainty as supported by the test design. Include sparse, noisy, artefact-contaminated and shifted cases.

An anomaly score alone is not evidence of a rare astrophysical discovery. Candidate review must include source data, QC, context, cross-match ambiguity and human scientific assessment. OOD scores must never be relabelled as astrophysical anomaly scores.

## 13. Explainability and SHAP

SHAP explanations must be tied to an exact model artifact, feature schema, background dataset, explainer version and prediction. Record whether the explanation is local or global and whether the method is approximate.

Validate:
- additivity/numerical consistency where applicable;
- feature-name/order alignment;
- repeatability under fixed inputs and settings;
- stability across resamples or reasonable background choices;
- sensitivity to correlated/redundant features;
- consistency between displayed and exported explanations.

SHAP describes model behavior. It does not prove causal influence, physical mechanism or scientific truth. Explanations from an unvalidated model must be marked exploratory.

## 14. Independent and temporal evaluation

Independent evaluation requires a cohort that was not used for training, feature selection, hyperparameter tuning, calibration or threshold selection. It must have its own source manifest and label provenance.

Report population, source release, time coverage, class support, missingness, selection effects, overlap exclusions and all metrics from Sections 9–13 that apply.

Temporal evaluation must specify the cutoff, observation window, label availability time and feature availability time. The frozen historical cutoff for v0.2.0 remains MJD 59447.224132. Do not silently move it. Live monitoring is a separate stream and must not rewrite historical reference results.

If an independent labelled cohort is unavailable, independent generalization is NOT VERIFIED. A reference classifier, internal split, synthetic data or source metadata probe cannot substitute for it.

## 15. Reproducibility and evidence package

Every scientific run must produce a machine-readable manifest and human-readable report. Minimum manifest fields:
- run ID and UTC creation time;
- repository URL, full commit SHA and dirty-state indicator;
- environment/lockfile hash, Python and dependency versions;
- source IDs, release/revision, query and retrieval timestamp;
- source file/object hashes and schema;
- label taxonomy, evidence role and licence decision;
- object-level inclusion/exclusion list and split manifest;
- QC and preprocessing policy versions/parameters;
- feature schema, backend, order and input/output hashes;
- model family, model artifact hash and hyperparameters;
- calibration, uncertainty, abstention and anomaly method versions;
- random seeds and deterministic settings;
- per-object outputs and aggregate metrics;
- report and export hashes;
- warnings, failures, skipped checks and limitations.

A run is reproducible only if an independent operator can reconstruct the same inputs and obtain outputs within declared numerical tolerances. Exact byte equality is required for immutable source files and manifests; numerical tolerances must be defined per calculation and justified. Never omit failed or skipped tests from the report.

## 16. Software and installed-product validation

Scientific validation must be demonstrated through the actual installed Preview 6 product, not only notebooks, scripts or unit-test fixtures.

The end-to-end test must:
1. install the exact candidate on a clean supported Windows environment;
2. verify installer hash and dependency manifest;
3. launch the application and confirm the frozen Preview 5.5 UI/UX;
4. acquire a pinned, bounded source sample;
5. validate source schema and provenance;
6. execute QC and feature extraction;
7. run only a model that has passed artifact and dataset gates;
8. display calibrated/uncertainty/abstention/anomaly/explanation outputs only when each is validated;
9. persist the run and retrieve it;
10. repeat the same analysis through API and batch where claimed;
11. export the report and machine-readable results;
12. verify hashes, provenance, error handling and resource limits.

Unavailable capabilities must be visibly marked unavailable or NOT_EVALUATED. No fabricated prediction, confidence, anomaly score or SHAP output is permitted.

The product acceptance record must bind all evidence to the exact source commit, build, installer and runtime. Hosted CI success is not a substitute for clean target-machine acceptance. Cross-platform support must not be claimed until each target platform has its own install and runtime evidence.

## 17. Acceptance gates and stop conditions

The gates are sequential. A downstream gate cannot pass while a required upstream gate is blocked.

| Gate | Required evidence | Stop condition |
|---|---|---|
| G0 — Protocol | Approved experiment specification and frozen acceptance criteria | Unspecified population, target, metric or threshold |
| G1 — Source | Pinned source, hashes, schema, rights and provenance | Missing source bytes, unclear rights or mutable revision |
| G2 — Labels | Approved labels, taxonomy, identity and ambiguity handling | Weak/reference labels represented as ground truth |
| G3 — Data integrity | Object-level identity, duplicate and split audit | Leakage or unresolved identity collisions |
| G4 — QC/preprocessing | Versioned policies and source-backed tests | Untracked transformation or unsupported QC threshold |
| G5 — Features | Versioned definitions, deterministic output and real-source tests | Schema mismatch, leakage or irreproducible features |
| G6 — Model | Same-cohort controlled comparison and saved artifact | No approved cohort or no reproducible model artifact |
| G7 — Probability/uncertainty | Held-out calibration and uncertainty evidence | Calibration leakage or unsupported probability claim |
| G8 — Abstention | Frozen rule and risk–coverage evidence | Threshold chosen on final holdout or forced predictions |
| G9 — Anomaly/OOD | Separate definitions and independent tests | OOD presented as astrophysical anomaly |
| G10 — Explainability | Artifact-bound SHAP and stability evidence | Feature-order mismatch or causal overclaim |
| G11 — Independent evaluation | Untouched external/group/temporal evaluation | Only internal, synthetic or reference-label evidence |
| G12 — Reproducibility | Complete manifests and repeat execution | Missing hashes, lineage or material run differences |
| G13 — Installed product | Exact-build end-to-end GUI/API/batch/report evidence | Capability exists only outside installed product |
| G14 — Scientific release review | All required gates, limitations and owner review | Any mandatory gate blocked, skipped or NOT_VERIFIED |

A skipped mandatory job is not a pass. A test fixture is not a source-backed result. A successful workflow is not a scientific conclusion. A green gate must be supported by retained artifacts, not a status string alone.

## 18. Current Preview 6 disposition

This protocol is a method definition. It does not claim that the tests have passed.

Based on the latest inspected repository documentation:
- The frozen v0.2.0 benchmark contract exists, but its ALeRCE labels remain reference/weak labels.
- The DR24 metadata probe has no class labels and cannot train or independently evaluate a classifier.
- No labelled cohort is currently approved for Preview 6 model training.
- The DR24-native feature path is experimental and separate from the frozen 42-feature baseline.
- Model calibration, uncertainty, abstention, independent anomaly validation, SHAP and independent generalization are not yet evidenced for the DR24 product path.
- The original v0.2.0 production artifact still requires independent authentication before a claim of production inference availability.
- The installed Windows application and its scientific end-to-end workflow require exact-candidate acceptance evidence.

These are blockers, not protocol exceptions. They must remain visible until evidence closes them.

## 19. Change control

Changes to the protocol, feature schema, data eligibility, labels, split definitions, model identity, thresholds or acceptance criteria require:
- a written scientific rationale;
- impact analysis against prior results;
- a new version or experiment ID;
- regression tests where applicable;
- preserved prior artifacts and reports;
- explicit approval before final-holdout evaluation.

Never rewrite historical results to match a new method. Never alter the frozen v0.2.0 baseline in place.

## 20. Final scientific statement rule

The project may claim only the strongest level actually supported by evidence:
- **Implemented:** code exists.
- **Engineering-tested:** software tests pass.
- **Source-tested:** pinned real-source inputs were processed and verified.
- **Scientifically evaluated:** a pre-registered evaluation completed on eligible data.
- **Independently validated:** untouched external/group/temporal evidence supports the stated population claim.
- **Product-accepted:** the exact installed build demonstrates the capability end to end.

Every report and demonstration must state the level reached, the evidence references, the population, limitations and unresolved blockers.
