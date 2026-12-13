# DR24 200-OID Full Light-Curve Retrieval Artifact Audit

**Audit date:** 2026-12-13  
**Disposition:** Supporting source-backed evidence; WKS-01 and WKS-03 remain PARTIAL / NOT ACCEPTED  
**Workflow run:** [48894577747](https://github.com/saeed92m/ztf-classifier/actions/runs/48894577747)  
**Run event / branch:** push / `ci/heavy/dr24-sky-sample/preview6-v6-evidence-20261212`  
**Code revision:** `d5870a51b08d4e24e83fec9083b858b01b9a547a`  
**Artifact:** [16585553685](https://github.com/saeed92m/ztf-classifier/actions/runs/48894577747/artifacts/16585553685)  
**Artifact ZIP SHA-256:** `461f4aa7d51176c27250f6adefb84a7a190ac79b3ef6c2e404c3cb6f5dd50fc7`

## 1. Scope

This audit inspects the downloaded workflow artifact and its source manifests, payload CSV, per-object summaries and QC summary. It verifies the recorded bounded DR24 acquisition and the integrity of the downloaded artifact.

It does not approve a labelled cohort, confirm physical-source identity, approve a production QC policy, validate model features, or establish classifier performance.

## 2. Source and sample provenance

- Source: IRSA ZTF DR24 Lightcurves HATS.
- Catalog URI: `s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats`.
- Sample ID: `ztf-dr24-equal-area-order3-200-seed20261205-canonical-arrow-ipc-hash-rank-v5`.
- Sampling design: equal-area HEALPix order-3 strata; 200 selected OIDs.
- Sample content SHA-256: `0c36e6cad2dfe40e78fb56e1f041570593dae3924596ba74dc1de9cef68a7aed`.
- Sample manifest SHA-256: `774db38743de8332dfdffa5ba609412e2d22309b0f50765e6ecd264e08199758`.
- Catalog schema SHA-256: `9114cbba3b014cab91193e225bcdebf2f89878c10a1bab890dd9e683aa5a23f9`.
- Retrieval method: bounded indexed query per batch with atomic checkpoints.
- Batches: 20 batches of 10 OIDs; 20 attempts; all 20 batches completed on the first attempt.
- Catalog query compute time: 2,888.932 seconds.
- Heavy acquisition job wall time: 91.15 minutes, based on the GitHub job timestamps.

## 3. Retrieval results

| Check | Result |
|---|---:|
| Requested OIDs | 200 |
| Unique requested OIDs | 200 |
| Returned OIDs | 200 |
| Unique returned OIDs | 200 |
| Ordered requested/returned lists | Identical |
| Missing OIDs | 0 |
| Failed batches | 0 |
| Zero-epoch OIDs | 0 |
| Epoch rows | 21,365 |
| Duplicate CSV rows | 0 |
| Duplicate HMJD values within OID | 0 |
| Epoch-count mismatches | 0 |
| Filter-code / filter-ID mismatches | 0 |
| OIDs with an Objects Table good-observation count above payload rows | 0 |

The CSV contains 21,365 rows and 200 unique OIDs. The payload includes the three DR24 filters: 95 OIDs tagged `zr`, 60 tagged `zg`, and 45 tagged `zi`. The rows span 185 field IDs and 62 readout-channel IDs.

Epoch counts vary substantially: minimum 1, median 8.5, mean 106.825 and maximum 1,489 epochs per OID. This is a bounded diagnostic sample, not a population-weighted light-curve sample.

## 4. Payload and QC diagnostics

The downloaded payload has nine source-native columns:

`objectid`, `filterid`, `fieldid`, `rcid`, `hmjd`, `mag`, `magerr`, `clrcoeff`, `catflags`.

The inspected payload reports:

- No non-finite HMJD, magnitude or magnitude-error values.
- No zero or negative magnitude errors.
- 19,720 rows with `catflags = 0`.
- 1,645 rows with non-zero `catflags`; 94 of the 200 OIDs have at least one such row.
- The sum of the Objects Table `ngoodobsrel` values is 19,720 and matches the diagnostic strict-clean count for every OID.
- No row filtering was performed. Raw values were retained.

These are artifact-level consistency observations. They do not approve the `strict_clean` policy or any other production selection rule.

## 5. Artifact integrity

The SHA-256 of the downloaded ZIP was independently computed and matches the GitHub artifact digest:

`461f4aa7d51176c27250f6adefb84a7a190ac79b3ef6c2e404c3cb6f5dd50fc7`.

| Artifact file | SHA-256 |
|---|---|
| `dr24_retrieval_run.json` | `2c8cd123d9b0b417c108d40a4192ed3f2f7ae841d3eb4c31361b43671762750e` |
| `dr24_retrieval_progress.json` | `7457a0952d6d765b1f3d9dde0294dab73f89d7ec381f78852b2485f200bc13ba` |
| `dr24_sky_stratified200_retrieval_manifest.json` | `9696cb0a6aa9b2aa5b65dc9792aada63db1100e92786a7ed2f1cadb41a1e0b91` |
| `dr24_sky_stratified200_sample.json` | `774db38743de8332dfdffa5ba609412e2d22309b0f50765e6ecd264e08199758` |
| `dr24_lightcurve_payload_epochs.csv` | `5c61ed8e40310896b2ce3729fbff195dad36d1b9bf53f3feb39ac72b61235428` |
| `dr24_lightcurve_payload_summary.json` | `3bc1041cf6a75c4f2a5cc10680b8c20d9606687ba09fdc7400c7b544565eaebe` |
| `dr24_lightcurve_qc_summary.json` | `fa0bc4a8ceed142762496b040fce7fe5e2f3cd3fb1deb52861c322a0bb3c586a` |

## 6. Limitations

1. **Not exact-head PR evidence.** The artifact was produced by code revision `d5870a51...`. The reviewed PR #402 head is `de1a5ed88041e69345c2aa43f9db5e487dafcd86`. The revisions differ. This run supports WKS-01/WKS-03 but does not pass exact-head acceptance.
2. **Live source reads were not atomic.** The retrieval manifest declares `source_snapshot_consistency=NOT_ATOMIC_ACROSS_LIVE_BATCH_READS`. The 20 batches may observe different live catalog states.
3. **Physical identity is not confirmed.** The sample manifest records `physical_identity_confirmed=false`.
4. **No labelled cohort.** The sample has no approved labels, source-group adjudication or leakage-safe split.
5. **No inference.** `model_inference_performed=false` and `classification_status=NOT_EVALUATED`.
6. **No production QC.** The QC report is diagnostic only and explicitly records `row_filtering_performed=false`.
7. **No checkpoint-restore acceptance.** The run completed from fresh retrieval; it does not prove cross-run restore behavior.

## 7. Resource use

The full retrieval job ran for 91.15 minutes. Do not repeat this heavy acquisition without explicit owner approval for the GitHub Actions budget. A shorter exact-head diagnostic may be considered only after its expected resource use is known.

## 8. Acceptance disposition

This run verifies that one bounded 200-OID DR24 diagnostic retrieval completed and that its downloaded payload and manifests are internally consistent. It does not complete WKS-01 or WKS-03 because it is not tied to the current PR head or the installed application workflow, and its source reads are not atomic.

WKS-01 remains PARTIAL. WKS-03 remains PARTIAL. WKS-02 remains BLOCKED. Preview 6 remains NO-GO.
