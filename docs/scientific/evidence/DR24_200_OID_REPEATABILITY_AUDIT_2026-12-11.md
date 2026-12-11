# DR24 200-OID Same-Commit Repeatability Audit

**Date:** 2026-12-11  
**Disposition:** PASS for bounded sample selection and content-level retrieval repeatability; WKS-01 remains PARTIAL / NOT_ACCEPTED overall.

## Scope

This audit compares two attempts of the same GitHub Actions workflow run on the same project commit. It covers the deterministic 200-OID sample, 20 bounded light-curve retrieval batches, epoch payload, per-OID summaries, and QC output. It does not assess physical-source identity or approve a training cohort.

## Provenance

- Repository: `saeed92m/ztf-classifier`
- Workflow run: [48647511419](https://github.com/saeed92m/ztf-classifier/actions/runs/48647511419)
- Code revision for both attempts: `2e70aa4e6f6e7a2be6681b89d134c8a22b419a0d`
- Attempt 1 artifact: [16463290183](https://github.com/saeed92m/ztf-classifier/actions/runs/48647511419/artifacts/16463290183)
  - ZIP SHA-256: `e3ee3e283bc1664b70e200be51e89ab239789ee3458b67340dceb544d836718a`
- Attempt 2 artifact: [16472160197](https://github.com/saeed92m/ztf-classifier/actions/runs/48647511419/artifacts/16472160197)
  - ZIP SHA-256: `ee515e0b02c740f20f103107e5f9f864fb5e5fffe635e6e06d712072eecfd9fb`

Both workflow jobs passed in attempt 2: deterministic sample validation and source-backed DR24 retrieval/QC.

## Verified comparison

| Check | Result |
|---|---|
| OID count | 200 in each attempt |
| Ordered OID list | Identical |
| Unique OIDs | 200 in each attempt |
| Sample content SHA-256 | Identical |
| HEALPix order-3 strata | 200 unique in each attempt |
| Retrieval batches | 20 in each attempt |
| Maximum OIDs per batch | 10 |
| Returned OIDs | 200 in each attempt |
| Missing OIDs | 0 in each attempt |
| Failed batches | 0 in each attempt |
| Epoch rows | 21,365 in each attempt |
| Epoch CSV | Byte-identical |
| Payload summary JSON | Byte-identical |
| QC summary JSON | Byte-identical |
| Batch records | Identical after excluding retrieval timestamp and query-duration fields |

### Stable content hashes

- Sample content SHA-256: `e6e396f49e5fe7b81099f377b322ad872dcf6885c051b2a35dd867b03ee63f87`
- Epoch CSV SHA-256: `5c61ed8e40310896b2ce3729fbff195dad36d1b9bf53f3feb39ac72b61235428`
- Payload summary SHA-256: `3bc1041cf6a75c4f2a5cc10680b8c20d9606687ba09fdc7400c7b544565eaebe`
- QC summary SHA-256: `fa0bc4a8ceed142762496b040fce7fe5e2f3cd3fb1deb52861c322a0bb3c586a`

The sample manifest differs only in `created_at_utc`. The two retrieval manifests differ in expected run-specific fields, including timestamps, query durations, checkpoint hashes, and the sample-manifest SHA-256. These differences do not alter the stable sample-content digest or the scientific payload files.

## QC facts

Both attempts report:
- 200 requested and returned OIDs.
- 21,365 epoch rows.
- No missing OIDs, failed batches, zero-epoch OIDs, epoch-count mismatches, filtercode/filterid mismatches, or duplicate HMJD values.
- No epoch-row filtering.

The payload remains raw diagnostic data. No production quality selection, normalization, calibration, training, or inference was performed.

## Version contract clarification — 2026-12-11

The implementation uses three independent version namespaces. They identify different contracts and must not be forced to share one version number:

| Identifier | Current value | Contract it versions | Compatibility rule |
|---|---|---|---|
| `schema_version` | `dr24-sky-stratified-200-lightcurve-sample-v6` | Serialized sample-manifest structure and field semantics | Change only when the manifest schema changes. |
| `sample_id` recipe tag | `canonical-arrow-ipc-hash-rank-v5` | Named end-to-end sampling recipe: canonical partition ordering, seeded selection, SHA-256 OID ranking, and selected-partition Arrow IPC fingerprinting | Change only when the sampling recipe changes in a way that should create a distinct sample identity. |
| OID ranking-key prefix | `ztf-dr24-sample-v4` | Hash domain separator used in `SHA256(prefix + seed + OID)` | Keep fixed to preserve existing OID ranking. A change alters ranking and requires a new, separately audited sample. |

The manifest schema, recipe tag, and hash-domain prefix are separate version axes. Their numeric suffixes do not imply a shared release sequence or direct version equality.

The code now names these values as separate constants and the regression suite pins each value. This is a contract clarification only: it preserves the emitted schema value, sample ID, ranking prefix, OID order, and existing content hashes. It does not regenerate or replace historical evidence.


## Limitations and acceptance

- The source is read through separate live batches. The runs do not establish an atomic catalogue snapshot.
- ZTF OIDs are not confirmed unique astrophysical-source identities.
- This is a bounded diagnostic sample, not a probability-weighted population sample.
- No training cohort, model validity, scientific classification, or production QC policy is approved.
- Cross-run checkpoint restoration remains a separate acceptance test. These two attempts are independent fresh retrievals, not a restore test.

**Final disposition:** same-commit sample and payload content repeatability is verified for this fixed 200-OID DR24 diagnostic. WKS-01 remains PARTIAL / NOT_ACCEPTED overall. Preview 6 remains NO-GO.
