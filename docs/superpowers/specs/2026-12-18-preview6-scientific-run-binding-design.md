# Preview 6 exact scientific-validation run binding

Date: 2026-12-18
Status: Implementation proposal for PR #431

## Intent

The Preview 6 Windows publication workflow must use a successful source-backed Scientific Validation run for the exact release commit. It must not infer scientific validation from ordinary pull-request checks, a heavy run on another branch, or an artifact name that no workflow produces.

The package release workflow must download only artifacts that the current Scientific Validation workflow actually uploads.

## Goals

- Require a Scientific Validation workflow run with workflow_dispatch, run_heavy=true, branch main, exact release SHA, completed status and successful conclusion.
- Require all three source-backed jobs and the three retained evidence artifacts produced by that workflow.
- Record run and artifact IDs, names, SHA-256 digests, and exact source revision in the runtime evidence manifest.
- Keep source evidence outside the public Windows release payload.
- Remove obsolete StarEmbed-specific artifact requirements from the package release workflow.
- Preserve the fail-closed 15-claim acceptance gate. This change does not add claim adapters or mark any worksheet claim accepted.

## Non-goals

- No new data acquisition or model training.
- No changes to v0.2.0, Preview 5.5, features, taxonomy, class order, thresholds, or scientific acceptance criteria.
- No release publication, tag mutation, or merge.
- No change to source-specific rights decisions or cohort approval.

## Approaches considered

1. Infer the latest successful run by SHA. Rejected because it can select the wrong run type or a run that did not execute heavy source-backed jobs.
2. Pass an explicit run ID and verify it against the GitHub API. Selected because it makes provenance unambiguous and allows the gate to verify job and artifact inventories.
3. Copy raw source artifacts into the release payload. Rejected because the public installer release does not need raw source rows and this would increase data-rights and distribution risk.

## Design

The Windows workflow receives an explicit scientific_validation_run_id for Preview 6 publication. The runtime evidence builder fetches the run, its jobs, and its artifacts. It rejects the run unless the run is successful, is a manually dispatched heavy run on main, and has the exact Windows release SHA. It also rejects missing, expired, empty, or unhashed source evidence artifacts.

The manifest records the validated run and its three artifact metadata records. Raw evidence stays in the source workflow's retained artifacts and is not copied into the installer payload.

The package release workflow downloads the three actual artifact names emitted by scientific-validation.yml. It restores the provenance probe and validates the expected DR24, ALeRCE, and frozen-reference evidence manifests. It does not require StarEmbed artifacts.

## Acceptance checks

- Unit tests reject wrong SHA, wrong branch/event, failed or skipped source jobs, and missing/expired/unhashed artifacts.
- Workflow contract tests require the explicit run ID and exact argument handoff.
- Workflow contract tests prove package release no longer expects nonexistent scientific-validation-heavy or StarEmbed files.
- CI, Python tests, lint, formatting, CodeQL, and Windows build smoke must pass on the final PR head.
- Preview 6 remains NO-GO while any of the 15 worksheet claims lacks accepted evidence.
