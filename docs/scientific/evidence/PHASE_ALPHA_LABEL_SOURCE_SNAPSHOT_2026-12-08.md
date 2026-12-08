# Phase Alpha — Label Source Snapshot Verification

**Execution:** 2026-12-08  
**Workflow:** [Scientific Validation run 48015310026](https://github.com/saeed92m/ztf-classifier/actions/runs/48015310026)  
**Execution commit:** `f1648599024def474d07ab3f25e2c9f89a3281a8`  
**Job:** Snapshot StarEmbed and LEAVES label sources  
**Artifact:** `phase-alpha-label-source-snapshot`, ID `16147736716`  
**Artifact ZIP SHA-256:** `3ea0218b175ecf4da38be9f78aa675c6ca7467ee8b2537a127e369a1f091fe1b`  
**Manifest SHA-256:** `eeee9541346498641556fdd0c458be7907edfffa5ea7d2d8e76535f7cce4d4f9`  
**Manifest status:** `PASS`  
**Scientific approval:** `NOT_GRANTED`

The job downloaded the raw files into a temporary directory, computed SHA-256 hashes, inspected Parquet metadata and parsed the LEAVES CSV. It removed the raw files after inspection. Only the compact manifest was uploaded.

## 1. StarEmbed ZTF_40k

Pinned revision: `33046797fb619f93a991aa4e38a9dc36f27e2d24`  
Publisher-declared licence: MIT  
Result: all five Parquet files match the pinned SHA-256 values.

| File | Rows | Bytes | SHA-256 |
|---|---:|---:|---|
| `data/train-00000-of-00002.parquet` | 14,524 | 190,160,980 | `6a84a4fe8706fa6cff2a908a2b3a0a89bab6e7d564fb53ebd56491757a8746bc` |
| `data/train-00001-of-00002.parquet` | 14,523 | 189,528,643 | `73cdd608cc3c8e102817317e51fc079fff52de6f46bdcd0ed9a3a4e708cd672d` |
| `data/validation-00000-of-00001.parquet` | 4,150 | 55,402,738 | `7652e00b09babff33f7a0ebcd3294e4854963b59f0c0d533115300c2aee64726` |
| `data/test-00000-of-00001.parquet` | 8,301 | 107,760,087 | `4ef77d676d399f8ceb2d6ab9caa652206309e590ebf7196f4477443fb8fe7d2c` |
| `data/anom-00000-of-00001.parquet` | 1,087 | 15,099,023 | `716f053acf17ff7697ec07fc886d75bc1440545f3c84459373541b566a0c83b1` |

Total: 42,585 rows across five files.

All five SHA-256 values match the files recorded in the prior source audit artifact from [run 46615079358](https://github.com/saeed92m/ztf-classifier/actions/runs/46615079358). The group-safe candidate in that audit therefore uses the same exact source bytes reverified by this snapshot run. Its status remains `READY_FOR_FEATURE_ADAPTER`, not training-approved.

**Limitations:** this job verified file bytes, Parquet row counts and schemas. It did not re-run the object-overlap audit. The previous raw audit found 42,585 rows, 42,583 unique source IDs, one duplicate within Train and one Train/Test source-ID overlap. The publisher's raw splits remain unsuitable as an accepted split. Use only the separately versioned group-safe derivative after its source IDs and split membership are revalidated. The paper's DR23 description and public preparation script's DR14 reference remain a scientific lineage discrepancy. This is not a permission blocker under the publisher-declared MIT terms for non-commercial research.

## 2. LEAVES DR1

Official NADC record: https://nadc.china-vo.org/res/r100962/?lang=en  
Download endpoint: https://nadc.china-vo.org/res/file_upload/download?id=47413  
Published terms: CC BY 4.0; Gaia DR3 variability-derived components separately display CC BY-NC 3.0 IGO. Both support the declared non-commercial research scope with attribution and component provenance.

- HTTP status: 200
- File size: 34,523,288 bytes
- SHA-256: `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`
- The SHA-256 matches the previous audit.

CSV summary:

- Header: `ID, Class, Band`
- Rows: 1,112,515
- Unique source IDs: 1,100,564
- Unique ID/Band pairs: 1,112,515
- Conflicting source IDs: 81
- Exact duplicate rows: 0
- Null IDs/classes: 0
- Bands: g 693,748; v 418,767

The file is an ID/Band table, not a one-row-per-object table. Its `g` and `v` bands are not equivalent to ZTF `g` and `r`. Do not merge the measurements without an explicit filter mapping and photometric compatibility analysis. A previous audit found 409 unparseable ASASSN-V designations; the snapshot job did not rerun that parser.

## 3. Decision

| Check | Result |
|---|---|
| Published terms and attribution recorded | PASS |
| StarEmbed pinned revision and five file hashes | PASS |
| LEAVES official NADC file hash | PASS |
| Parquet/CSV row counts and schemas | PASS |
| Raw StarEmbed split integrity | FAIL (previous audit) |
| LEAVES single-label cohort | NOT APPROVED (81 conflicts) |
| Physical identity | NOT ESTABLISHED |
| 15-class cohort coverage | NOT ESTABLISHED |
| Training/calibration/test approval | NOT GRANTED |

**Conclusion:** source terms and exact source-file provenance are now recorded and verified for these two label sources. This does not establish a scientifically accepted training cohort or complete Phase Alpha.
