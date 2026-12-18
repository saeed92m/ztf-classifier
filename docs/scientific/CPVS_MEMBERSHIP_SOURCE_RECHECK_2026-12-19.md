# CPVS Membership Source Recheck — 2026-12-19

**Status:** Prior full comparison found; retained evidence inspected; independent reproduction still required.  
**Tracking:** [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170)  
**Baseline:** Preserve v0.2.0. Do not change the selector, threshold, feature set, taxonomy or model.

## 1. Parent catalogue and crosswalk source

The parent ZTF DR2 catalogue source is [Zenodo 10.5281/zenodo.3886372](https://zenodo.org/records/3886372).

The pinned parent Table 2 archive is:
- File: `Table2.txt.zip`.
- Licence declared by the Zenodo record: CC-BY-4.0.
- Size: 63,989,551 bytes.
- MD5: `24dd4cf138a2687901d64b2d029cc624`.
- SHA-256 from the previous acquisition: `0f3ca5d4e71f674c38b3c08553c12cca0c32d2d31f776166ab29ce80a75cf138`.
- Published parent count: 781,602 rows.

The Zenodo record describes `SourceID` as an internal identifier used by the parent catalogue and its light-curve attachments. Its exact mapping to the ZTF name and to the VizieR `Seq` field must be verified from the downloaded Table 2 schema. Do not assume that `SourceID`, `Seq`, ZTF OID and astrophysical source identity are interchangeable.

## 2. Primary published membership reference

The primary reference used by the previous CPVS audit is **VizieR `J/ApJ/932/118/table4.dat`**, DOI [10.26093/cds/vizier/ba-x4-3p](https://doi.org/10.26093/cds/vizier/ba-x4-3p).

VizieR metadata reports:
- 730,184 records.
- Fixed-width record length: 63 bytes.
- Fields: `ZTF`, `ID`, `Class`, `RAdeg`, `DEdeg`, `Score`.
- The `ID` field is an internal catalogue identifier. The previous audit did not use it as the join key; it joined on the normalized ZTF object name.
- File: `table4.dat`.
- Source URL: `https://cdsarc.cds.unistra.fr/ftp/J/ApJ/932/118/table4.dat`.

The VizieR DOI metadata states **“Refer to CDS usage”** for rights. This is not an explicit CC-BY grant. The paper is open access, but that does not by itself establish commercial reuse or redistribution rights for the VizieR data file. Do not redistribute the table or use it commercially until the CDS terms are reviewed.

The paper reports 730,184 selected objects from 781,602 available periodic-variable light curves. Its stated detection thresholds are at least one 2.5-sigma detection in g and one 3-sigma detection in r. The published selection text does not state a filter on the parent-table mean magnitudes.

## 3. Secondary Zenodo archive — not the primary membership source

Zenodo [10.5281/zenodo.5764899](https://zenodo.org/records/5764899) contains a separate archive with:
- `1st_layer.csv`
- `2nd_layer.csv`
- `SIMBAD_ZTF_crossmatch.csv`

The record declares CC-BY-4.0. Its `Zenodo.zip` file is 186,371,469 bytes with MD5 `7fc6562d4208cbfa97366351984810e3`.

This archive is a secondary classification/cross-match source. Its object-level membership equivalence to VizieR Table 4 has not been verified. Do not substitute it for the primary reference.

## 4. Retained diagnostic artifact — direct inspection

I downloaded and inspected the existing GitHub Actions artifact:
- Run ID: `38635891449`.
- Artifact ID: `11935357767`.
- Size: 34,104,786 bytes.
- SHA-256: `346cd0a22d1490c9d3c5f6ff290ca2377e1c5458895c0c0d4b616b0708630c36`.

The artifact contains more evidence than the earlier inventory stated:

| File | Verified result |
|---|---|
| `selected.tsv` | 741,786 unique SourceIDs; SHA-256 `699ff34bcf8dd4b5043eed48384973cb5109fd86ca260f831a502097370238df` |
| `selection_diagnostics.json` | Full 11,602-object candidate-only list; SHA-256 `7e763d8804a57d75d1633d0a4089a4a6ac5aa40bb4695964d35e645b67ad5b61` |
| `parent_metadata.tsv` | 781,602 numeric data rows after excluding the header and separator; SHA-256 `3675b1274f73fcb15d47e7a780f194ef8fa335cd248c6ff53ea4f01559c86591` |
| `selected.tsv.diagnostic.json` | Candidate count and SNR/magnitude predicate; SHA-256 `7c6ae465f3316f1c9e547e56911abe63af709fc739434477f7fe62845201e965` |

The parent metadata export has a `Seq` range of 1–781604 and two missing values: `615171` and `615172`. Verify these gaps against the immutable Zenodo Table 2 archive.

The complete candidate-only list is in `candidate_only_all_objects`. The 25 IDs in `membership_audit.json` are only a short sample. The same artifact also contains a 100-object sample, but that sample contains candidate-only objects. It is not the required fixed sample from the full parent dataset.

## 5. What the previous full comparison reported

The retained `membership_audit.json` reports a full object-level comparison using:
- Published source: VizieR `J/ApJ/932/118/table4.dat`.
- Join key: normalized ZTF object name mapped through the parent Table 2 crosswalk.
- Table 4 internal `ID`: not used as the join key.

Reported counts:
- Parent mapping: 781,602.
- Candidate set: 741,786.
- Published membership: 730,184.
- Intersection: 730,184.
- Candidate-only: 11,602.
- Published-only: 0.
- Published names unmapped: 0.
- Duplicate published ZTF names: 0.

This confirms that a full comparison was performed in the previous run. However, the raw Table 4 bytes were not retained, and the raw Table 2 crosswalk ZIP was deleted after its checksum was recorded. The result is therefore not independently reproducible from the retained artifact alone.

## 6. Candidate-only diagnostics — correlation, not cause

The full 11,602-object diagnostic list shows:
- 11,585 objects have one or both parent-table mean magnitudes equal to zero or missing.
- 17 objects have both parent-table mean magnitudes nonzero.
- 11,470 have g mean magnitude zero/missing and r mean magnitude nonzero.
- 115 have g mean magnitude nonzero and r mean magnitude zero/missing.
- 14 have a zero parent `Ng` or `Nr` value.

The retained per-epoch selection diagnostic states:
`g SNR >= 2.5 AND r SNR >= 3.0 AND finite non-zero g/r magnitudes`.
It reports that the per-epoch magnitude-quality check removed zero SNR candidates.

A diagnostic filter requiring both *parent mean magnitudes* to be nonzero reduces the candidate-only count from 11,602 to 17. This is a strong correlation. It is not proof of the published selection rule. The paper does not state this parent mean-magnitude condition. **Do not add this filter.**

## 7. Bounded source-inventory workflow

The separate workflow is `.github/workflows/cpvs-membership-archive-inventory.yml`.

It will:
1. Download the retained candidate artifact from run `38635891449`.
2. Acquire the pinned parent `Table2.txt.zip` archive.
3. Acquire VizieR `table4.dat`, with a maximum size of 60,000,000 bytes, exactly 730,184 records and 63-byte records.
4. Verify the parent Table 2 SHA-256 against the prior run.
5. Inspect Table 2 member names and header samples, and verify the retained candidate and discrepancy evidence hashes.
6. Upload JSON evidence and bounded samples only. It deletes raw archives and the downloaded candidate artifact before upload.

Resource bounds:
- Parent Table 2 archive: 63,989,551 bytes.
- VizieR Table 4: maximum 60,000,000 bytes.
- Maximum external acquisition: 123,989,551 bytes.
- Retained candidate artifact: 34,104,786 bytes, downloaded from the same GitHub repository.
- Maximum job time: 45 minutes.
- At most two VizieR endpoints are attempted. Each HTTP request has a 120-second timeout.
- Raw archives and full tables are not retained in the uploaded artifact. Artifact retention is seven days.

The workflow has not been triggered. It becomes available after this review branch is merged.

## 8. Required next validation

1. Run the bounded source-inventory workflow.
2. Verify the exact Table 2 archive hash against the prior run and record the VizieR Table 4 size, MD5 and SHA-256.
3. Inspect the actual Table 2 schema and verify the `SourceID`/`Seq`/ZTF-name mapping.
4. Recompute the full membership comparison from the retained `selected.tsv`, Table 2 crosswalk and VizieR Table 4.
5. Record all 11,602 discrepant IDs, source names, mapping provenance and per-object diagnostics.
6. Run the predeclared 100-object diagnostic and a deterministic 1,000-object sample from the full 781,602-object parent population, including published members and non-members.
7. Recompute false positives and false negatives. Investigate the 17 residual objects from the unsupported mean-magnitude diagnostic.
8. Verify the two missing parent `Seq` values: 615171 and 615172.
9. Review CDS usage terms before any redistribution or commercial use.

**Decision:** Issue #170 remains open. The 11,602 discrepancy remains unexplained. No scientific fix is approved.
