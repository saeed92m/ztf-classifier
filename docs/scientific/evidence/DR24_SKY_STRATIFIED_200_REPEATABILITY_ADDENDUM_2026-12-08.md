# DR24 200-OID repeatability addendum — 2026-12-08

This addendum supersedes the earlier statement that the third run was still in progress.

## Third source-backed run

- Workflow run: [48078531950](https://github.com/saeed92m/ztf-classifier/actions/runs/48078531950)
- Head commit: `cbd88c905871871182ba82a73ea375f537084ede`
- Artifact ID: `16179772918`
- Artifact ZIP SHA-256: `b0f66f9af6287279a29bc9ec8e2027077842e035801ec9b586048eec4b00cae6`
- Sample manifest SHA-256: `88bbaf1fa07f34227fed295ac6ed63a36e76a327aec306c58365d42f823e2b61`
- Sample OID count: 200
- Retrieved epochs: 26,607
- Retrieval batches: 20/20
- Returned OIDs: 200/200
- Missing OIDs: 0
- Failed batches: 0
- Zero-epoch OIDs: 0
- Epoch-count mismatches: 0
- Filtercode/filterid mismatches: 0
- `ngoodobsrel` greater than payload row count: 0

## Direct comparison with attempt 2

Both attempts used:
- sample size 200;
- seed 20261205;
- sample schema v3;
- Python 3.11.16;
- LSDB 0.10.4;
- pandas 2.3.3;
- the same sampler source blob SHA: `148cc27d622e3b347fbb3f637fe5ab72db19cc71`;
- the same 619 available order-3 strata;
- the same 2,532 HATS partition list;
- the same catalogue schema SHA-256: `8cb49b5d90cc6df36c306daf08be4aa0402a19de17c2a55058e99064336541f5`;
- the same partition-pixel list SHA-256: `2aee2d323059a7c385359965ed7b97487ed70324cd4a91c2e049c77e1da15cb6`;
- the same available-strata SHA-256: `c8aac5633fbefe7d1067609c3ed19ba9959ec7717f8a6304a9c2d0a014143486`.

Observed comparison:

| Metric | Attempt 2 | Attempt 3 |
|---|---:|---:|
| Selected OIDs | 200 | 200 |
| Selected order-3 strata | 200 | 200 |
| Same selected strata | — | 200/200 |
| Same selected HATS partition per stratum | — | 200/200 |
| OID overlap | — | 0/200 |
| Epoch rows | 21,375 | 26,607 |
| Missing OIDs | 0 | 0 |
| Failed batches | 0 | 0 |

The selected strata and selected HATS partitions match exactly. The selected OID list has **zero overlap**. Therefore, the row selected inside each same partition changed between executions.

The third run is not an exact same-commit rerun: its workflow commit is `cbd88c905871871182ba82a73ea375f537084ede`, while attempt 2 used `6080f703463c0e7fe2224f5f256a4b0a845162d4`. The sampler source blob is identical in both commits. Do not label this a same-commit repeat.

## Interpretation

The current v3 rule uses `LSDB random_sample(n=1, seed=...)` after selecting the same partition. The real source-backed result shows that this seeded call did not produce the same OID in the same partition across runs.

The evidence does not yet distinguish:
1. a change in rows inside the remote HATS partition;
2. nondeterministic row selection in the LSDB/Dask execution path;
3. another remote-read or partition-materialization difference.

The current manifest does not contain a full canonical fingerprint of each selected partition's rows or S3 object version/ETag. Therefore, it cannot identify which explanation caused the changed OIDs.

**Repeatability: NOT VERIFIED.** Do not describe the v3 sampler as deterministic on the live DR24 source. Do not approve WKS-01. Keep the issue open until a reproducible source-row fingerprint or an independently deterministic selection method is implemented and tested. Do not restore the earlier full-partition scan without a bounded performance design; that approach exceeded 43 minutes in the prior experiment.

## Next engineering test

Use a fixed OID manifest from one completed run to repeat the Lightcurves retrieval. Compare exact OID lists, per-OID row counts, raw epoch payload hashes, catalogue metadata and schema hashes. In parallel, instrument selected Object Table partitions with content fingerprints or immutable object metadata. Keep source sampling and Lightcurves retrieval as separate reproducibility tests.

This diagnostic does not confirm unique physical sources, label correctness, population prevalence, a training cohort, model performance, calibration, or independent test validity.
