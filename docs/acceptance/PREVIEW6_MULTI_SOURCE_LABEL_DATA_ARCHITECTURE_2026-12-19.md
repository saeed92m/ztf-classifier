# Preview 6 — Multi-Source Label Data Architecture

- Document ID: ZTF-P6-LABEL-ARCH-001
- Version: 0.1.0 (design proposal)
- Status: **PROPOSED — NOT IMPLEMENTED; NO DATASET APPROVED**
- Scope: Park worksheet AP-02-140503, primarily WKS-02; dependencies WKS-05, WKS-06, WKS-07, WKS-09 and WKS-10
- Protected baseline: v0.2.0 and Preview 5
- Owner direction: multi-source labels; frozen 15-class v0.2 taxonomy remains the compatibility reference

## 1. Purpose and acceptance boundary

Define a reproducible way to qualify, combine, preserve and use public astronomical class annotations from more than one source. The architecture must not pretend that all catalogues describe the same population, use the same class definitions, or provide independent truth.

This is a design proposal. It does not approve any source, grant data rights, create a training cohort, authorize model training, accept a WKS claim, or change the scientific baseline.

WKS-02 requires a pinned, rights-reviewed, source-traceable labelled dataset and its object-level identity, taxonomy, exclusions and split evidence. A public URL, a label column, a successful download, or a model prediction is not sufficient.

## 2. Decisions

1. Use one label evidence registry, not one flattened label column. Preserve every source assertion as an immutable record.
2. Use multiple sources where they add compatible evidence. Do not concatenate datasets blindly.
3. Keep source roles distinct: observation source, curated catalogue, literature/spectroscopic reference, citizen-science annotation, broker/model prediction and project adjudication are different evidence types.
4. Preserve the frozen 15-class taxonomy for baseline compatibility. External labels map only through a versioned, reviewed crosswalk.
5. Do not infer labels from light-curve features, identifiers, coordinates, model agreement or predictions.
6. Keep disagreements. A conflict is a first-class state, not a row to drop or resolve by majority vote.
7. Split by physical-object group, not alert, epoch, band, catalogue row or light-curve file.
8. Apply the Project Owner's Preview 6 rights decision: public/free datasets may be used for non-commercial research when their published terms permit that use. Record the exact terms and attribution. Do not invent a separate permission requirement where the published terms do not require one. Commercial use and redistribution remain separate rights questions.
9. Do not train until source, rights, taxonomy, identity and split gates pass.
10. CPVS reconstruction and the 11,602-object discrepancy are outside Preview 6. This architecture must not depend on that work.

## 3. Evidence tiers

Tiers describe evidence strength for a specific claim. They are not universal rankings of catalogues.

- **Gold candidate:** object-specific evidence with a defensible independent basis, such as a published spectrum or specialist-confirmed classification with traceable provenance. A source is not Gold merely because it is curated.
- **Silver candidate:** reputable, versioned scientific catalogue with documented selection and classification methods, but labels may be catalogue-derived, heterogeneous or incomplete.
- **Weak/reference:** broker outputs, automated classifications, model predictions or labels whose independence from the target model is not established.
- **Control/unknown:** negative examples whose construction does not prove a true negative. Keep the construction method explicit.

Each source may have multiple roles, but every role must be explicit per dataset version and experiment.

## 4. Initial source portfolio

These entries distinguish active Preview 6 work from deferred portfolio candidates. A source may appear in the architecture without being approved for acquisition or active qualification. The controlling scope reset in PR #338 keeps BTS/TNS, StarEmbed and unrelated catalogue sweeps outside active Preview 6 work. The later multi-source architecture approval does not silently reverse those source-specific exclusions.

| Source | Candidate role | Useful coverage | Current limitation and required gate |
|---|---|---|---|
| ZTF DR24 / IRSA | Native observations; no labels | Project target light curves, native identifiers and photometry | Current project metadata probe has no label column. Keep raw DR24 separate from external catalogue light curves. |
| SCoPe / ZTF Source Classification Project | Active qualification candidate; not approved | Pinned file audit: 170,632 rows, 247 columns, 53 label fields, 80,074 unique `obj_id` groups and 170,632 unique `ztf_id` rows. Labels are multi-label and constant within `obj_id`. | Exact file MD5 and SHA-256 verified. Paper-reported 85,136 sources differ from 80,074 `obj_id` groups; reconcile. No per-assertion provenance or split-membership field. Public training code splits rows without `obj_id` grouping; expected 23,525 groups (29.38%) cross partitions under 81/9/10. Do not use publisher split for independent evaluation. AllWISE IDs are many-to-one and not valid automatic group keys. Keep `cohort_eligible=false`. See `SCOPE_SOURCE_QUALIFICATION_2026-12-19.md` §11–12. |
| LEAVES DR1 | Cross-survey variable-star candidate | Nine variable-star subclasses; ASAS-SN, Gaia DR3 and ZTF DR2 components; NADC record displays CC BY 4.0 | Existing project audit found 81 ASASSN-V cross-band label conflicts, 409 unparseable ASASSN-V designations, a 30-row discrepancy between the NADC stated total and audited CSV, and Gaia-derived records with separate CC BY-NC 3.0 IGO concerns. Rehash the exact current official download. The light curves are transformed and are not raw DR24. |
| StarEmbed ZTF_40k | **DEFERRED — outside active Preview 6 scope** | Periodic-variable benchmark candidate; prior pinned snapshot audit exists | PR #338 records the Project Owner's scope reset excluding StarEmbed from active Preview 6 work. Do not acquire, extend or admit it unless the owner explicitly reopens this source. Historical duplicate/split and DR14/DR23 lineage findings remain unresolved. |
| Gaia DR3 variability tables | LEAVES component-rights reference only; no separate acquisition | 24 published variability classes, classifier scores and class definitions | Review only the Gaia-derived LEAVES component under this active plan. Gaia@AIP records display CC BY-NC 3.0 IGO for relevant products. Classifier scores are not independent spectroscopic truth. |
| OGLE OCVS | **DEFERRED — portfolio inventory only** | Potential class-specific external validation source | No active acquisition or qualification is authorized in the current Preview 6 source plan. Reopen only through an explicit scope decision; verify release, identifiers, selection and rights before use. |
| ASAS-SN Variable Stars Database / VSX-derived catalogues | LEAVES component provenance only; no separate acquisition | Existing ASAS-SN component used by LEAVES | Continue the existing LEAVES audit. Do not launch a separate ASAS-SN catalogue sweep under this plan. Preserve source-specific label methods and rights. |
| Transient Name Server (TNS) public objects | **DEFERRED — explicitly outside active Preview 6 scope** | Potential transient reference source | PR #338 records the Project Owner's scope reset excluding TNS. Do not acquire or qualify TNS records for this Preview 6 plan without a new explicit owner decision. |
| ALeRCE | Weak/reference system | Existing v0.2 reference labels and live broker outputs | Keep as reference/weak labels. Not independent astrophysical ground truth; public query access does not establish a reusable bulk-export licence. |
| BTS spectroscopic classification sample (including Zenodo 21628415 candidate) | **DEFERRED — explicitly outside active Preview 6 scope** | Potential transient reference source | PR #338 records the Project Owner's scope reset excluding BTS. Do not acquire, qualify or substitute this source in active Preview 6 work without a new explicit owner decision. Historical rights and label-lineage concerns remain unresolved. |
| BTSbot and other broker/model outputs | **DEFERRED — portfolio inventory only** | Potential weak-reference or prioritization signals | Not part of active Preview 6 source acquisition. In any future scope, a broker score is not a class label or independent truth. |

### 4.1 Active Preview 6 source work and deferred inventory

Active WKS-02 source work is limited to:

- **LEAVES DR1:** the only conditional labelled-source candidate previously approved for active WKS-02 investigation; continue the existing audit in PR #338 rather than duplicate it. Keep conflicting labels and unresolved Gaia component rights excluded.
- **SCoPe:** a newly reviewed ZTF-specific candidate. Its exact file is now downloaded and hash-verified. The file-level audit found 80,074 `obj_id` groups, 53 multi-label fields, no per-assertion provenance and a publisher row-level split that is not group-safe. Keep it outside the approved cohort until the source-count discrepancy, label crosswalk, rights and project-owned group split are resolved.
- **ALeRCE:** retain the existing frozen archive audit in PR #388 as Weak/Reference only. It is not independent astrophysical ground truth.
- **ZTF DR24:** observation source only; it does not supply labels by itself.
- **ASAS-SN and Gaia:** retain only as upstream component provenance for the existing LEAVES audit. Do not start separate catalogue sweeps under this plan.

StarEmbed, OGLE, TNS, BTS, BTSbot and unrelated catalogue sweeps remain deferred or outside active Preview 6 scope. Their presence in this inventory is not acquisition approval. A source-specific scope reset is required before work resumes.

### 4.2 Source qualification states

Use separate scientific and legal status fields. Valid qualification states are:

- DISCOVERED
- METADATA_REVIEWED
- CONTENT_AUDITED
- RIGHTS_PENDING
- RIGHTS_APPROVED_RESEARCH
- RIGHTS_APPROVED_COMMERCIAL
- SCIENTIFICALLY_QUALIFIED
- COHORT_ELIGIBLE
- REJECTED
- DEFERRED

A source can be scientifically useful but not legally eligible for commercial use. UNKNOWN means not approved for that use.

### 4.3 Active review priority

1. Complete the existing LEAVES source and label audit in PR #338; do not repeat its verified download or bounded DR24 candidate search.
2. Reconcile the SCoPe paper/file source-count difference, label-score semantics and external-ID collisions. Build a reviewed source-to-project crosswalk and a project-owned group-safe split. Do not use the publisher split for independent evaluation.
3. Reconcile the existing ALeRCE audit in PR #388; keep it Weak/Reference only.
4. Review Gaia and ASAS-SN rights only where they are components of LEAVES; do not launch separate bulk catalogue sweeps.
5. Keep StarEmbed, OGLE, TNS, BTS and BTSbot deferred unless the Project Owner explicitly changes scope.

Use metadata and bounded samples before large downloads. Any large acquisition requires a documented size, bandwidth, retry and storage budget.


### 4.4 SCoPe exact-file audit update — 2026-12-20

The exact Zenodo 20057104 v1.1.2 file was downloaded in a bounded workflow. The publisher MD5 was verified and SHA-256 was calculated. The raw Parquet file was removed before artifact upload and was not committed to Git.

- File: 436,156,804 bytes; 170,632 rows; 247 columns; 53 numeric label fields.
- IDs: 170,632 unique \`ztf_id\` values and 80,074 unique \`obj_id\` groups. The paper reports 85,136 source objects. Reconcile the 5,062-count difference before approval.
- Multiplicity: 61,445 \`obj_id\` groups have multiple light-curve rows; maximum 12. All 53 label values are constant within each \`obj_id\` group.
- Multi-label structure: 79,925 groups have at least one score greater than 0.5; 56,682 have multiple scores greater than 0.5; 149 have none.
- Label semantics: \`variable\` and \`non-variable\` are not exact complements for 237 groups. Preserve original values and do not assume calibrated probabilities.
- Provenance: no per-assertion provenance field and no published split-membership field were found.
- External IDs: AllWISE has 4,958 shared IDs across 16,133 \`obj_id\` groups, with a maximum of 124 groups per ID. Do not use AllWISE for automatic physical-source grouping. Gaia EDR3 and PS1 collisions are candidate links only.
- Split: the reviewed public SCoPe code uses row-index \`train_test_split\` operations without \`obj_id\` grouping. The expected number of \`obj_id\` groups spanning partitions is 23,525.439 (29.38% of all groups) under 81/9/10 row allocation. This is an expectation, not observed membership.

**Decision:** SCoPe is a supplementary weak-label candidate, not independent truth. Its publisher split is not eligible for independent evaluation. \`cohort_eligible=false\` remains in the source registry.

## 5. Frozen target taxonomy

The v0.2 compatibility taxonomy is:

1. SNIa
2. SNIbc
3. SNII
4. SLSN
5. QSO
6. AGN
7. Blazar
8. CV/Nova
9. YSO
10. LPV
11. E
12. DSCT
13. RRL
14. CEP
15. Periodic-Other

This list is frozen for baseline compatibility. It is not a claim that every external source can support all 15 classes.

### 5.1 Mapping rules

- Store the original label exactly as published, with source taxonomy version and definition.
- Map only when the scientific meaning is sufficiently compatible.
- Use hierarchical mapping where a source label is broader or narrower than the project class.
- Each mapping is EXACT, BROADER_THAN_TARGET, NARROWER_THAN_TARGET, AMBIGUOUS, INCOMPATIBLE or UNMAPPED.
- Do not map all eclipsing subclasses to E unless the target definition supports that aggregation.
- Do not map generic SN to SNIa, SNIbc, SNII or SLSN without subtype evidence.
- Do not equate QSO, AGN and Blazar automatically.
- Preserve RRab/RRc/RRd subtype detail even if the current baseline target is RRL.
- Do not use Periodic-Other as a catch-all for unknown or conflicting labels.
- An unmapped source class remains available for source-specific evaluation or future taxonomy work; do not force it into the current model.

The crosswalk requires review by the relevant astrophysics role and benchmark/validation role. The project owner approves any change to the frozen taxonomy. No taxonomy change is part of this proposal.

## 6. Canonical data model

Use append-only source assertions and derived, versioned views.

### 6.1 Source dataset record

Required fields:

- source_dataset_id, publisher, catalogue_name, release, revision, DOI, source_url
- retrieved_at_utc, retrieval_method, query_or_download_manifest
- file_name, file_size_bytes, sha256, media_type, schema_version
- licence_expression, licence_url, rights_scope
- upstream_components, attribution_text, redistribution_allowed, commercial_use_allowed
- scientific_role, source_quality_tier, qualification_status, review_record_id

### 6.2 Raw label assertion

One row per source assertion; never overwrite it.

- assertion_id, source_dataset_id, source_record_id
- source_object_id, source_object_id_type
- original_label, original_label_hierarchy, source_taxonomy_version
- label_method: SPECTROSCOPIC, EXPERT_CURATED, LITERATURE, CITIZEN_SCIENCE, AUTOMATED_CATALOGUE, BROKER_PREDICTION, MODEL_PREDICTION or UNKNOWN
- label_reference (paper/report/spectrum/record)
- reported_probability_or_quality (nullable; never reinterpret as calibrated project probability)
- classification_date, known_selection_criteria, rights_scope, raw_record_sha256

### 6.3 Object identity and association

Keep catalogue identifiers separate from physical-object identity and ZTF observation identifiers.

- identity_group_id: project grouping key, not a source identifier
- source_dataset_id, source_object_id, source_object_id_type, ztf_oid (nullable)
- ra, dec, coordinate_frame, coordinate_epoch
- astrometric_uncertainty, proper_motion, epoch_propagation_method
- match_method, match_radius, separation_arcsec, match_score
- association_status: CONFIRMED, PROBABLE, AMBIGUOUS, UNMATCHED or REJECTED
- candidate_match_count, reviewer, review_reference

Do not join by string similarity or coordinate proximity alone. Account for epoch, uncertainty, proper motion, blends and one-to-many/many-to-one matches. Retain unmatched and ambiguous records. A missing DR24 match does not invalidate a standalone external benchmark unless a specific DR24 transfer claim requires it.

### 6.4 Adjudication view

A versioned derived view groups assertions by identity_group_id and includes:

- all contributing assertion_id values;
- original labels and source roles;
- canonical label candidate and crosswalk version;
- agreement/disagreement state;
- adjudication method and reviewer;
- inclusion/exclusion decision and reason;
- evidence grade and known dependence between sources.

Do not count catalogues that reuse the same upstream catalogue as independent votes.

### 6.5 Cohort row

A cohort row references, but does not replace, underlying assertions:

- cohort_id, cohort_version, identity_group_id
- canonical_label, label_status, evidence_tier
- assertion_ids, crosswalk_version, adjudication_version
- source_dataset_ids, identity_manifest_id
- eligibility_decision, exclusion_reason
- split_role, split_manifest_id
- feature_schema_id, observation_source, observation_release
- row_hash

## 7. Conflict and consensus policy

Valid states:

- AGREED_EXACT
- AGREED_HIERARCHICAL
- CONFLICT
- INSUFFICIENT_EVIDENCE
- AMBIGUOUS_IDENTITY
- OUT_OF_TAXONOMY
- NOT_REVIEWED

Rules:

1. Preserve every source assertion, including rejected or superseded annotations.
2. Do not majority-vote across dependent catalogues.
3. Do not average probabilities from different classifiers.
4. Do not resolve disagreement by choosing the newest label without a scientific rule.
5. A qualified independent spectrum or specialist-reviewed record may take precedence only when linked to the same physical object and semantically compatible.
6. If conflict cannot be resolved, exclude the object from supervised single-label training and retain it for ambiguity or error-analysis work.
7. Record reviewer, evidence, policy version and date.
8. Keep non-variable/control labels separate from positive class labels; document how the control was constructed.

## 8. Data rights and use matrix

Rights are evaluated per source file and upstream component.

| Intended use | Required evidence |
|---|---|
| Read-only scientific inspection | Public access terms, citation and acceptable access method |
| Non-commercial Preview 6 research training | Public access and published terms that permit the intended research/ML use; record licence, attribution, restrictions and upstream components. No separate permission artifact is required unless the terms require it. |
| Commercial product training | Explicit commercial-use permission for all included components |
| Redistribution of raw labels/data | Explicit redistribution permission and attribution obligations |
| Redistribution of derived model/weights | Review of licence, database rights, attribution and restrictions |
| Public benchmark release | Redistribution and derivative-work terms for every component |

UNKNOWN means not approved for the intended use. CC BY-NC is not approved for commercial training or redistribution. A dataset-level licence declaration does not automatically clear upstream components. For the Preview 6 non-commercial research prototype, follow the published terms and do not demand a separate permission letter unless the terms require one. Commercial training and redistribution require a separate review.

## 9. Multi-source cohort construction

Build source-specific partitions first. Create a unified cohort only from rows that pass all relevant gates.

1. Acquire metadata and small bounded samples.
2. Pin exact revision, schema, file hashes and retrieval date.
3. Parse source-native IDs and labels without normalization loss.
4. Audit duplicate rows, duplicate objects and within-source split overlap.
5. Trace upstream catalogue dependencies and label-generation method.
6. Review licence and component-level rights.
7. Build source-specific taxonomy crosswalks.
8. Build uncertainty-aware identity associations where needed.
9. Produce conflict, ambiguity, unmatched and exclusion ledgers.
10. Define cohort roles: training, model-selection validation, calibration, independent test, temporal holdout and survey holdout.
11. Group every alias, band, epoch, alert and catalogue row for the same physical object before splitting.
12. Detect shared upstream training sets and reused catalogue labels across sources.
13. Freeze a cohort manifest and hash every derived table.
14. Review class support and statistical adequacy before model training.

Do not prescribe fixed percentages before measuring unique physical-object groups and class support. Keep the final test set locked. A source-held-out evaluation is required when the claim concerns transfer to another survey or catalogue.

## 10. Training eligibility and evidence separation

- Gold and Silver rows may be considered for training only after rights and scientific qualification.
- Weak/reference rows may support a separately named weak-supervision experiment. They must not be mixed into Gold evaluation.
- The same weak-label source must not serve as the only independent test reference for a model trained to imitate it.
- Calibration requires a dedicated held-out set with an explicit label-quality policy.
- Independent evaluation requires a source/identity-independent reference appropriate to each class.
- A model prediction, SHAP value, OOD score or anomaly score must never be written back as ground-truth label.
- No accepted class probability is claimed until calibration is fitted and evaluated on the exact model and cohort.
- Scientific anomaly detection remains distinct from classifier OOD and requires its own reference and evaluation.

## 11. Leakage controls

At minimum, test:

- duplicate source rows and duplicate physical objects;
- identity aliases across catalogues;
- same source in train/validation/calibration/test;
- repeated alerts, light curves, filters and time windows crossing splits;
- source/catalogue overlap and shared upstream labels;
- model-generated labels or predictions leaking into targets;
- feature/label construction using future observations;
- preprocessing fit on validation/test data;
- threshold and model selection using the locked test set;
- calibration/test overlap;
- cross-match decisions informed by the target label;
- class imbalance and selection bias by survey, sky region, magnitude, cadence and time.

A passing row-level split is not sufficient. Splits must be group-safe at the physical-object level.

## 12. Preview 6 implementation sequence

| Step | Work package | Output | Gate |
|---|---|---|---|
| L0 | Freeze worksheet, v0.2 baseline and source audits | Immutable baseline/source manifest | No baseline edits |
| L1 | Source inventory and qualification | Source registry and rights matrix | Metadata/content evidence |
| L2 | Label ontology and source crosswalk | Versioned mapping table and review record | Astrophysics review |
| L3 | Identity and assertion ingestion | Append-only label/identity tables | Duplicate and ambiguity tests |
| L4 | Conflict adjudication | Conflict and exclusion ledger | No silent majority vote |
| L5 | Cohort assembly | Immutable cohort manifest and hashes | Scientific and rights approval |
| L6 | Group-safe experiment split | Split manifest and leakage report | Independent validation approval |
| L7 | Model comparison | New, separately versioned XGBoost/LightGBM artifacts | Same cohort, split and features |
| L8 | Calibration and abstention | Calibration and coverage-risk reports | Held-out evidence |
| L9 | Independent evaluation | Class-wise report and source/temporal holdouts | Independent reference |
| L10 | Product integration | Same accepted workflow in GUI/API/batch/report/export | Exact-release evidence |

Only L0–L4 can proceed without an approved training cohort. L5–L9 are blocked until source, rights, identity, taxonomy and split gates pass. Product integration must not present unaccepted outputs as live scientific results.

## 13. Required regression and validation tests

- Reject an unlabelled DR24 metadata probe as a training cohort.
- Reject missing source version, revision or hashes.
- Reject unknown or incompatible licence for the requested use.
- Reject unknown source taxonomy and unmapped classes from a single-label cohort.
- Preserve original labels and source IDs after normalization.
- Detect duplicate records and duplicate physical-object groups.
- Detect within-source and cross-source split overlap.
- Detect source ancestry and shared upstream label dependencies.
- Keep ambiguous and unmatched associations in explicit ledgers.
- Reject string-only OID matching.
- Reject automatic majority-vote conflict resolution.
- Reject model/broker prediction promotion to truth.
- Reject Gaia non-commercial rows from a commercial cohort unless rights are explicitly cleared.
- Reject a cohort with missing assertion provenance or incomplete exclusions.
- Verify deterministic manifests and SHA-256 hashes.
- Ensure all records for one identity group remain in one split.
- Ensure calibration and final test objects are disjoint.
- Ensure the locked test set is not used for tuning or threshold selection.
- Report source-held-out results separately from grouped internal results.

## 14. Definition of WKS-02 completion

WKS-02 can be marked PASS only when all conditions below are true:

1. At least one public labelled dataset is pinned to exact immutable bytes and schema.
2. Data rights are approved for the exact intended use, including upstream components.
3. Every included label has source-native provenance and an explicit semantic type.
4. Taxonomy mappings are reviewed and versioned; unmapped labels are not forced.
5. Physical-object associations are reproducible and ambiguity is retained.
6. Duplicates, conflicts, exclusions and source dependencies are accounted for.
7. The cohort has a deterministic manifest, file/object hashes and reproducible build command.
8. Training, calibration and independent test groups are disjoint.
9. The cohort is integrated into the installed Preview 6 workflow with visible provenance and limitations.
10. Exact-release-commit evidence and regression tests pass.

This does not require every external source to be merged into one training cohort. A qualified source-specific training cohort and independent source-held-out evaluation sets may be scientifically stronger than one flattened table.

## 15. Open decisions and blockers

- Exact commercial-use rights for every LEAVES upstream component, especially Gaia-derived rows.
- Reconcile the LEAVES NADC record total with the exact official download and prior audited CSV.
- Resolve or exclude the 81 LEAVES cross-band label conflicts and 409 unparseable identifiers.
- Resolve StarEmbed DR23/DR14 source-lineage discrepancy and upstream Catalina rights.
- Verify SCoPe exact source version, task-specific labels, class semantics and rights.
- Verify OGLE reuse terms for exact class-specific files.
- Verify TNS report/spectrum evidence, ZTF association and reuse terms.
- Audit ASAS-SN label provenance and separate literature-confirmed from classifier-derived rows.
- Review mappings from source taxonomies to the frozen 15 project classes.
- Establish an independent reference for each class; no single candidate currently establishes all 15.

Until these blockers are resolved, no source is approved as a Preview 6 training cohort, WKS-02 remains BLOCKED, and dependent model claims remain BLOCKED.

## 16. References

### Project-controlled evidence
- docs/acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md
- docs/acceptance/WKS02_LABEL_SOURCE_AUDIT_2026-11-30.md
- docs/scientific/PHASE_ALPHA_SOURCE_QUALIFICATION_REGISTER.md
- docs/scientific/PHASE_ALPHA_SCIENTIFIC_COMPLETION_PLAN.md
- docs/MODEL_CARD.md
- docs/DATA_CARD.md
- configs/benchmarks/ztf_dr24_source_subset.json
- configs/benchmarks/alerce_reference.json
- configs/benchmarks/star_embed_ztf_40k.json

### Primary external sources
- ZTF DR24: https://ztf.ipac.caltech.edu/page/dr24
- IRSA ZTF data access: https://irsa.ipac.caltech.edu/Missions/ztf.html
- LEAVES DR1, NADC, DOI 10.12149/100962: https://nadc.china-vo.org/res/r100962/?lang=en
- StarEmbed ZTF_40k: https://huggingface.co/datasets/StarEmbed/ZTF_40k
- StarEmbed paper: https://arxiv.org/abs/2510.06200
- SCoPe paper: https://doi.org/10.3847/1538-4365/ad33c6
- SCoPe data release: https://doi.org/10.5281/zenodo.8410825
- Gaia DR3 variability documentation: https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu7var/sec_cu7var_cls/
- Gaia DR3 class definitions: https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_variability_tables/ssec_dm_vari_classifier_result.html
- Gaia@AIP licence metadata: https://gaia.aip.de/metadata/gaiadr3/vari_classifier_class_definition/
- OGLE Collection of Variable Stars: https://ogledb.astrouw.edu.pl/~ogle/OCVS/index.php
- ASAS-SN Variable Stars Database: https://asas-sn.osu.edu/variables
- Transient Name Server: https://www.wis-tns.org/

## 17. Review statement

The 16-role think-tank framework is used as a structured internal review checklist. It does not represent participation, endorsement or voting by 16 external specialists. Scientific sign-off, rights approval and project-owner acceptance remain separate decisions.

**Current decision: architecture proposal ready for review; dataset approval, training and Preview 6 scientific acceptance remain NO-GO.**
