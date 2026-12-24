# DR24 Partial Checkpoint Recovery — Evidence Record

Date: 2026-12-11  
Pull request: [#403](https://github.com/saeed92m/ztf-classifier/pull/403)  
Workflow run: [48761767133](https://github.com/saeed92m/ztf-classifier/actions/runs/48761767133)  
Source run: [48599845646](https://github.com/saeed92m/ztf-classifier/actions/runs/48599845646)

## Result

**PASS — partial checkpoint recovery for the tested completed-batch case.**

The workflow started from the pinned source artifact, removed only batch 2 and its completed-progress entry in a temporary extraction, then resumed the pinned acquisition revision.

- Source code revision: `dd5a86da52e50aff15cacda2dd7d3e680f629f2e`.
- 19 of the 20 source checkpoint hashes were preserved exactly.
- The missing batch 2 was queried once and produced a valid checkpoint.
- `resumed_batch_count = 19`.
- Catalog query count and attempt count increased from 20 to 21.
- Final checkpoint count: 20; all checkpoint files passed SHA-256 verification.
- Requested/returned OIDs: 200/200; missing OIDs: 0.
- Failed batches: 0.
- Epoch rows: 21,365.
- Batch size remained at most 10.
- QC reported zero epoch-count mismatches, zero filtercode/filterid mismatches, zero zero-epoch OIDs, and no row filtering.

## Artifact verification

The source artifact was downloaded and inspected independently.

- Source artifact ID: `16437656004`.
- Source ZIP SHA-256: `89d3d0b8eabb5ad97beaf5607d30fe477abb6fc772a64a10a7cce48290297f54`.
- Recovery artifact ID: `16509663244`.
- Recovery ZIP SHA-256: `a71344518ec7502cbad3af0e6fc71c6d4b39ac13dc1e1c8768ca15cc56725fe4`.
- The recovery artifact contains 27 files, including all 20 final batch checkpoint files.
- Direct comparison of source and recovery checkpoint manifests found 19/19 unchanged hashes for batches other than batch 2. Batch 2 has a new hash because it was re-queried.
- The recovery artifact's CSV contains 21,365 data rows.

## Exact-head engineering checks

The updated PR head triggered:
- [PR CI 48761777333](https://github.com/saeed92m/ztf-classifier/actions/runs/48761777333): all 8 jobs passed.
- [CodeQL 48761777170](https://github.com/saeed92m/ztf-classifier/actions/runs/48761777170): passed.
- [Scientific Validation 48761777211](https://github.com/saeed92m/ztf-classifier/actions/runs/48761777211): contract, lifecycle and local artifact-audit jobs passed. The three source-backed jobs were skipped because this was a pull-request event.
- [Product Scope Audit 48761777259](https://github.com/saeed92m/ztf-classifier/actions/runs/48761777259): passed.
- [Push CI 48761767091](https://github.com/saeed92m/ztf-classifier/actions/runs/48761767091): all 8 jobs passed.

## Scope and limitations

This result verifies one missing completed-batch checkpoint is re-queried once while the other 19 are reused. It does not test failed-batch retry. It does not establish an atomic DR24 catalogue snapshot, physical-source identity, a scientifically approved training cohort, model validity, or Preview 6 acceptance. The source retrieval remains diagnostic-only and uses separate live catalogue reads.

**Disposition:** partial checkpoint recovery is verified. WKS-01 remains PARTIAL / NOT_ACCEPTED overall. Preview 6 remains NO-GO. PR #403 remains Draft and unmerged pending review and the separate failed-batch retry test.
