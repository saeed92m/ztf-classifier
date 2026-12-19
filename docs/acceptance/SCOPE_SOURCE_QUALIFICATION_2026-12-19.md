# SCoPe source qualification — Preview 6

- Report ID: ZTF-P6-SOURCE-SCOPE-001
- Version: 0.1.0
- Review date: 2026-12-19
- Status: **METADATA REVIEWED — CONTENT AUDIT AND GROUP-SPLIT VERIFICATION PENDING**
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

The publisher metadata provides a useful version and integrity target. The file bytes were not downloaded in this review. Therefore, the MD5 was read from the record but was not independently recomputed. No SHA-256, Parquet schema, row count or object-ID audit is claimed here.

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

The paper states that it shuffled and divided the learning-set rows into 81% training, 9% validation and 10% test partitions. The publication does not demonstrate that all light curves belonging to the same physical source were assigned to one partition.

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
| Exact file bytes and hashes | NOT VERIFIED | 436.2 MB Parquet file was not downloaded |
| Parquet schema and identifiers | NOT VERIFIED | Requires file inspection |
| Object-level split isolation | NOT VERIFIED | Publication does not demonstrate source-group split |
| Label lineage per assertion | NOT VERIFIED | Mixed catalogue, seed and active-learning history needs file-level audit |
| Mapping to frozen 15 classes | NOT APPROVED | Requires reviewed source-label crosswalk |
| Training cohort eligibility | NOT APPROVED | Required content and split gates remain open |
| Independent evaluation eligibility | NOT APPROVED | Group isolation and source independence are not established |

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
