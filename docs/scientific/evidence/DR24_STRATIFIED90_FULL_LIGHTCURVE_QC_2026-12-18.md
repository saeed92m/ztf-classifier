# DR24 stratified candidate full-lightcurve QC — 2026-12-18

## Run identity

- Workflow: `DR24 Stratified90 Full Lightcurve QC`
- Run: [50170283708](https://github.com/saeed92m/ztf-classifier/actions/runs/50170283708)
- Code revision: `27fdff013fd235ae59f8d476ab444e7774ef37b8`
- Artifact ID: `17169918219`
- Artifact SHA-256: `9e8995dcddcd36b0d846b750b723879aa230bf5c8c970c37a8c0789ed844ac28`
- Sample-content SHA-256: `f624a87c7a6b19b7a5d208b3fc92fde531103f616a83ad704ccea1ae2ae88a3a`
- Sample-manifest SHA-256: `e3d74baeae0350806031183224a278189c4e2285c23205d483ebfc1cc7fa082d`
- DR24 catalog schema SHA-256: `9114cbba3b014cab91193e225bcdebf2f89878c10a1bab890dd9e683aa5a23f9`

The downloaded ZIP digest was recomputed locally. It matched the Actions artifact digest.

## Retrieval result

| Metric | Result |
|---|---:|
| OIDs requested | 129 |
| OIDs returned | 129 |
| Completed batches | 13 / 13 |
| Batch attempts | 13 |
| Failed batches | 0 |
| Missing OIDs | 0 |
| Epoch rows | 52,347 |
| Epoch-count mismatches | 0 |
| Zero-epoch OIDs | 0 |
| Resumed batches | 0 |
| Total catalog query time | 661.161 seconds |

The retrieval completed in one pass. It did not test checkpoint restoration.

## Photometry and QC result

- CSV rows: 52,347 across 129 unique OIDs.
- Rows per OID: minimum 6, median 255, maximum 2,007.
- HMJD, magnitude and magnitude error: all finite.
- Magnitude error: all positive; no zero or negative values.
- Duplicate HMJD values: zero.
- Rows with `catflags == 0`: 45,715 (87.33%).
- Rows with nonzero `catflags`: 6,632 (12.67%).
- No row filtering was performed.
- Raw `HMJD`, `mag`, `magerr`, `clrcoeff` and `catflags` values were retained.

The `filtercode` field was absent. The empty filtercode/filterid mismatch list does not validate filter mapping.

## Critical sample-identity limitation

The manifest declares a parent sample of 90 entries, with 9 declared class strata of 10 each. The matched candidate list contains:

- 129 OID rows.
- 129 distinct DR24 OIDs.
- **41 distinct source IDs**, not 90.
- Multiple OIDs can map to one source. No physical-source identity is confirmed.

The source artifact referenced by the manifest is artifact `15459359384`. A direct GitHub artifact lookup returned HTTP 404. The candidate CSV hash `586fd71159409b95275446673ae8cf8f21addfdf1f89fe69d12aa1ebdb4309f1` and source-to-OID mapping therefore cannot be independently reverified.

## Snapshot and scientific limits

- `source_snapshot_consistency = NOT_ATOMIC_ACROSS_LIVE_BATCH_READS`.
- The retrieval used 13 separate live catalogue queries.
- The QC report is marked `diagnostic_only = true`.
- It does not confirm physical-source identity.
- It does not establish independent labels or an approved training cohort.
- It does not validate feature parity, model performance, calibration, abstention, anomaly detection or independent evaluation.
- It does not accept any WKS claim.

## Required follow-up

1. Recover or reconstruct the missing source candidate artifact and verify the source-to-OID mapping.
2. Resolve the 90-parent-entry versus 41-matched-source discrepancy.
3. Add a partial acquisition and resume test. A completed one-pass run is not checkpoint/restore evidence.
4. Execute the same workflow on the exact main revision.
5. Keep the result as diagnostic evidence until independent label and cohort checks pass.
