# LEAVES DR1 — Official Label File Snapshot Evidence

**Execution:** 2026-12-08  
**Workflow:** [Scientific Validation run 48014761798](https://github.com/saeed92m/ztf-classifier/actions/runs/48014761798)  
**Execution commit:** `047eb0043cfe70a83a6c43edc2b97e1a4369d2f4`  
**Artifact:** `phase-alpha-label-source-snapshot`, ID `16147815578`  
**Artifact ZIP SHA-256:** `21f213db2a87d388706199daa67a2ddaac699d45f965f9ea36cb1f9baf60bdcf`

## 1. File retrieval

- Publisher record: https://nadc.china-vo.org/res/r100962/?lang=en
- Download endpoint: https://nadc.china-vo.org/res/file_upload/download?id=47413
- HTTP status: 200
- File name: `LEAVES_labels_10classes.csv`
- File size: 34,523,288 bytes
- SHA-256: `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`
- Previous audit SHA-256: identical

**Result:** the exact official NADC file matches the hash from the previous audit.

## 2. CSV structure and counts

- Header: `ID, Class, Band`
- Rows: 1,112,515
- Unique source IDs: 1,100,564
- Unique ID/Band pairs: 1,112,515
- Exact duplicate rows after the first: 0
- Null IDs: 0
- Null class values: 0
- Conflicting source IDs: 81

Band counts:

| Band | Rows |
|---|---:|
| g | 693,748 |
| v | 418,767 |

Class counts:

| Class | Rows |
|---|---:|
| CEP | 2,455 |
| DSCT | 18,600 |
| EA | 77,356 |
| EB | 6,785 |
| EW | 336,875 |
| LPV | 5,095 |
| M | 19,168 |
| Non-var | 134,592 |
| ROT | 119,112 |
| RR | 840 |
| RRAB | 41,823 |
| RRC | 18,703 |
| SR | 331,111 |

The CSV is an ID/Band table, not a one-row-per-object table. The `g` and `v` bands are not equivalent to ZTF `g` and `r`. Do not merge the measurements without an explicit survey/filter mapping and photometric compatibility analysis.

## 3. Interpretation and limits

- File-level provenance is now verified against the official NADC download.
- The 81 conflicting IDs remain label-conflict cases. Keep them out of a single-label training cohort until a deterministic policy is documented.
- A previous audit found 409 unparseable ASASSN-V designations. This snapshot job did not re-run the coordinate/designation parser.
- The file hash and CSV counts do not prove physical identity with DR24 OIDs.
- The file's catalogue-derived labels are not independent spectroscopic truth.
- This source snapshot does not approve training, calibration or independent test splits.

## 4. Decision

- Official NADC file retrieval: **PASS**.
- Exact file SHA-256 matches previous audit: **PASS**.
- CSV schema and aggregate counts: **PASS**.
- Single-label cohort eligibility: **NOT APPROVED**.
- Physical identity and independent evaluation: **NOT ESTABLISHED**.

Raw source bytes were held in a temporary directory and removed after hashing and parsing. Only the compact manifest was uploaded.
