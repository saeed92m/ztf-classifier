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

## Fixed-OID Lightcurves retrieval repeat — 2026-12-08

The fixed-manifest experiment is complete. It reuses the exact 200-OID manifest from attempt 2 and tests Lightcurves retrieval separately from Object Table sampling.

- Workflow run: [48102653872](https://github.com/saeed92m/ztf-classifier/actions/runs/48102653872)
- Workflow head: `75f6b66739c1de1db30d5665ef9699fbe71c2d7d`
- Artifact ID: `16190043949`
- Artifact ZIP size: 767,787 bytes
- Artifact ZIP SHA-256: `bef8ae766b120cb5ea4d9de91fd2daa291e80e45e491164b0672749e979ef959`
- Comparison artifact (attempt 2): `16114557677`
- Attempt-2 ZIP SHA-256: `d223b9926a3dcb3f8b21faa17fd7c5cc0e974c1d49630df18e93458aa1e778a5`

The two archives were downloaded and independently inspected.

| Metric | Attempt 2 | Fixed-OID repeat |
|---|---:|---:|
| Requested OIDs | 200 | 200 |
| Returned OIDs | 200 | 200 |
| Retrieval batches | 20/20 | 20/20 |
| Epoch rows | 21,375 | 21,375 |
| Missing OIDs | 0 | 0 |
| Failed batches | 0 | 0 |
| Zero-epoch OIDs | 0 | 0 |
| Epoch-count mismatches | 0 | 0 |
| Filtercode/filterid mismatches | 0 | 0 |
| `ngoodobsrel` greater than payload rows | 0 | 0 |

Additional byte-level comparison:

- Requested OID lists are identical.
- The sample manifest SHA-256 is identical: `6c70683311fb10ecced12439829bfaa671b0f07a7078fabe4631bfbb9aa28665`.
- The Lightcurves HATS column-name SHA-256 is identical: `9114cbba3b014cab91193e225bcdebf2f89878c10a1bab890dd9e683aa5a23f9`.
- All 200 per-OID canonical payload SHA-256 values match.
- The sorted OID-to-payload-hash mapping fingerprint is identical: `498fe464c0cefa5e859b15621cfb1682ff9d6bb4e7393cf1c68f4303322a411b`.

**Fixed-OID Lightcurves retrieval repeatability: PASS for this 200-OID manifest and these two retrievals.** This does not establish Object Table sampling repeatability or immutable DR24 partition contents.

## Root-cause finding in LSDB 0.10.4

The exact LSDB `v0.10.4` source was inspected at [`src/lsdb/catalog/dataset/healpix_dataset.py`](https://github.com/astronomy-commons/lsdb/blob/v0.10.4/src/lsdb/catalog/dataset/healpix_dataset.py#L898-L968), especially lines 921–968.

Its `random_sample(n, seed)` method calls `random.seed(seed)`, then uses `numpy.random.multinomial` and pandas `DataFrame.sample(frac=...)` without passing a seeded `random_state`. The seed therefore does not control the row-selection operations used by this method. This is consistent with the zero-overlap source-backed result.

This identifies a defect in the sampler's use of the LSDB API. It does not prove that remote HATS partition contents were immutable. The fixed-OID comparison shows that the Lightcurves payloads were stable for the pinned OIDs.

## Corrective implementation — pending validation

PR #385 now contains a candidate v4 sampler at head `26fb7cdeda2c6f9a2d4974b52c8d5359d0f7051b`. It replaces the LSDB random sampler with a SHA-256 rank over exact OIDs and records a canonical fingerprint and row count for each selected Object Table partition.

The v4 code, regression tests, QC schema support and dedicated source-backed workflow are not yet validated. Require:
1. Exact-head contract tests and CI to pass.
2. Two source-backed runs of the same v4 commit and environment.
3. Identical selected OID lists, selected partitions and per-partition content fingerprints.
4. Complete retrieval accounting and retained artifact hashes in both runs.

Until those checks pass, **Object Table sampler repeatability remains NOT_VERIFIED; WKS-01 remains PARTIAL.** Do not promote the sampler or WKS-01 to PASS.

This diagnostic does not confirm unique physical sources, label correctness, population prevalence, a training cohort, model performance, calibration, or independent test validity.


## v4 exact-head contract checks — 2026-12-08

Current v4 branch head: `26fb7cdeda2c6f9a2d4974b52c8d5359d0f7051b`.

- Dedicated source-backed workflow [48125748561](https://github.com/saeed92m/ztf-classifier/actions/runs/48125748561): the contract-test job passed **28 tests in 0.33 seconds**. The separate DR24 sample-and-QC job is still running; no v4 live-source sample result is available yet.
- CodeQL [48125748463](https://github.com/saeed92m/ztf-classifier/actions/runs/48125748463): PASS.
- Product Scope Audit [48125748577](https://github.com/saeed92m/ztf-classifier/actions/runs/48125748577): PASS.
- Scientific Validation [48125748934](https://github.com/saeed92m/ztf-classifier/actions/runs/48125748934): benchmark/lifecycle contract job PASS. Source-backed provenance, immutable-reference and DR24 acquisition jobs were SKIPPED; this is not scientific validation.
- CI Format Check [48125748603](https://github.com/saeed92m/ztf-classifier/actions/runs/48125748603): Ruff format step PASS; the overall workflow had not completed at the observation time.

These checks do not establish live DR24 sampling repeatability. The v4 sampler remains NOT_VERIFIED until the first source-backed run and a second same-commit run produce identical OID lists and partition fingerprints.
