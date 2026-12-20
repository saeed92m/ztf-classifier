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
- The file contains obj_id as a non-null string. This is the primary source-level grouping candidate. Its unique count and multiplicity must be measured by the corrected audit.
- The file contains 53 numeric label columns, including variable, YSO, periodic, RR Lyrae, Cepheid, AGN, LPV and CV. The columns include both ontological and phenomenological assertions. Their values must be profiled and interpreted against the SCoPe paper and code.
- The file contains 193 columns before obj_id. These include coordinates, ZTF metadata, light-curve features and external catalogue fields. Do not treat all of them as model features.
- filter values in the first schema pass: 1 = 70,665 rows; 2 = 91,968 rows; 3 = 7,999 rows. Their band semantics remain unverified.
- 22 columns contain nulls, with 436,672 missing cells in total. The largest missingness is in optional AllWISE fields: AllWISE___id has 50,918 null rows; AllWISE__w3sigmpro has 135,132; AllWISE__w4sigmpro has 159,032. Gaia_EDR3___id has 228 null rows; PS1_DR1___id has 20.
- No null rows were observed in ztf_id, obj_id, ra, dec or the 53 label columns.

## Important limits

- No split/partition column exists in the Parquet schema. The paper's 81/9/10 split cannot be reconstructed or leakage-audited from this file.
- The paper describes mixed initial labels from source catalogues, a manual seed set and active-learning human review. The Parquet schema has no explicit per-assertion label-source or reviewer-provenance field. This is a traceability limitation.
- The exact semantics of the 53 numeric label values (binary assertions versus confidence/probability scores) require profiling and validation against the paper/source code.
- The 85,136 source count is a paper-reported value. It is not yet independently verified as the unique obj_id count in this Parquet file.
- Shared Gaia, AllWISE and PS1 IDs can support candidate identity links. They do not prove physical identity without a source-specific review.
- The SCoPe dataset is multilabel. It must not be forced into the frozen 15-class project taxonomy.
- No source label is independent astrophysical ground truth by default.
- No training or independent-evaluation approval is granted.

## Audit implementation correction

The first audit script detected ztf_id and filter but missed obj_id and the 53 label columns because their names do not contain generic tokens such as id, class or label. The schema was inspected directly. The audit script is now being corrected to:
1. distinguish ztf_id row IDs from obj_id source groups;
2. profile all 53 exact SCoPe label columns;
3. measure light-curve multiplicity per obj_id and duplicate obj_id/filter pairs;
4. summarize exact external-catalogue ID links without publishing raw IDs;
5. report per-label variation across light curves belonging to the same obj_id;
6. preserve the no-split and no-per-assertion-provenance limitations.

The corrected exact-head workflow artifact, not this first-pass record, will be used for final WKS-02 decisions.
