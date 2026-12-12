# ZTF Classifier API v1

## Scope

This contract is part of the v1 Web/API foundation milestone.

The API is the HTTP adapter around the existing application inference service. It does not own scientific inference logic, model artifact loading rules, feature semantics, or provenance construction.

## Server configuration

The server reads:

- `ZTF_API_REGISTRY_DIR`: filesystem model registry visible to the server.
- `ZTF_API_DEFAULT_MODEL_VERSION`: optional default registered model.
- `ZTF_API_KEY`: optional bearer credential protecting versioned `/v1/` endpoints when configured.

Clients never submit arbitrary artifact or registry filesystem paths.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Liveness |
| GET | `/ready` | Model-registry readiness |
| GET | `/v1/model` | Default model metadata |
| GET | `/v1/features/backends` | Registered scientific feature backend metadata |
| POST | `/v1/predict` | Synchronous inference |
| POST | `/v1/batch` | Synchronous multi-row inference |
| GET | `/v1/objects/{oid}` | Normalized object summary |
| GET | `/v1/objects/{oid}/observations` | Normalized observation stream |
| GET | `/v1/dr24/objects/{objectid}/lightcurve` | Raw, source-native DR24 light curve for one ZTF OID |
| POST | `/v1/dr24/lightcurves` | Bounded raw, source-native DR24 lightcurves for 1–10 OIDs |
| POST | `/v1/objects/{oid}/analysis` | Source-backed object analysis |
| POST | `/v1/objects/{oid}/jobs` | Durable analysis job submission |
| GET | `/v1/jobs` | Bounded durable analysis-job listing |
| GET | `/v1/jobs/{job_id}` | Durable analysis job state |
| GET | `/v1/jobs/{job_id}/result` | Canonical durable job result |
| GET | `/v1/results/{result_id}` | Durable result by stable ID |
| GET | `/v1/objects/{oid}/results/latest` | Latest durable result for an object |
| GET | `/v1/catalog/results` | Paginated scientific catalog query |
| GET | `/v1/catalog/results.csv` | Deterministic catalog CSV export |
| GET | `/v1/results/{result_id}/report` | Deterministic Markdown scientific report |
| GET | `/v1/workspaces` | List local desktop workspaces and active workspace ID |
| GET | `/v1/workspaces/active` | Return the active local desktop workspace |
| POST | `/v1/workspaces` | Create and activate a local desktop workspace |
| POST | `/v1/workspaces/{workspace_id}/open` | Activate an existing local workspace |
| POST | `/v1/workspaces/operations` | Persist a bounded DR24 query lifecycle event |
| POST | `/v1/workspaces/exports` | Persist a successful DR24 raw export and its SHA-256 |
| GET | `/v1/workspaces/exports/{file_name}` | Restore one saved JSON export from the active workspace |

OpenAPI is generated directly by FastAPI from the versioned HTTP schemas.

## Local desktop workspace endpoints

These endpoints support the standalone desktop preview. They store workspace manifests,
operation logs and JSON exports under the current user's application-data directory.
They do not change the browser-mode workspace or the scientific model registry.

A workspace must be created or opened before a DR24 query can be recorded. The
operation lifecycle is:

1. `POST /v1/workspaces/operations` with `status=RUNNING`,
   `operation_type=DR24_BATCH_QUERY`, `source=ztf_dr24_hats`, and 1–10 unique
   positive `requested_oids`.
2. On successful acquisition, submit `status=SUCCEEDED` with the complete
   `returned_oids` / `missing_oids` partition and one SHA-256 value for every
   returned OID.
3. On acquisition failure, submit `status=FAILED` and the requested OIDs as
   missing. No source substitution is allowed.
4. `POST /v1/workspaces/exports` stores the complete JSON export only after a
   successful operation. The response includes the file name, size, path, and
   SHA-256 digest.

`GET /v1/workspaces/active` and `GET /v1/workspaces` expose the last operation
and export metadata. A workspace reopen restores this recorded state. The
stored export remains a raw DR24 record; it does not represent normalized
features, model inference, or scientific validation.

## Prediction request

```json
{
  "model_version": "baseline_v0.2",
  "records": [
    {
      "oid": "ZTF17example",
      "feature_1": 0.123
    }
  ]
}
```

The production model currently requires its frozen feature schema. The HTTP boundary accepts row-oriented records and converts them to the application-layer DataFrame contract.

## Response guarantees

Responses preserve:

- selected model version and family;
- calibrated probabilities when available;
- conformal prediction-set diagnostics when available;
- OOD diagnostics when available;
- diagnostic availability/status;
- model provenance;
- warnings.

Internal filesystem paths are removed from public provenance responses.

## Error contract

Errors are JSON objects with:

- `code`: stable machine-readable identifier;
- `message`: safe human-readable message;
- `request_id`: echoed from `X-Request-ID` when supplied;
- `details`: structured validation details where applicable.

Initial error codes include:

- `model_not_configured`
- `model_registry_unavailable`
- `model_version_required`
- `model_not_found`
- `request_validation_failed`
- `empty_dataset`
- `inference_failed`
- `inference_result_invalid`

## UI/UX boundary

The future Scientific Analysis Workbench consumes this API contract. UI visual identity is intentionally not embedded here; typography, color system, density, chart styling, theme defaults, and branding remain presentation-layer decisions.


## Observation endpoints

- GET /v1/objects/{oid} returns an object summary derived from normalized observations.
- GET /v1/objects/{oid}/observations returns normalized ZTF photometry and acquisition provenance.

The endpoints use the existing ALeRCE acquisition adapter, Parquet cache, and strict light-curve normalization/QC contract. Observation responses preserve MJD, filter id, magnitude/error, corrected/raw photometry where available, coordinates, QC flags, and source provenance.

Server-side observation caching is configured with ZTF_API_OBSERVATION_CACHE_DIR. Clients cannot provide filesystem paths.


## Complete object analysis

- `POST /v1/objects/{oid}/analysis` runs the source-backed observation stream through the unified scientific feature engine and the explicitly selected registered production model.
- The response contains normalized observations, feature values and provenance, calibrated classification output, conformal/OOD diagnostics, model provenance, and source provenance.
- The model is selected by server-side registry version; clients cannot submit artifact filesystem paths.
- The workflow fails explicitly when observations cannot be acquired or validated; it does not fabricate scientific observations or features.


## Persistent analysis jobs

- `POST /v1/objects/{oid}/jobs` persists an analysis request and returns HTTP 202 with a durable job id.
- `GET /v1/jobs/{job_id}` returns the current durable state.
- The initial implementation uses SQLite and explicit states: `queued`, `running`, `succeeded`, and `failed`.
- Server configuration: `ZTF_API_JOB_STORE` selects the SQLite path; the default is `data/jobs/jobs.sqlite3`.
- Job persistence is deliberately separated from execution. A worker/orchestrator can claim queued jobs without changing the public API contract.

## Durable scientific results

Completed jobs persist their scientific payload through `ScientificResultStore`.

- `GET /v1/jobs/{job_id}/result` returns the canonical durable result for a completed job.
- `GET /v1/results/{result_id}` returns the same versioned result by stable result id.
- The result response includes `result_id`, `job_id`, object/survey/model metadata, schema version, creation time, and the persisted scientific payload.
- A queued or running job returns `job_result_not_ready` with HTTP 409.
- A missing result returns a stable 404 error.
- Server configuration: `ZTF_API_RESULT_STORE` selects the SQLite result database; the default is `data/results/results.sqlite3`.
- The job queue remains the lifecycle boundary; `ScientificResultStore` is the canonical scientific-history boundary.

### Latest durable object result

**GET** `/v1/objects/{oid}/results/latest?survey=ztf`

Returns the newest persisted scientific result for the object and survey. The endpoint reads only from the canonical `ScientificResultStore`; it does not execute inference. If no durable result exists, the API returns `404 scientific_result_not_found`.


## Scientific feature backend selection

Object-analysis and asynchronous job requests may provide:

- feature_backend: registered ScientificFeatureEngine backend name;
- feature_parameters: backend-specific deterministic parameters.

The default backend is native, preserving the frozen v0.2 42-feature contract. Backend selection is recorded in feature provenance and the durable result payload.


## Security boundary

When ZTF_API_KEY is configured, versioned API endpoints require Authorization: Bearer <key>. Liveness/readiness endpoints remain public for deployment probes. The API never returns the configured credential.

Every HTTP response receives an X-Request-ID. Clients may provide one; otherwise the server generates a UUID. The request ID is also included in stable API error envelopes.


## Native ZTF DR24 lightcurve endpoint

**GET** `/v1/dr24/objects/{objectid}/lightcurve`

This endpoint retrieves the native DR24 HATS lightcurve for one positive ZTF `objectid`. It is a bounded raw-acquisition interface. It is not the normalized observation stream used by the production v0.2.0 feature/model path.

Optional dependencies:

```bash
python -m pip install "ztf-classifier[dr24]"
```

The endpoint returns:
- schema version `ztf-dr24-native-lightcurve-v1`;
- the ZTF OID and native `filterid`, `fieldid`, `rcid`, `objra`, `objdec`, and catalog epoch count;
- raw nested epoch values: `hmjd`, `mag`, `magerr`, `clrcoeff`, and `catflags`;
- a canonical SHA-256 hash for each OID's epoch payload;
- acquisition provenance, requested/returned/missing OIDs, schema-column hash, and field interpretation notes.

The backend and batch HTTP route enforce a maximum of 10 unique positive OIDs per request and require the indexed `objectid` column. The single-OID GET route remains available. The batch POST body is `{"objectids":[123456,789]}`. Missing OIDs remain explicit in provenance; returned records are not grouped by astrophysical source.

### Scientific and identity boundaries

- `objectid` is a ZTF OID defined per filter, field, and quadrant. One astrophysical source can have multiple OIDs. This endpoint does not cross-match or merge them.
- `hmjd` remains heliocentric Modified Julian Date. The endpoint does not relabel it as geocentric MJD.
- `mag`, `magerr`, `clrcoeff`, and `catflags` remain source-native. No color correction or quality mask is applied.
- No DR24-to-ALeRCE photometric equivalence is asserted.
- The endpoint does not generate model features, run inference, or modify the frozen v0.2.0 baseline.
- Missing OIDs are reported. The backend does not fall back to ALeRCE or another source.

### Errors

- `422 dr24_objectid_invalid`: objectid is not a positive integer.
- `502 dr24_acquisition_failed`: indexed source acquisition or schema validation failed. No alternate source was used.

This endpoint remains an experimental raw-source interface until bounded live acquisition, source-backed regression, and downstream scientific normalization are independently validated.


### Bounded multi-OID raw acquisition

**POST** `/v1/dr24/lightcurves`

Request:

```json
{
  "objectids": [123456, 789]
}
```

The request accepts 1–10 unique positive integer OIDs. It rejects booleans, non-integer values, duplicates, zero, negative values, empty lists and lists longer than 10. The response preserves one record per returned OID and reports requested, returned and missing OIDs in provenance. It does not combine OIDs, infer astrophysical identity, normalize photometry, select quality epochs, generate features or run inference.

The endpoint is an acquisition convenience only. It does not change the scientific acceptance state.


## DR24 quality assessment

The raw DR24 lightcurve response includes a separate `qc_assessments` collection. Each assessment is keyed by OID and contains per-epoch diagnostic flags and counts under `ztf-dr24-raw-qc-diagnostic-v1`.

The assessment does not alter the `records[].epochs` raw payload. Its status is `DIAGNOSTIC_NOT_PRODUCTION_APPROVED`. It must not be used as an approved model-input mask or as evidence of scientific validation. See `docs/scientific/DR24_RAW_QC_ASSESSMENT_v1.md`.

## DR24 native feature analysis

`POST /v1/dr24/objects/{objectid}/features?quality_policy=strict_clean` runs the versioned `dr24_native` feature backend on one source-native DR24 OID.

Supported quality policies:
- `strict_clean`: `catflags == 0`.
- `likely_usable`: `catflags < 32768`.

The endpoint uses HMJD directly and native DR24 magnitudes. It does not convert HMJD, apply color correction, group OIDs, or fall back to ALeRCE. It returns `classification_status=NOT_EVALUATED`; it does not call a model. Response schema `ztf-dr24-feature-analysis-response-v2` includes `runtime_provenance` with the Python, operating-system, processor and numerical/source-access package versions used to produce the feature-output hash. The SHA-256 is an exact serialization hash, not a cross-platform numerical-equivalence criterion. See [DR24 Native Feature Analysis v1](../scientific/DR24_NATIVE_FEATURE_ANALYSIS_v1.md).

