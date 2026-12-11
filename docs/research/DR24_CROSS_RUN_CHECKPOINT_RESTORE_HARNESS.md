# DR24 cross-run checkpoint restore harness

Status: **draft / isolated-branch push + manual dispatch / one-shot verification**.

This workflow exists to test a gap that unit tests cannot close: restoring the exact completed DR24 retrieval artifact in a separate GitHub Actions run, then proving that the retrieval code reuses every checkpoint without issuing another bounded OID retrieval query.

## Scope and safety

- It does not modify PR #402, the default branch, production data, model artifacts, or scientific acceptance rules.
- On the isolated test branch, a push that changes this workflow file triggers one bounded restore test using the pinned source run/artifact defaults. The path filter prevents ordinary documentation or cycle-record commits from starting another restore run.
- After the workflow is reviewed and merged to the default branch, it can also be manually dispatched there with explicit source run, artifact and commit inputs.
- It is pinned to PR #402 head `dd5a86da52e50aff15cacda2dd7d3e680f629f2e` and branch `ci/heavy/dr24-sky-sample/stable-hash-v6-repeat1-20261210`. It is not a general-purpose artifact restore service.
- It requires the source run to be successful, triggered by `push`, on the pinned branch and SHA, and to use `.github/workflows/phase-alpha-dr24-sky-sample.yml`.
- It verifies that the artifact belongs to the supplied source run, has the expected artifact name, is not expired, and records the same source SHA and branch.
- It restores only after rejecting absolute paths, traversal, symlinks, duplicate archive paths, excessive entry counts and uncompressed size above 1 GB.
- The artifact download handler strips GitHub authorization and cookie headers on cross-host redirects and rejects non-HTTPS redirects. This is required because GitHub redirects the authenticated artifact endpoint to signed external storage.
- The retrieval code independently checks sample identity, source schema, runtime, code revision and checkpoint hashes. The workflow additionally verifies 20 completed checkpoints and unchanged query counters after resume.
- Permissions are read-only: `contents: read`, `actions: read`. No PAT or repository secret other than the run-scoped `GITHUB_TOKEN` is required.
- Live DR24 reads are not an atomic catalog snapshot. A successful resume proves checkpoint reuse, not physical-source identity, training-cohort approval, model validity or Preview 6 acceptance.

## Dispatch inputs

1. `source_run_id`: successful source-backed run ID.
2. `artifact_id`: artifact ID produced by that run.
3. `expected_source_sha`: exact pinned SHA above.

For the current full source run, the candidate values are run `48599845646`, artifact `16437656004`, and the pinned SHA above. Use these only if GitHub confirms that the artifact remains available and the source run metadata still matches.

## Acceptance

PASS requires all of the following in the new run:

- Source run and artifact metadata match the supplied run ID, artifact ID, branch, workflow path and exact commit.
- The artifact contains the v6 sample, retrieval metadata, progress and retrieval manifest.
- Exactly 20 completed checkpoints are restored.
- The existing retrieval implementation reports `resumed_batch_count == 20`.
- `catalog_query_count` and `catalog_query_attempts` remain unchanged from the restored progress state.
- No batch fails and all checkpoint hashes pass the existing code validation.

A failed or skipped step is NOT PASS. Do not weaken checks to obtain a green workflow. This one-shot harness must be revised through a separate reviewed change if the source commit changes.
