# SCoPe source qualification — Preview 6

- Report ID: ZTF-P6-SOURCE-SCOPE-001
- Version: 0.2.0
- Review date: 2026-12-20
- Status: **CONTENT AUDITED — NOT COHORT ELIGIBLE; GROUP-SAFE SPLIT AND CROSSWALK PENDING**
- Purpose: WKS-02 source qualification
- Decision: **NOT APPROVED FOR TRAINING OR INDEPENDENT EVALUATION**

## 1. Primary records inspected

1. Healy et al. (2024), *The ZTF Source Classification Project. III. A Catalog of Variable Sources*, ApJS 272:14, DOI: https://doi.org/10.3847/1538-4365/ad33c6
2. The paper's data DOI: https://doi.org/10.5281/zenodo.8410825
3. The concept DOI currently resolves to Zenodo record 20057104, version 1.1.2: https://zenodo.org/records/20057104 (version DOI: https://doi.org/10.5281/zenodo.20057104)
4. IPAC publication record: https://www.ipac.caltech.edu/publication/2024ApJS..272...14H

The paper describes work on ZTF DR16. The published training material is not a ready-made replacement for the project's frozen 15-class target taxonomy.

## 2. Verified publisher metadata

| Item | Evidence |
|---|---|
| Source | ZTF Source Classification Project (SCoPe) |
| Published training-set scale | 85,136 source objects and 170,632 associated ZTF light curves |
| Data file | `training_set.parquet` |
| Zenodo record | 20057104, version 1.1.2; concept DOI 10.5281/zenodo.8410825; version DOI 10.5281/zenodo.20057104 |
| Publisher-listed file size | 436,156,804 bytes (about 436.2 MB) |
| Publisher-listed MD5 | `d310d280134cd3f09e4ceab9799bf3a9` |
| Zenodo record licence | CC BY 4.0 |
| ZTF data release described in paper | DR16 |
| Project eligibility | false |

The publisher metadata provides a useful version and integrity target. At the 2026-12-19 metadata-only review, the file bytes had not been downloaded. That statement is superseded by the exact-file audit in §11.

## 3. Label-generation method

The paper states that the training set began with:
- existing source catalogues; and
- a seed set of manual classifications.

The project then used active learning. Reviewers inspected model classifications, voted up or down, and could add labels. The paper reports 85,136 source objects with manually reviewed labels and 170,632 associated light curves.

This is a mixed-provenance, human-reviewed training set. It is not correct to describe every label as an independent spectroscopic confirmation or as a purely manual expert classification. The source catalogue, initial seed, reviewer vote and later label history must be distinguished if the raw training file supports that separation.

## 4. Taxonomy and task semantics

The paper uses two taxonomies:
- an ontological taxonomy for astrophysical source types; and
- a phenomenological taxonomy for light-curve properties.

The models are independent dichotomous classifiers. More than one label can apply to one source. The paper describes hierarchical labels and reports 34 dichotomous classifiers in its conclusion.

Therefore:
- SCoPe is not a single-label, mutually exclusive multiclass dataset.
- SCoPe labels cannot be copied directly into the frozen 15-class v0.2 taxonomy.
- A versioned crosswalk is required for every proposed label.
- Phenomenological labels such as periodicity or sinusoidal shape are not astrophysical object classes.
- Labels outside the frozen taxonomy must remain source-specific or unmapped.

## 5. Split and leakage risk

The paper states that it shuffled and divided the learning-set rows into 81% training, 9% validation and 10% test partitions. The public training code reviewed in §12 splits row indexes and does not group by obj_id. The publisher split is therefore not eligible for independent evaluation.

Because 170,632 light curves are associated with 85,136 sources, row-level partitioning creates a material object-leakage question. This is a risk requiring direct verification, not proof that leakage occurred.

Before any cohort use, inspect the Parquet file and establish:
1. exact schema and source identifier fields;
2. row count and unique physical-source count;
3. repeated light curves per source and per band;
4. source-ID overlap across the published partitions, if partition labels exist;
5. whether the stored split is reproducible and source-group-safe;
6. label assertions and original source provenance per object;
7. the mapping between the training-set records and the paper's taxonomy definitions.

If source-group isolation cannot be reconstructed, the publisher's split must not be used as an independent evaluation split. A separately derived group-safe split would need its own immutable manifest and hashes.

## 6. Rights interpretation

The current Zenodo record displays CC BY 4.0. This supports reuse of the licensed dataset with attribution under that licence.

It does not, by itself, resolve:
- the provenance and rights of every upstream catalogue assertion;
- whether any upstream component has additional conditions;
- whether the training file contains material that the publisher could not sublicense;
- the project's separate commercial product and redistribution rights.

For Preview 6 non-commercial research, retain the exact record, licence, attribution and upstream provenance. Do not infer commercial or redistribution clearance from the record alone.

## 7. Current qualification decision

| Gate | Status | Reason |
|---|---|---|
| Primary paper identified | PASS | Published ApJS paper and IPAC record |
| Data DOI resolved | PASS | Concept DOI resolves to current record 20057104, version 1.1.2 |
| File metadata recorded | PASS | Size and MD5 listed by publisher |
| Dataset licence metadata | PASS | Zenodo record displays CC BY 4.0 |
| Exact file bytes and hashes | PASS | Publisher MD5 verified; SHA-256 independently calculated in §11 |
| Parquet schema and identifiers | PASS WITH OPEN RECONCILIATION | Schema and IDs audited; paper-reported source count differs from unique obj_id groups |
| Object-level split isolation | FAIL FOR PUBLISHER SPLIT | Public code uses row-index splitting; expected cross-partition group overlap is material |
| Label lineage per assertion | FAIL / NOT AVAILABLE IN FILE | No per-assertion provenance field was found; source-level method is documented only |
| Mapping to frozen 15 classes | NOT APPROVED | Requires reviewed source-label crosswalk; SCoPe is multi-label and partially overlapping |
| Training cohort eligibility | NOT APPROVED | Source count, label semantics, rights and group-safe project split remain open |
| Independent evaluation eligibility | NOT APPROVED | Publisher split is not group-safe; labels are not independent astrophysical truth |

## 8. Next bounded audit

The next technical step is a controlled acquisition of the single 436,156,804-byte `training_set.parquet` file from the pinned Zenodo record. The audit must:
- verify the publisher MD5 and calculate SHA-256;
- record retrieval timestamp, exact URL, size and record version;
- inspect Parquet schema and metadata;
- count rows, unique source identifiers and repeated-source groups;
- inspect partition membership at physical-source level;
- preserve original label fields and provenance where available;
- produce a compact JSON report only; never commit the raw Parquet file.

No source cohort, model training, baseline change or WKS-02 PASS is authorized by this report.

## 9. References

- Healy et al. (2024), paper: https://doi.org/10.3847/1538-4365/ad33c6
- Zenodo DOI: https://doi.org/10.5281/zenodo.8410825
- Current Zenodo record: https://zenodo.org/records/20057104 (version 1.1.2)
- IPAC publication record: https://www.ipac.caltech.edu/publication/2024ApJS..272...14H

## 10. Publisher metadata recheck — 2026-12-19

The official Zenodo concept DOI API was re-read. It currently resolves to record **20057104**, version **1.1.2**, with version DOI `10.5281/zenodo.20057104`. The `training_set.parquet` entry is **436,156,804 bytes** and lists MD5 `d310d280134cd3f09e4ceab9799bf3a9`; the record declares CC BY 4.0. This corrects the earlier record identifier 17156386. The expected MD5 is unchanged. The file itself was not downloaded in this session, so no local checksum, SHA-256, Parquet schema, row count or content audit is claimed. `cohort_eligible=false` remains unchanged.


## 11. Exact-file audit — 2026-12-20

This section supersedes the earlier metadata-only statements in §§2, 8 and 10.

### 11.1 Acquisition and integrity

| Item | Verified result |
|---|---|
| Zenodo record | 20057104, version 1.1.2 |
| Requested file | \`training_set.parquet\` |
| Retrieval time | 2026-12-20 09:52:33 UTC |
| File size | 436,156,804 bytes |
| Publisher MD5 | \`d310d280134cd3f09e4ceab9799bf3a9\` |
| MD5 verification | PASS |
| SHA-256 | \`f4b6f9468123df1929672f8bc3d83192a150f2d16623ea5f0ced6df1cbfc5bbf\` |
| Parquet rows | 170,632 |
| Parquet columns | 247 |
| Numeric label fields | 53 |

The raw Parquet file was removed before the compact workflow artifact was uploaded. No raw astronomical data were committed to Git.

### 11.2 Object and row structure

- \`ztf_id\`: 170,632 unique values; treated as a light-curve row identifier.
- \`obj_id\`: 80,074 unique groups; used as the source-level grouping candidate.
- 61,445 \`obj_id\` groups contain more than one light-curve row.
- Maximum rows per \`obj_id\`: 12.
- 23,493 \`obj_id\`/filter pairs contain multiple rows, with 24,596 extra rows in those repeated pairs. These are repeated light-curve records, not automatically exact duplicate records.
- All 53 label fields are constant across the light-curve rows within each \`obj_id\` group.
- The file has no published split-membership field.
- The file has no per-assertion source-provenance field.

The paper reports 85,136 source objects. The pinned file contains 80,074 unique \`obj_id\` groups, a difference of 5,062. The identifier definition or release difference is unresolved. Do not silently equate these counts.

### 11.3 Object-level label diagnostics

- 79,925 \`obj_id\` groups have at least one label score greater than 0.5.
- 56,682 groups have more than one label score greater than 0.5.
- 149 groups have no label score greater than 0.5.
- The data are multi-label. They are not a mutually exclusive 15-class dataset.
- The \`variable\` and \`non-variable\` scores are not exact complements for 237 groups. Their relationship needs source-semantic review.
- Preserve the original numeric scores. Do not assume that every score is a calibrated probability or independent expert confidence.

### 11.4 External identifier collisions

| Namespace | Shared external IDs | \`obj_id\` groups involved | Maximum groups per external ID | Decision |
|---|---:|---:|---:|---|
| AllWISE | 4,958 | 16,133 | 124 | Do not use for automatic group merging |
| Gaia EDR3 | 5 | 10 | 2 | Candidate link only; verify coordinates |
| PS1 DR1 | 6 | 12 | 2 | Candidate link only; verify coordinates |

AllWISE identifiers have substantial many-to-one matches. Do not use them as physical-source group keys without a separate positional and catalogue-semantics audit.

### 11.5 Published split implementation

The public SCoPe repository was reviewed at commit \`635412f5fb33394f8534a2821ba85721f6845f0f\`. Its \`Dataset.make\` implementation in \`scope/utils.py\` applies two sequential \`train_test_split\` operations to row indexes. It does not pass a group key or group by \`obj_id\`.

- Source code: [SCoPe \`scope/utils.py\` at the reviewed commit](https://github.com/scope-ml/scope-ml/blob/635412f5fb33394f8534a2821ba85721f6845f0f/scope/utils.py)
- Split proportions: 81% train, 9% validation, 10% test.
- Default split parameters in the reviewed implementation: \`test_size=0.1\`, \`val_size=0.1\`, \`random_state=42\`.
- The Parquet file does not contain the resulting split assignments.

Using the measured \`obj_id\` group-size distribution and fixed 81/9/10 row partitions, the hypergeometric expectation is **23,525.439 groups**, or **29.38% of all \`obj_id\` groups**, spanning more than one partition. This is an expected value, not observed split membership. The exact per-class split membership was not reconstructed. The source feature-imputation pipeline can also remove rows configured with no imputation, so the estimate uses all Parquet rows.

**Decision:** Do not use the publisher split for independent evaluation. Any project split must keep every \`obj_id\` group intact and must also account for cross-source identity links.

## 12. Updated qualification decision

| Gate | Status | Evidence or remaining work |
|---|---|---|
| Pinned source and exact file | PASS | Record, version, URL, size, MD5 and SHA-256 recorded |
| Parquet schema and row audit | PASS | 170,632 rows; 247 columns; 53 label fields |
| Object identity audit | PARTIAL | \`obj_id\` grouping measured; 85,136 vs 80,074 count reconciliation remains open |
| Label semantics | PARTIAL | Multi-label structure measured; numeric-score semantics and 237 variable/non-variable differences need review |
| Per-assertion provenance | FAIL / NOT AVAILABLE | No per-object assertion lineage field found |
| Publisher split | FAIL FOR INDEPENDENT EVALUATION | Row-level split is not group-safe |
| Project group-safe split | NOT DONE | Requires reviewed cross-source identity policy and immutable split manifest |
| Frozen 15-class crosswalk | NOT APPROVED | Exact, partial, broad and unmapped labels must be recorded explicitly |
| Rights | PARTIAL | Zenodo CC BY 4.0 verified; upstream component terms still require review |
| Training approval | NOT GRANTED | Do not train from this source yet |
| Independent evaluation approval | NOT GRANTED | No independent truth or group-safe publisher split |

SCoPe remains a **supplementary weak-label candidate**. It is not independent astrophysical ground truth and is not cohort-eligible.

WKS-02 remains blocked until the project completes the source crosswalk, rights review, source-count reconciliation, cross-source identity grouping, project-owned group-safe split, immutable dataset manifest and acceptance tests. No model training was performed.
