# SCoPe Parquet — first-pass findings and corrected audit contract

**Status: PARTIAL EVIDENCE — NOT QUALIFIED FOR TRAINING**

## Exact file identity

- Zenodo record: 20057104, version 1.1.2
- DOI: 10.5281/zenodo.20057104
- File: training_set.parquet
- Publisher size: 436,156,804 bytes
- Publisher MD5: d310d280134cd3f09e4ceab9799bf3a9
- Independently measured SHA-256: f4b6f9468123df1929672f8bc3d83192a150f2d16623ea5f0ced6df1cbfc5bbf
- File size and publisher MD5: verified by the exact-file GitHub Actions run 50606783477
- Parquet rows: 170,632
- Parquet columns: 247
- Row groups: 1

## Direct schema findings

- The file contains 170,632 non-null, unique int64 values in ztf_id. Treat this as a light-curve-row identifier, not as the physical-source grouping key.
- The file contains obj_id as a non-null string. This is the primary source-level grouping candidate.
- The file contains 53 numeric label columns. The columns include ontological and phenomenological assertions.
- The file contains 193 other columns before obj_id. These include coordinates, ZTF metadata, light-curve features and external catalogue fields. Do not treat all of them as model features.
- The exact audit found 80,074 unique obj_id groups; 61,445 groups have multiple light-curve rows; maximum multiplicity is 12.
- All 53 label values are constant within each obj_id group.
- The object-level audit found 79,925 groups with at least one score >0.5, 56,682 with multiple scores >0.5, and 149 with no score >0.5.
- The variable and non-variable scores are not exact complements for 237 groups.
- The 85,136 source count reported in the paper differs from the 80,074 obj_id groups in the pinned file. This 5,062-group difference remains unresolved.
- The Parquet file has no published split-membership field and no per-assertion provenance field.

## First exact-file run — superseded for schema profiling

Run 50606783477 checked out commit 4de2e2a5e3bbfda27a9977c3a48c0b7e71ace8ac. Its uploaded artifact reported only ztf_id and filter, with no detected labels or physical-source grouping. That artifact verifies the download size and MD5, but it is not sufficient evidence for the object/label profile. Do not use its empty label-candidate result as a scientific finding.

The corrected audit implementation on the current PR branch explicitly enumerates the 53 published SCoPe label columns, distinguishes ztf_id from obj_id, profiles source-level label values, computes repeated-source and external-ID collision diagnostics, and estimates row-split leakage. It must be rerun on the current exact commit before its output is accepted.

## Corrected audit implementation

The current script must:
1. distinguish ztf_id row IDs from obj_id source groups;
2. profile all 53 exact SCoPe label columns;
3. measure light-curve multiplicity per obj_id and duplicate obj_id/filter pairs;
4. summarize external-catalogue ID collisions without publishing raw IDs;
5. report per-label variation across light curves belonging to the same obj_id;
6. preserve the no-split and no-per-assertion-provenance limitations;
7. record the exact commit, file hashes and acquisition time.

## Scientific interpretation

- SCoPe is multilabel. Do not force its assertions into the frozen 15-class taxonomy.
- Preserve numeric scores. Do not treat them as calibrated probabilities or independent expert confidence without evidence.
- The publisher's row-index split is not suitable for independent evaluation. Keep obj_id groups intact in any project split.
- External catalogue IDs are candidate links only. Do not automatically merge source groups by AllWISE, Gaia or PS1 identifiers.
- The Zenodo record declares CC BY 4.0. Upstream component rights and commercial redistribution remain separate questions.
- SCoPe labels are not independent astrophysical ground truth.
- No training or independent-evaluation approval is granted by this audit.

## Required next action

Rerun the corrected exact-file audit on the current PR head. Review the new compact JSON artifact, then decide whether a narrowly defined weak-label training cohort can be constructed without changing the frozen taxonomy or claiming independent truth. Keep training and evaluation eligibility separate.
