# DR24 sky-stratified 200-OID retrieval and QC audit

**Audit date:** 2026-12-08  
**Status:** PARTIAL SOURCE-BACKED EVIDENCE — NOT COHORT APPROVAL  
**Workflow run:** [47920364097](https://github.com/saeed92m/ztf-classifier/actions/runs/47920364097), attempt 1  
**Workflow:** `.github/workflows/phase-alpha-dr24-sky-sample.yml`  
**Branch:** `ci/heavy/dr24-sky-sample/v3-20261206`  
**Code commit:** `6080f703463c0e7fe2224f5f256a4b0a845162d4`  
**Artifact:** `dr24-sky-stratified-200-full-lightcurve-qc.zip`  
**Artifact ID:** `16112150153`  
**Artifact size:** 583,286 bytes  
**Artifact SHA-256:** `4be24aa8940889f18ced4bc71b821f9d1d7f3f73ff78f873f47b59f0665e7218`

## 1. Scope

This audit verifies one bounded, source-backed DR24 retrieval and its uploaded artifact. It does not approve a training cohort, physical-source identity, production QC policy, model inference, anomaly detection, or independent evaluation.

The workflow selected 200 OIDs from the DR24 HATS catalogue. It used a deterministic, spatially stratified design:
- HEALPix stratum order: 3.
- Selected strata: 200.
- Available strata: 619.
- Selected OIDs: 200.
- One OID per selected stratum.
- HATS partition order: 5; catalogue partitions: 2,532.
- Seed: 20261205.
- Sampling frame: `ngoodobsrel > 0`.
- Population-prevalence weights: none.
- Empty strata: 0.
- Failed strata: 0.

This is a bounded sky-stratified diagnostic sample. It is not a probability sample for estimating population prevalence. OIDs are catalogue identifiers, not confirmed unique physical sources.

Source:
- DR24 HATS catalogue URI: `s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats`.
- Data release: DR24.

Recorded runtime:
- Python 3.11.16.
- LSDB 0.5.0.
- hatsql 0.6.1.
- Dask 2026.1.1.
- PyArrow 23.0.1.
- Astropy 7.2.0.

Observed first-run timing from the GitHub job log:
- Sample generation started at 21:15:29Z.
- Full-lightcurve retrieval started at 21:44:46Z.
- Sample generation therefore took about 29m17s.
- Retrieval/QC and artifact upload took about 40m41s, with artifact upload finalized at 22:25:27Z.

## 2. Retrieval result

| Check | Result |
|---|---:|
| Requested OIDs | 200 |
| Returned OIDs | 200 |
| Retrieval batches | 20 / 20 |
| Epoch rows | 15,494 |
| Missing OIDs | 0 |
| Failed OIDs | 0 |
| Zero-epoch OIDs | 0 |
| Epoch-count mismatches | 0 |
| Filtercode/filterid mismatches | 0 |
| OIDs where `ngoodobsrel` exceeds returned payload rows | 0 |
| Rows filtered during retrieval/QC | 0 |

Epoch counts per OID:
- Minimum: 1.
- Median: 12.
- Maximum: 1,179.
- OIDs with one epoch: 48.
- OIDs with two or more epochs: 152.

The 15,494 epochs contain:
- FID 1: 4,221 rows.
- FID 2: 9,751 rows.
- FID 3: 1,522 rows.

An independent key check found zero duplicate rows for `(objectid, filterid, hmjd, fieldid, rcid)`.

## 3. Raw-preserving QC summary

No rows were removed. The following counts are diagnostic summaries of the returned payload.

| QC field | Count |
|---|---:|
| `catflags == 0` | 13,556 |
| `catflags != 0` | 1,938 |
| `catflags >= 32768` | 1,865 |
| `catflags < 32768` | 13,629 |
| Positive `magerr` | 15,471 |
| Zero `magerr` | 23 |
| Negative `magerr` | 0 |

All `catflags` values were finite integers. All `hmjd`, `mag`, and `magerr` values were finite. A diagnostic `catflags < 32768 and magerr > 0` mask would retain 13,626/15,494 epochs (87.94%). A strict `catflags == 0 and magerr > 0` mask would retain 13,553/15,494 epochs (87.47%).

These masks are not approved production policies. Their scientific effects and selection bias require separate validation. The workflow preserved the raw rows and flags.

## 4. Artifact integrity

The ZIP and internal payload hashes were independently recomputed after downloading artifact 16112150153. All hashes match the retrieval manifest.

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `dr24_sky_stratified200_sample.json` | 78,373 | `2e7e4b88a9370057f2ea7c4d669e13ee6913107572b26b7adbd87d7ee7a49650` |
| `dr24_lightcurve_payload_epochs.csv` | 1,522,389 | `0c4730e882523ca2a3cf090fcea2771d13468bcebe5c2942905aecbd7debdbd3` |
| `dr24_lightcurve_payload_summary.json` | 228,089 | `b4ea76b7a17291158a64a7c2f613db9396a7ebad79daa6124a1ae77812f7d744` |
| `dr24_lightcurve_qc_summary.json` | 312,969 | `870098f06a862db6e3294dab8f7ee7c3dd75a6947174efba59362f3519eb2b5c` |
| `dr24_sky_stratified200_retrieval_manifest.json` | 104,222 | `1857226e9a37dd20064e03136566428a498071ec25fe1ad40fbb77c3373c9402` |
| `dr24_retrieval_progress.json` | 9,354 | `f42c81b1325e2a7e674e9e9e5eae7ef252da5b688362a8d8875d96e48abd6bfa` |

Catalogue schema SHA-256 recorded by the manifest:
`2bcb2e0edb7e5c4dbfa2a810a8d50d05b3a5a01b35a9a23c5a51b3bafc79e4fd`.

The artifact manifest records the code revision, source release, runtime versions, sample manifest hash, and payload hashes. No raw lightcurve data was added to Git.

### Reproduce the internal hash check

Run this script against the downloaded ZIP artifact:

```python
import hashlib
import json
import zipfile

archive = "dr24-sky-stratified-200-full-lightcurve-qc.zip"

with zipfile.ZipFile(archive) as zf:
    manifest = json.loads(
        zf.read("dr24_sky_stratified200_retrieval_manifest.json")
    )
    for item in manifest["outputs"].values():
        payload = zf.read(item["path"])
        actual = hashlib.sha256(payload).hexdigest()
        assert actual == item["sha256"], item["path"]

    sample = zf.read("dr24_sky_stratified200_sample.json")
    actual_sample_hash = hashlib.sha256(sample).hexdigest()
    assert actual_sample_hash == manifest["sample_manifest_sha256"]
```

## 5. Same-commit repeat — attempt 2

**Workflow run:** [47920364097](https://github.com/saeed92m/ztf-classifier/actions/runs/47920364097), attempt 2  
**Retrieval job:** `147032737701`  
**Artifact ID:** `16114557677`  
**Artifact size:** 767,803 bytes  
**Artifact ZIP SHA-256:** `d223b9926a3dcb3f8b21faa17fd7c5cc0e974c1d49630df18e93458aa1e778a5`  
**Code commit:** `6080f703463c0e7fe2224f5f256a4b0a845162d4`

The second attempt completed retrieval successfully:

| Check | Attempt 2 |
|---|---:|
| Requested OIDs | 200 |
| Returned OIDs | 200 |
| Unique order-3 strata | 200 |
| Retrieval batches | 20 / 20 |
| Epoch rows | 21,375 |
| Missing OIDs | 0 |
| Failed batches | 0 |
| Zero-epoch OIDs | 0 |
| Epoch-count mismatches | 0 |
| Filtercode/filterid mismatches | 0 |
| OIDs where `ngoodobsrel` exceeds payload rows | 0 |
| Rows filtered | 0 |

Epoch counts per OID: minimum 1, median 8.5, maximum 1,243; 44 OIDs have one epoch and 156 have at least two.

Filter counts:
- FID 1: 5,382 rows.
- FID 2: 14,031 rows.
- FID 3: 1,962 rows.

Raw-preserving QC:
- 18,629 epochs have `catflags == 0`; 2,746 have nonzero `catflags`.
- 2,387 epochs have `catflags >= 32768`.
- All 21,375 HMJD, magnitude and magnitude-error values are finite.
- All 21,375 magnitude errors are positive; zero and negative magnitude errors: 0.
- Duplicate HMJD count: 0.
- No row filtering or production normalization was applied.

The repeat sample uses sample ID `ztf-dr24-equal-area-order3-200-seed20261205-canonical-partitions-v3`, seed `20261205`, 200 unique OIDs and 200 unique order-3 strata. Its OID-list SHA-256 is `791800b35badc86f798d8ba8ea6dc6c39905b2e3b4efeca9189da767ff3b43d7`; its selected-strata-list SHA-256 is `07b469bf5e5978dd616c3ee8e44a4a9ccf9ebd6cbdb51ada6b6c4336c8b36883`. The sample JSON SHA-256 is `6c70683311fb10ecced12439829bfaa671b0f07a7078fabe4631bfbb9aa28665`.

### Repeatability interpretation

The first attempt recorded 15,494 epochs and sample JSON SHA-256 `2e7e4b88a9370057f2ea7c4d669e13ee6913107572b26b7adbd87d7ee7a49650`. Attempt 2 recorded 21,375 epochs and a different sample JSON hash. The first attempt artifact is no longer available in the Actions artifact listing, so its OID-list and per-OID epoch-count fingerprints cannot be compared with attempt 2.

The sample JSON includes a creation timestamp, so a different full-file hash alone does not prove that the selected OIDs changed. However, the 5,881-epoch difference is material. It could reflect a different OID sample or a changed source response. The available evidence does not distinguish these explanations.

The Lightcurves HATS column-name SHA-256 also changed: attempt 1 recorded `2bcb2e0edb7e5c4dbfa2a810a8d50d05b3a5a01b35a9a23c5a51b3bafc79e4fd`, while attempt 2 recorded `9114cbba3b014cab91193e225bcdebf2f89878c10a1bab890dd9e683aa5a23f9` in its retrieval manifest. The attempt-2 value is the exact `catalog_schema.column_names_sha256` from the downloaded manifest. This is evidence that the remote catalogue schema view changed between attempts. It is a leading source-mutability hypothesis, not a proven explanation for the epoch-count difference. The first attempt's full column list is not retained in the audit document, so the schema change cannot yet be localized.

**Repeatability status: NOT VERIFIED.** Do not claim deterministic OID selection or identical DR24 retrieval. A third run using the same sampler code and seed has been started on a dedicated diagnostic branch. Compare its OID-list hash, selected-strata hash, per-OID row counts and payload hashes with attempt 2. Preserve any mismatch; do not average or conceal it.

## 6. Warnings and limitations

1. LSDB repeatedly warned that the estimated catalogue size was 8.0 GB. The first-run log contains 420 starts and 436 completions of the `Computing Catalog` progress bar, indicating repeated catalogue computations during sample generation. The bounded retrieval completed, but peak memory was not recorded; the warning is not evidence that 8 GB was allocated. Measure peak memory and inspect query/partition execution before increasing the sample size or running full-catalogue computations.
2. The sample is OID-level. It does not establish one OID per physical astrophysical source.
3. The sample has no population-prevalence weights. Do not use it to estimate class or transient prevalence.
4. `physical_identity_confirmed=false`.
5. `classification_status=NOT_EVALUATED`.
6. `model_inference_performed=false`.
7. The workflow's scientific status is `COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL`.
8. No approved Training, Validation, Calibration, or Independent Test cohort is produced.
9. This run does not approve a production catflags/magerr mask.
10. A repeat retrieval has completed, but exact OID-list equivalence is NOT_VERIFIED. Compare attempt 2 with the third diagnostic run before claiming retrieval reproducibility for WKS-01.

## 7. Next acceptance step

Compare the third diagnostic run with attempt 2. The sampler code and seed are unchanged; only workflow metadata was updated to trigger the run.

Compare:
- selected OID list and order-3 stratum list;
- sample seed and sample manifest hash;
- catalogue schema hash;
- per-OID payload row counts;
- raw epoch CSV hash;
- QC summary and payload summary hashes;
- missing/failure ledger;
- runtime and memory observations.

A repeat mismatch must be investigated. Do not average or conceal mismatches.

**Disposition:** This run is valid partial source-backed evidence. WKS-01 remains PARTIAL until the same-commit repeat passes and the separate identity, cohort, rights, and scientific gates are satisfied.
