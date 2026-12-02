# ZTF Classifier API Developer Guide

**Document status:** Engineering reference for the current API implementation  
**API version:** `v1`  
**Scope:** Current FastAPI routes on the repository revision referenced by this guide  
**Important:** This guide does not declare the Preview 6 scientific workflow complete.

## 1. Start the local API

Install the project and its required dependencies in the supported Python environment. Then run:

```bash
ztf-classifier-api
```

The packaged entry point starts Uvicorn on `127.0.0.1:8000`.

The API binds to loopback by default. Do not expose it directly to a public network. Use a trusted reverse proxy, TLS, network controls and an explicit authentication configuration for any shared deployment.

FastAPI documentation is enabled by default:

- `/docs`
- `/redoc`
- `/openapi.json`

The application can be created with `docs_enabled=False` when the API is embedded.

## 2. Configuration

The API reads server-side environment variables. Request payloads cannot set server filesystem paths.

| Variable | Purpose | Default |
|---|---|---|
| `ZTF_API_REGISTRY_DIR` | Filesystem model registry | Not configured |
| `ZTF_API_DEFAULT_MODEL_VERSION` | Default model version | Not configured |
| `ZTF_API_OBSERVATION_CACHE_DIR` | Observation cache | `data/raw/alerce` |
| `ZTF_API_JOB_STORE` | Persistent job database | `data/jobs/jobs.sqlite3` |
| `ZTF_API_RESULT_STORE` | Persistent result database | `data/results/results.sqlite3` |
| `ZTF_API_STATE_PATH` | Application state file | `~/.ztf-classifier/settings.json` |
| `ZTF_API_KEY` | Optional Bearer key for `/v1/*` | Unset |
| `ZTF_SCIENTIFIC_REGISTRY_DIR` | Scientific registry | `configs/benchmarks` |
| `ZTF_SCIENTIFIC_EVIDENCE_DIR` | Scientific evidence directory | `reports/scientific_validation` |

### Authentication boundary

When `ZTF_API_KEY` is set, every `/v1/*` request must send:

```http
Authorization: Bearer <configured-api-key>
```

The API uses constant-time comparison for the key. It returns HTTP 401 and a `WWW-Authenticate: Bearer` header when the key is missing or invalid.

When `ZTF_API_KEY` is unset, the middleware does not require authentication. Therefore, an unset key is acceptable only for a local, trusted development environment. It is not an acceptable public deployment configuration.

The API adds these response headers:

- `X-Request-ID`
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: no-referrer`
- `X-Frame-Options: DENY`

The API process does not itself provide TLS termination or a general rate limiter.

## 3. Route reference

The following routes are present in the current `src/ztf_classifier/api/app.py` implementation.

### System and application state

| Method | Route | Purpose |
|---|---|---|
| GET | `/health` | Process liveness |
| GET | `/ready` | Service readiness |
| GET | `/v1/settings` | Read local application settings |
| PUT | `/v1/settings` | Update allowed application settings |
| GET | `/v1/scientific-validation` | Read the current scientific validation gate |

### Workspaces and exports

| Method | Route | Purpose |
|---|---|---|
| GET | `/v1/workspaces` | List workspaces |
| GET | `/v1/workspaces/active` | Read the active workspace |
| POST | `/v1/workspaces` | Create a workspace |
| POST | `/v1/workspaces/{workspace_id}/open` | Open a workspace |
| POST | `/v1/workspaces/operations` | Execute a workspace operation |
| GET | `/v1/workspaces/exports/{file_name}` | Download a workspace export |
| POST | `/v1/workspaces/exports` | Create a workspace export |

### Models, features and inference

| Method | Route | Purpose |
|---|---|---|
| GET | `/v1/model` | Read registered model metadata |
| GET | `/v1/features/backends` | List registered feature backends |
| POST | `/v1/predict` | Run inference on supplied feature rows |
| POST | `/v1/batch` | Run bounded batch inference on supplied feature rows |

`POST /v1/predict` and `POST /v1/batch` accept 1 to 10,000 feature records. The server resolves a registered model. The request cannot supply a filesystem path to a model artifact.

### Jobs and durable results

| Method | Route | Purpose |
|---|---|---|
| POST | `/v1/objects/{oid}/jobs` | Enqueue an object-analysis job |
| GET | `/v1/jobs` | List jobs |
| GET | `/v1/jobs/{job_id}` | Read job state |
| GET | `/v1/jobs/{job_id}/result` | Read the durable result for a completed job |
| GET | `/v1/results/{result_id}` | Read a durable scientific result |
| GET | `/v1/results/{result_id}/report` | Download a Markdown report |

### Catalog and object observations

| Method | Route | Purpose |
|---|---|---|
| GET | `/v1/catalog/results` | Query persisted scientific results |
| GET | `/v1/catalog/results.csv` | Export one bounded catalog page as CSV |
| GET | `/v1/objects/{oid}/results/latest` | Read the latest result for an object |
| POST | `/v1/objects/{oid}/analysis` | Run the current source-backed object-analysis workflow |
| GET | `/v1/objects/{oid}` | Read an object summary |
| GET | `/v1/objects/{oid}/observations` | Read normalized observations |

Catalog pages are bounded to at most 1,000 records.

### ZTF DR24

| Method | Route | Purpose |
|---|---|---|
| POST | `/v1/dr24/lightcurves` | Retrieve up to 10 native DR24 object IDs |
| GET | `/v1/dr24/objects/{objectid}/lightcurve` | Retrieve one native DR24 light curve |
| POST | `/v1/dr24/objects/{objectid}/features` | Compute experimental native DR24 features |

The DR24 batch request accepts 1 to 10 unique positive integer object IDs.

The DR24 feature route currently returns the experimental `ztf-dr24-native-feature-v1` schema. It preserves native DR24 time and photometry semantics. It processes one object ID, filter, field and quadrant at a time. It does not merge separate OIDs or infer physical-source identity.

**The DR24 feature route returns `classification_status: NOT_EVALUATED`. It does not run the Preview 6 classifier.**

The generic `POST /v1/objects/{oid}/analysis` route uses the configured ALeRCE observation source. It rejects `dr24_native` as a generic feature backend. Do not describe this route as an end-to-end DR24 classification workflow.

## 4. Error contract

Errors use a stable JSON envelope:

```json
{
  "code": "request_validation_failed",
  "message": "Request validation failed.",
  "request_id": "request-id",
  "details": []
}
```

The API has handlers for:

- Contract errors with a defined HTTP status.
- Pydantic request-validation errors (HTTP 422).
- Unexpected server errors (HTTP 500 with a safe message).

DR24 source acquisition failures return a source-specific error. The response states that no alternate source was used.

Use the returned `request_id` when reviewing server logs. Do not expose server filesystem paths or secrets in API responses.

## 5. Provenance and reproducibility

Inference responses include model provenance. Durable scientific results include a stable result ID, job ID, object ID, survey, model version, creation time and payload.

The API removes local filesystem path fields from serialized model provenance.

For every acceptance run, retain:

1. Request and response bodies with secrets removed.
2. Request ID and timestamps.
3. Model version and model artifact hash.
4. Dataset and feature-schema hashes.
5. Source and retrieval provenance.
6. API version and application commit.
7. Error responses and retry decisions.

Do not treat a successful HTTP response as scientific validation. The scientific gate and the release evidence must pass independently.

## 6. Current Preview 6 limitations

The following items remain separate acceptance requirements:

- An approved labelled training cohort and identity-adjudication evidence.
- A validated production QC policy.
- An approved DR24 feature schema for model training.
- XGBoost and LightGBM training and comparison on the approved cohort.
- Calibration and uncertainty evidence.
- Abstention and coverage-risk evidence.
- A distinct anomaly-detection evaluation.
- SHAP explanations from the Preview 6 model.
- Independent leakage-aware evaluation.
- API parity with the complete validated GUI workflow.
- API authentication enabled for any non-local deployment.
- Clean-machine installation and end-to-end Park demonstration evidence.

This guide describes the current API boundary. It does not claim that these acceptance items are complete.
