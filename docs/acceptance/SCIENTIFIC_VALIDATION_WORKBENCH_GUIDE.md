# Scientific Validation Workbench — Operator Guide

**Status:** Source-provenance operation implemented for review. Benchmark execution remains separate.  
**Scope:** Preview 6 local Workbench.

## Run the source-provenance probe

1. Open **Scientific Validation** in the Workbench.
2. Select **Run source probe**.
3. Review the execution state.
4. Review the source reachability summary and saved report path.
5. Select **Refresh probe status** to reload the persisted report.

The operation contacts only the two fixed endpoints in the source-probe allowlist:

- ZTF DR24 release documentation endpoint.
- ALeRCE TAP capabilities endpoint.

The operation has a 30-second request timeout and a 5 MiB response limit per endpoint. It accepts no user-supplied URL, filesystem path, benchmark ID, or command.

## Evidence location

The API writes the report to the configured server-side path:

`scientific_evidence_dir/source_probe.json`

The Windows desktop runtime configures this directory under:

`%LOCALAPPDATA%\ZTFClassifier\reports\scientific_validation`

The API returns the relative report filename and a logical configured-directory label, not the machine's absolute path. The report is written through a temporary file and an atomic replacement. The Workbench can read the saved report after an application restart.

## Status meanings

| Status | Meaning |
|---|---|
| `NOT_RUN` | No source-probe report exists. |
| `RUNNING` | The current API process is executing the probe. |
| `SUCCEEDED` | The report was written and can be read. This does not mean every source is reachable. |
| `FAILED` | The latest execution could not complete or persist a report. |
| `INVALID_EVIDENCE` | A report exists, but it is not valid JSON with the required source list. |

The separate `source_status` field reports `REACHABLE`, `PARTIAL`, or `UNREACHABLE`. Execution success and source reachability are different results.

## Scientific boundary

This operation records source reachability, response metadata, retrieval time and response hashes. It does not:

- acquire a benchmark dataset;
- create or infer class labels;
- create an immutable benchmark evidence manifest;
- run a labelled benchmark;
- train or evaluate a model;
- establish independent ground truth;
- satisfy the product scientific release gate.

A successful source probe must not change `NOT_VERIFIED` to `PASS`. The gate continues to require valid benchmark manifests, immutable evidence, benchmark result reports, all required checks and complete provenance.

## Benchmark execution

This first Workbench operation exposes only the fixed source-provenance probe. The existing command-line validation and acquisition operations remain separate. The Workbench does not expose arbitrary source URLs, arbitrary local paths, or a benchmark execution control.

The installed registry currently lacks the required labelled DR24 cohort manifest. Do not create a substitute manifest or synthetic labels. Add a benchmark operation only after its source, data contract, bounds, evidence outputs and failure modes have a reviewed API contract and regression tests.

## Security and failure handling

- The API protects `/v1/` routes with the configured bearer token.
- A second source-probe request is rejected while another probe is running.
- Redirects must remain on the configured HTTPS host.
- Responses above 5 MiB are rejected.
- The API does not accept client-controlled paths or URLs.
- A failed run does not mark the product scientific gate as passed.


## Source-probe execution and recovery

The installed Workbench can queue the fixed, bounded source-provenance probe.

- `POST /v1/scientific-validation/source-probe` returns HTTP 202 and a job ID.
- `GET /v1/scientific-validation/source-probe` reports `QUEUED`, `RUNNING`, `SUCCEEDED`, `FAILED`, or `INTERRUPTED`.
- Execution state is persisted in `source_probe_status.json` under the configured `scientific_evidence_dir`.
- The report is written atomically to `source_probe.json` in that same directory. Its SHA-256 is stored with the successful job state.
- Both status endpoints verify that the report hash matches the current successful job. A failed or interrupted rerun cannot expose an old or unbound report as current evidence. Any report file that remains on disk is not presented as current evidence.
- API responses expose the relative file name, not the machine's absolute local path.
- If the application restarts while a job is queued or running, the next instance records `INTERRUPTED`. The operator can then start a new probe.
- A completed source probe proves endpoint reachability and response hashing only. It does not create a labelled cohort, validate a benchmark, or satisfy the scientific release gate.
- Benchmark execution remains unavailable when its immutable labelled dataset or required benchmark evidence is missing. The gate stays fail-closed.


The existing `GET /v1/scientific-validation` response keeps the original `source_probe` report shape for a current, hash-verified successful run. It returns `null` for that field while a probe is queued, running, failed, interrupted or invalid. The dedicated `GET /v1/scientific-validation/source-probe` endpoint reports the execution state. This prevents a previous report file from appearing as evidence for a failed rerun without changing the existing successful response contract.
