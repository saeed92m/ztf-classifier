# CPVS Membership Source Recheck — 2026-12-19

**Status:** Source metadata verified; archive bytes and object-level comparison not yet verified.  
**Tracking:** [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170)  
**Baseline:** Preserve v0.2.0. Do not change the selector, threshold, feature set, taxonomy or model.

## 1. Published parent catalogue

Zenodo record [10.5281/zenodo.3886372](https://zenodo.org/api/records/3886372) identifies the ZTF DR2 parent catalogue. Its description reports 781,602 periodic variables and identifies Table 2 as the ZTF Variables Catalog.

The record metadata declares:
- Access: open.
- Licence: CC-BY-4.0.
- Parent table archive: `Table2.txt.zip`.
- Size: 63,989,551 bytes.
- MD5: `24dd4cf138a2687901d64b2d029cc624`.
- `SourceID` is described as an internal table identifier. Its mapping to a ZTF OID or physical source identity is not yet verified.

The same Zenodo record also lists:
- `ztf2g.zip`: 753,721,838 bytes.
- `ztf2r.zip`: 881,495,303 bytes.
- `Table6.txt.zip`: 56,961,232 bytes.

The first membership/crosswalk comparison should download Table 2 only. The g/r photometry and Table 6 are not required for the initial ID comparison. Download them only if the root-cause analysis proves they are needed.

## 2. Published 730,184-object membership

Zenodo record [10.5281/zenodo.5764899](https://zenodo.org/api/records/5764899) identifies the published quality-selected set of 730,184 periodic transients and its SIMBAD cross-match.

The record metadata declares:
- Access: open.
- Licence: CC-BY-4.0.
- Archive: `Zenodo.zip`.
- Size: 186,371,469 bytes.
- MD5: `7fc6562d4208cbfa97366351984810e3`.

## 3. Bounded first acquisition

The first acquisition is limited to:

| Input | Exact bytes | Published MD5 |
|---|---:|---|
| Parent `Table2.txt.zip` | 63,989,551 | `24dd4cf138a2687901d64b2d029cc624` |
| Published `Zenodo.zip` | 186,371,469 | `7fc6562d4208cbfa97366351984810e3` |
| **Total** | **250,361,020** | — |

The acquisition helper now:
- checks the HTTP Content-Length when provided;
- stops if the streamed bytes exceed the pinned size;
- checks the final byte count;
- verifies the published MD5;
- records a project SHA-256;
- retries at most once per archive;
- writes only an evidence manifest to the retained workflow artifact.

The raw archives must not be committed to Git. The first run must inspect archive members and schema before any membership comparison. Do not assume that the parent Table 2 archive contains the full crosswalk until the downloaded bytes and columns are checked.

## 4. What this does not prove

The Zenodo metadata does not prove:
- that the retained 741,786-candidate list was generated from the same exact parent version;
- that every candidate can be mapped to a unique physical source;
- that the 730,184 published IDs are all present in the archive in the expected schema;
- the root cause of the 11,602 historical candidate-only objects;
- any selector threshold or filtering rule.

The current retained artifact still lacks the complete Table 4 membership rows and complete name-to-Seq crosswalk. The new archives may supply the missing inputs, but this must be verified from their contents.

## 5. Required next validation

1. Download both pinned archives through a bounded, approved workflow.
2. Verify exact byte sizes, MD5 values and project SHA-256 values.
3. Inspect member names, headers, encodings and row counts.
4. Preserve raw identifiers and create an explicit ZTF-name-to-Seq mapping with ambiguity states.
5. Compare the full candidate ID set with the full published membership set at object level.
6. Run the predeclared 100-object diagnostic and fixed 1,000-object sample, including members and non-members.
7. Calculate false positives and false negatives. Record every discrepant ID and provenance.
8. Download the parent photometry archives only if the membership comparison shows they are required to reproduce the selector.

**Decision:** Issue #170 remains open. The 11,602 discrepancy remains unexplained. No scientific fix is approved.


## 6. Bounded inventory workflow

A separate workflow is prepared at `.github/workflows/cpvs-membership-archive-inventory.yml`.

- Manual input: `run_cpvs_audit=true`.
- Dedicated branch trigger: `ci/heavy/cpvs-membership-audit/**`.
- Maximum job time: 45 minutes.
- Network inputs: only the two pinned archives listed above (250,361,020 bytes combined).
- Each archive: exact byte count, published MD5, project SHA-256, at most one retry.
- The workflow inspects ZIP member names and bounded header samples. It does not extract full data tables or compare membership yet.
- Raw archives are deleted before artifact upload. The retained artifact contains JSON metadata plus bounded first-line/header samples only; it does not contain the raw archives or full tables. It expires after seven days.
- The 1.63 GB parent g/r photometry archives are not part of this workflow.

The workflow has not been triggered. It becomes available after this review branch is merged. A successful inventory run will identify the actual member names and column headers. It will not, by itself, resolve the 11,602 discrepancy.
