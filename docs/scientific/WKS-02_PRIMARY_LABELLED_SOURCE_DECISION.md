# WKS-02 — Primary labelled-source selection for Preview 6

**Decision ID:** ZTF-ALPHA-WKS02-DEC-001  
**Status:** Selected for acquisition and qualification; cohort approval remains pending  
**Date:** 2026-12-06  
**Scope:** Preview 6 Phase Alpha only

## 1. Decision

Select the published **ALeRCE Light Curve Classifier labelled set, Zenodo record 4279623, version v1**, as the primary labelled-source candidate for WKS-02 acquisition and qualification.

Canonical record: https://doi.org/10.5281/zenodo.4279623  
Record: https://zenodo.org/records/4279623  
Expected archive: `files_for_lc_classifier_SanchezSaez2020.tar.gz` (exact publisher size: `1,121,636,335` bytes; MD5: `f0c8c47fb530613718a3cf0c4678a3e4`).  
Zenodo record metadata: published `2020-11-18`, modified `2021-02-19`, dataset-level licence `CC-BY-4.0`.  
Relevant member: `labeled_set_lc_classifier_SanchezSaez_2020.csv`.

This is a source-selection decision, **not approval of the downloaded cohort, not a declaration that all labels are ground truth, and not authorization to train before the qualification gates below pass**.

## 2. Why this source

1. It is a directly downloadable, versioned, citable dataset with a DOI and a named labelled-set file.
2. It was built for the ZTF alert stream and is therefore a closer observational match to the DR24 ZTF workflow than a cross-survey-only variable-star collection.
3. Its published taxonomy contains the 15 ALeRCE leaf classes used by the project's historical scientific baseline: SNIa, SNIbc, SNII, SLSN, AGN, QSO, Blazar, CV/Nova, YSO, DSCT, RRL, CEP, LPV, E and Periodic-Other.
4. It provides a practical, finite source package for reproducible acquisition, hash pinning, object-level identity audit and class mapping.
5. The existing v0.2.0 baseline already uses a small 150-object/15-class reference sample. This source is taxonomy-compatible, but baseline objects and any overlapping benchmark records must remain excluded from new training and all independent evaluation splits.\n6. The paper reports 123,496 labelled objects: 1,718 transient, 34,713 stochastic and 87,065 periodic. It gives a per-class count and source-catalogue table. The set is strongly imbalanced; the four rarest transient subclasses total only 1,718 objects.

Primary publication: Sánchez-Sáez et al., *Alert Classification for the ALeRCE Broker System: The Light Curve Classifier*, Astronomical Journal (2021). The source paper describes labels gathered from published catalogues, including ASAS-SN, CRTS, LINEAR and other reference catalogues, using spectroscopic and/or photometric studies. The exact provenance must be retained per label where supplied.

### Published class-level label-source map

The paper's Table 1 reports the following source mapping. This is **class-level provenance**. It is not proof of the catalogue used for each individual row. The CSV audit must determine whether the archive contains a per-row source field.

| Class | Published rows | Source catalogue(s) |
|---|---:|---|
| SNIa | 1,272 | TNS |
| SNIbc | 94 | TNS |
| SNII | 328 | TNS |
| SLSN | 24 | TNS |
| QSO | 26,168 | MILLIQUAS class Q |
| AGN | 4,667 | Oh2015; MILLIQUAS class A |
| Blazar | 1,267 | ROMABZCAT; MILLIQUAS class B |
| YSO | 1,740 | SIMBAD |
| CV/Nova | 871 | TNS; ASAS-SN; JAbril |
| LPV | 14,076 | CRTS; ASAS-SN; Gaia DR2 |
| E | 37,901 | CRTS; ASAS-SN; LINEAR |
| DSCT | 732 | CRTS; ASAS-SN; LINEAR; Gaia DR2 |
| RRL | 32,482 | CRTS; ASAS-SN; LINEAR; Gaia DR2 |
| CEP | 618 | CRTS; ASAS-SN |
| Periodic-Other | 1,256 | CRTS; LINEAR |
| **Total** | **123,496** | |

The source paper includes only objects with at least six detections in \`g\` or at least six detections in \`r\`, using observations through 2020-06-09. This creates a selection function. It does not represent every ZTF source or every transient.

The paper's original random stratified 80/20 split is not accepted for Preview 6. Rebuild the splits at physical-source group level. Keep all aliases, repeated observations and cross-matches in one group. Do not reuse the paper's test partition as an independent evaluation set.


## 3. Important limitation

The 2020 labelled set is **not uniformly spectroscopic** and must not be described as a set of independently confirmed ground-truth labels. It is a literature/catalogue-derived labelled set. Use it as a supervised training-label source only after recording the label origin and quality for every object. Report its performance as agreement with the source labels, not as universal astrophysical accuracy.\n\nThe Zenodo API record explicitly declares the dataset-level licence as `CC-BY-4.0`. Preserve the dataset citation and attribution. This does not remove the need to retain the upstream catalogue provenance for each label.\n\nThe paper also documents label-quality limitations. For example, its AGN/QSO analysis found 2,420 sources with inconsistent classifications between MILLIQUAS and SIMBAD. This is a concrete reason to retain source-catalogue identity, label confidence and conflict flags. Do not silently resolve these conflicts.

The 2025 ALeRCE expansion paper reports a newer 219,792-source labelled set with 16 subclasses, including 60 TDEs. It is scientifically relevant and must be recorded as a newer-source candidate. However, the reviewed public record does not establish a directly downloadable, version-pinned label archive for this project. Do not silently substitute live ALeRCE predictions or TAP classifications for its underlying labels. Revisit this candidate only if the underlying label table and provenance can be acquired and pinned.

StarEmbed ZTF_40k remains a valuable separate seven-class periodic-variable benchmark candidate. It cannot alone cover the full 15-class project taxonomy. LEAVES remains supplementary and cross-survey; it is not the primary homogeneous DR24 training cohort.

## 4. Qualification work required before cohort approval

### SQ-01 — Acquire and pin
- Download the exact Zenodo v1 archive.
- Verify the publisher-provided MD5 and calculate SHA-256.
- Record retrieval timestamp, URL, archive size, internal file list and extracted-file hashes.
- Preserve the original archive unchanged.

### SQ-02 — Parse and audit labels
- Record exact schema, row grain, unique object IDs and class counts.
- Preserve original label strings and source/catalogue provenance columns.
- Identify duplicate IDs, conflicting labels, missing values and unsupported classes.
- Do not silently deduplicate or resolve conflicting labels.

### SQ-03 — Identity and ZTF association
- Preserve catalogue IDs and ZTF-native IDs separately.
- Use the published cross-match evidence where available; otherwise perform an uncertainty-aware positional association with epoch/proper-motion handling where relevant.
- Record all candidate matches, separations, match scores, ambiguity and unmatched outcomes.
- Do not infer identity from nearest-neighbour distance alone.
- Keep ambiguous and unmatched records in an exclusion ledger.

### SQ-04 — Taxonomy mapping
- Define a versioned, explicit mapping to the project's 15-class taxonomy.
- Preserve original catalogue labels.
- Reject unsupported, parent-level or ambiguous mappings rather than forcing them into a leaf class.
- Report class coverage and exclusions.

### SQ-05 — Benchmark protection and leakage
- Compare object-level IDs against the frozen v0.2.0 benchmark and exclude every overlap from new training.
- Group all repeated observations, aliases and cross-matched records by physical source before splitting.
- Freeze train/validation/calibration/test membership and hashes before model fitting.
- Do not use the same source labels to claim independent external accuracy.
- Keep an independent evaluation source or independently adjudicated subset separate from this training source.

### SQ-06 — Rights and attribution
- Record the Zenodo record's displayed licence and citation metadata from the actual record at acquisition time.
- Inspect the underlying source catalogues' reuse terms where component-level terms apply.
- Preserve attribution and publication references.
- Record any redistribution restriction. Do not infer rights from the word "open" alone.

### SQ-07 — Acceptance report
Produce a machine-readable source manifest, class-count table, per-record provenance table, duplicate/conflict report, identity ambiguity ledger, benchmark-overlap report, split manifest and a human-readable qualification report.

## 5. Training gate

WKS-02 may move from BLOCKED only when SQ-01 through SQ-06 are evidenced and reviewed. Model training (WKS-05) may begin only after:
- the eligible cohort and taxonomy are frozen;
- baseline overlap is removed;
- object-grouped splits are fixed;
- label provenance and exclusions are inspectable;
- an independent evaluation plan and untouched evaluation source are registered.

No model performance claim may treat these catalogue-derived labels as independent astrophysical truth.

## 6. References

- Zenodo dataset v1: https://doi.org/10.5281/zenodo.4279623\n- Zenodo record API metadata (licence, file size and checksum): https://zenodo.org/api/records/4279623
- Original ALeRCE classifier publication: https://doi.org/10.3847/1538-3881/abe9bc
- ALeRCE 2025 expansion (219,792 labelled sources, 16 subclasses): https://doi.org/10.1051/0004-6361/202451951
- StarEmbed ZTF_40k (seven periodic-variable classes): https://huggingface.co/datasets/StarEmbed/ZTF_40k

## 7. Current status

**Selected source:** ALeRCE Zenodo 4279623 v1.  
**Zenodo metadata verified:** Yes — `CC-BY-4.0`, 1,121,636,335 bytes, publisher MD5 recorded above.  
**Archive downloaded and publisher MD5 verified:** No.  
**Extracted labelled CSV schema and row hashes verified:** No.  
**Cohort approved for training:** No.  
**Independent evaluation approved:** No.  
**WKS-02 status:** BLOCKED pending the qualification work above.

This decision selects one concrete source and turns WKS-02 into an executable acquisition and audit task. It does not claim the task is already complete.
