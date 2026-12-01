# ZTF Classifier

A CPU-first Astronomical Data Analysis & Discovery Platform for Zwicky Transient Facility (ZTF) data, scientific feature generation, machine-learning and statistical analysis, uncertainty/OOD diagnostics, provenance, and discovery-oriented workflows.

## Project status

**Version:** v1.0.1
**Release:** `v1.0.1` (immutable)
**Status:** v1.0.1 software release is published and immutable. Windows Preview 5 remains the latest published desktop pre-release. Preview 6 implementation PR #329 is merged into `main`, but Preview 6 is not published. Preview 6 is a **partial Phase 1** DR24 feature-analysis demonstrator; it does not claim model classification or scientific model validation. The accepted labelled subset required by worksheet Phase 1 is not yet available.

## Preview 6 scope — 2026-12-01

Preview 6 is an experimental **partial Phase 1 DR24 feature-analysis demonstrator**, not a validated classifier. WKS-01–WKS-15 are internal traceability aliases; the official worksheet uses sections 2-4 through 2-10 and phases 4-1/4-2.

- **Release claims:** WKS-01, WKS-03, WKS-04, WKS-11, WKS-12, WKS-13 and WKS-15.
- **Development plan:** WKS-02, WKS-05–WKS-10 and WKS-14, under AP-02-140503 Section 2-10.
- The DR24 feature path returns `classification_status=NOT_EVALUATED`. It does not invoke a model.
- Worksheet Phase 1 is not complete because its required labelled subset has not been accepted.
- No labelled training cohort or StarEmbed model is included.
- Calibration, uncertainty, abstention, anomaly detection, SHAP and independent model evaluation are not claimed.
- The feature path analyses one OID and its native filter at a time. It does not group OIDs or infer physical-source identity.
- The installer is unsigned and checksummed. Hosted Windows runner tests do not replace target-machine acceptance.

See the [Preview 6 Release Scope Decision](docs/acceptance/PREVIEW6_RELEASE_SCOPE_DECISION_2026-12-01.md) and [Park Demonstrator Brief](docs/acceptance/PREVIEW6_PARK_DEMONSTRATOR_BRIEF.md).

The v0.2 software contracts and implementation define the following capabilities when the required compatible model artifacts and calibration state are available:

* light-curve acquisition and validation;
* feature extraction;
* multiclass classification;
* probability calibration;
* conformal prediction;
* out-of-distribution (OOD) scoring;
* historical and temporal evaluation;
* versioned model-artifact contracts and conditional production-inference interfaces, available only when an authenticated compatible model artifact and calibration state exist;
* single-object and batch inference interfaces.

The current benchmark contains **150 ZTF objects across 15 ALeRCE classes**. ALeRCE classifications are used as benchmark labels and are not treated as independent ground truth.

## Current delivery status — 2026-12-01

The active delivery objective is a Windows-installable laboratory demonstrator for the Science & Technology Park. Preview 6 is a candidate, not a published release or Park acceptance.

- Current audited main commit: `2a44dda717bd51eea4352f3dc974081a67cc9660`.
- Preview 6 implementation PR [#329](https://github.com/saeed92m/ztf-classifier/pull/329) is merged. Documentation and bounded-live-smoke workflow hardening are under review in [PR #343](https://github.com/saeed92m/ztf-classifier/pull/343).
- Exact-main CI: 843 passed, 14 skipped, 9 warnings; 82% coverage. CodeQL, Product Scope Audit and DR24 Workbench UI Contract passed.
- Scientific Validation parent workflow passed, but source-backed DR24/ALeRCE evidence, source-provenance acquisition and immutable historical-reference jobs were skipped. No scientific PASS is claimed.
- Windows candidate build and hosted install/launch/GUI/uninstall checks passed. The exact-main live DR24 smoke was not run in that build. The candidate artifact has valid checksums but no runtime evidence manifest.
- The DR24 feature path returns `classification_status=NOT_EVALUATED`; it does not invoke a classifier.
- The labelled cohort is not accepted. Model training, calibration, abstention, anomaly detection, SHAP and independent model evaluation remain incomplete.
- The original frozen v0.2.0 model artifact remains unavailable for independent authentication in accessible repository evidence (Issue #282). Do not substitute a lab artifact.
- The installer is unsigned. Park target-machine acceptance, distribution terms and third-party rights review remain open.

The full Phase 1 milestone in worksheet Section 4-1 is not complete because the accepted labelled subset is missing. Phases 2 and 3 are not complete. Phase 4 is partial: a workbench and documents exist, but the full accepted scientific workflow and software-registration preparation are not evidenced.

The frozen scientific baseline v0.2.0 and Windows Preview 5 remain unchanged. A passing engineering workflow does not establish scientific validity or release acceptance.

See [the current handbook](docs/HANDBOOK_UPDATED_v3.1.md), [status ledger](docs/PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-11-29.md), [Park execution roadmap](docs/roadmap/PLATFORM_EXPANSION_ROADMAP.md), and [scientific validation audit](docs/acceptance/PREVIEW6_SCIENTIFIC_VALIDATION_AUDIT_2026-12-01.md).

## Product direction

ZTF Classifier is evolving from a research classifier into a broader astronomical data analysis platform. The public repository documents implemented interfaces, supported workflows, scientific contracts, and user guidance. A limited Park delivery roadmap and evidence ledger are published for traceability. Full internal governance, detailed decisions and operational knowledge are maintained in the private project workspace.

See [the technical architecture](docs/architecture/ARCHITECTURE_v0.3.md) for the public architecture reference.


## Scientific objective

The project investigates whether public ZTF light curves can be used to construct a reproducible CPU-oriented classifier that provides:

* multiclass object classification;
* class probabilities;
* calibrated confidence estimates;
* set-valued predictions through conformal prediction;
* anomaly / out-of-distribution scores;
* reproducible historical and temporal evaluation.

The intended long-term system is designed for scalable transient and variable-source screening without requiring the full ZTF DR24 archive to be downloaded locally.

## Data strategy

The project uses targeted ZTF light-curve retrieval rather than downloading the complete DR24 catalog.

The benchmark dataset was acquired through the ALeRCE ZTF interface and cached locally as per-object Parquet light curves.

The pipeline is designed around targeted and lazy data access so that the full DR24-scale data volume is not required for development or experimentation.

## Benchmark dataset

Frozen v0.2 ALeRCE reference-label feature set:

* Objects: **150**
* Classes: **15**
* Objects per class: **10**
* Label source: **ALeRCE**
* Light curves: **ZTF**
* Bands: **g and r where available**
* Labels: weak / reference labels, not independent ground truth
* Stored `label_probability`: 0.5000–0.5022; no object reaches the configured 0.90 primary threshold because the historical reconstruction uses the 0.50 fallback.
* The processed 150-object feature table is present, but the raw ALeRCE cache and declared input manifest are absent. Full source-to-feature reconstruction is not reproducible from the repository alone.
* Use this table only for weak-label development and reference-label agreement experiments. Do not treat its metrics as astrophysical accuracy.

Classes:

* SNIa
* SNIbc
* SNII
* SLSN
* QSO
* AGN
* Blazar
* CV/Nova
* YSO
* LPV
* E
* DSCT
* RRL
* CEP
* Periodic-Other

## Feature engineering

The frozen v0.2 model uses **42 features**.

Feature groups:

1. Cross-band features
2. Observation-quality features
3. Periodicity features
4. Photometric-level features

The frozen feature definition is stored in:

```text
reports/tables/final_feature_set_v0.2.parquet
```

## Model and calibration

The production model contract identifies the frozen v0.2 model configuration. The original production artifact must be recovered and independently authenticated before production use; see Issue #282. Code support for an artifact format does not prove that the original artifact is available.

The expected production artifact manifest includes:

* model configuration;
* trained classifier;
* preprocessing state;
* feature schema;
* probability calibration;
* provenance information;
* conformal prediction diagnostics;
* OOD diagnostics and production OOD model.

The application contains support for artifact schema **1.1** and compatibility handling for schema **1.0**. This schema support does not establish that the original frozen schema-1.0 production artifact has been recovered.

## Conformal prediction

The v0.2 contract defines conformal diagnostics calibrated from held-out predictions and persisted with a versioned production artifact. The original artifact is not currently authenticated; current availability is not verified.

When a compatible authenticated model and calibration state are available, the inference contract can expose:

* significance level (`alpha`);
* conformal threshold;
* prediction set;
* prediction-set size.

The software defines JSON and batch Parquet output contracts for conformal diagnostics. Park-cohort availability remains NOT_VERIFIED.

## Out-of-distribution detection

The v0.2 software contract defines an OOD pipeline using:

* median imputation;
* robust scaling;
* Isolation Forest;
* persisted reference anomaly scores.

The OOD contract contains:

* anomaly score;
* normality score;
* anomaly percentile;
* Isolation Forest label;
* anomaly rank;
* top 1%, 5%, and 10% anomaly flags.

The OOD feature contract contains **42 features**, matching the frozen model feature definition. This contract does not establish scientific anomaly-detection performance, and it is not part of the Preview 6 DR24 feature workflow.

## Production inference

When a compatible authenticated artifact is available, the production inference layer loads its model, preprocessing, calibration, conformal diagnostics, and OOD configuration. The original frozen v0.2 production artifact is not currently authenticated in accessible repository evidence.

The output contract preserves model and diagnostic metadata so downstream consumers can identify the artifact contract used for inference.

## Command-line interface

The CLI is available as:

```text
ztf-classifier {predict,batch}
```

### Model selection

Production inference requires exactly one explicit model-selection mode:

**Direct artifact**

```bash
ztf-classifier predict \
  --artifact PATH_TO_ARTIFACT \
  --input INPUT.parquet \
  --output OUTPUT.json
```

**Registry-backed selection**

```bash
ztf-classifier predict \
  --registry-dir PATH_TO_REGISTRY \
  --model-version baseline_v0.2 \
  --input INPUT.parquet \
  --output OUTPUT.json
```

Do not supply `--artifact` together with `--registry-dir` / `--model-version`; ambiguous model selection is rejected.

### Single prediction output

```bash
ztf-classifier predict \
  --artifact PATH_TO_ARTIFACT \
  --input INPUT.parquet \
  --output OUTPUT.json
```

The JSON output uses CLI schema **1.1** and contains:

* model version;
* model family;
* sample count;
* calibration status;
* conformal status;
* OOD status;
* predicted class;
* predicted class index;
* class probabilities;
* conformal diagnostics when available;
* OOD diagnostics when available.

### Batch prediction output

```bash
ztf-classifier batch \
  --artifact PATH_TO_ARTIFACT \
  --input INPUT.parquet \
  --output OUTPUT.parquet
```

Registry-backed batch inference uses the same explicit selection contract:

```bash
ztf-classifier batch \
  --registry-dir PATH_TO_REGISTRY \
  --model-version baseline_v0.2 \
  --input INPUT.parquet \
  --output OUTPUT.parquet
```

Batch output uses schema **1.1**.

The Parquet file contains prediction columns plus metadata including:

* `ztf_classifier.schema_version`
* `ztf_classifier.model_version`
* `ztf_classifier.model_family`
* `ztf_classifier.has_calibration`
* `ztf_classifier.has_conformal`
* `ztf_classifier.has_ood`
* `ztf_classifier.calibration_status`
* `ztf_classifier.conformal_status`
* `ztf_classifier.ood_status`
* `ztf_classifier.artifact_schema_version`
* `ztf_classifier.artifact_hash`
* `ztf_classifier.feature_schema_hash`
* `ztf_classifier.software_version`

Existing output files are not overwritten.

Empty batch outputs are rejected by the application contract.

## Security and artifact handling

An OOD artifact may contain a `joblib` model file. Treat model artifacts as executable-trust-boundary inputs: only load artifacts from trusted sources and verify their manifest/checksum integrity before loading. Do not accept untrusted `joblib` files in a public inference service.

## Reproducibility

The project is managed with Git and uses a pinned Python development environment.

Primary environment:

* Runtime support: Python **3.11.5–3.11.x**
* Verified development and CI runtime: Python **3.11.16**
* Ubuntu 26.04 LTS
* WSL2

The repository contains reproducibility, provenance, checksum validation, ingestion diagnostics, and artifact-contract components intended to make model production and inference auditable. This software support does not prove that the original production artifact is available. CI uses the committed `requirements.lock` environment captured from a verified Python 3.11.16 Ubuntu runner. The CI gate also validates formatting, coverage reporting, package builds, wheel installation, and dependency security auditing.

## Validation status

The software's production-inference and batch-output contracts are covered by focused automated tests. These contract tests do not authenticate the original frozen model artifact or establish scientific validity on the Park cohort.

Current software-contract test coverage includes:

* model artifact loading and schema compatibility;
* calibration;
* conformal diagnostics;
* OOD diagnostics;
* production inference;
* CLI prediction output;
* batch Parquet output;
* batch metadata contract;
* batch schema and flag validation;
* rejection of empty batch outputs.

The full test suite is the release gate. CI runs installation, dependency verification, Ruff, the complete pytest suite, and package import verification. Registry-backed prediction and batch paths are covered by real subprocess E2E tests.

The immutable scientific baseline is tag `v0.2.0`; the production model artifact remains version `baseline_v0.2` while the current software release is `v1.0.1`.

## Repository structure

```text
src/ztf_classifier/
├── application/       Application and batch inference services
├── cli/               Command-line interface
├── dataset/           Dataset construction and validation
├── features/          Scientific Feature Engine and extensible backends
├── incremental/       Restart-safe incremental analysis checkpoints
├── catalog/            Durable scientific catalog query/export
├── reporting/          Deterministic scientific report generation
├── io/                ZTF / ALeRCE data access and storage
├── models/             Model, calibration, conformal, OOD, and inference
├── pipeline/          Dataset and model pipelines
├── preprocessing/     Light-curve preprocessing
├── reproducibility/   Environment and reproducibility validation
└── uncertainty/       Uncertainty-related components

tests/                  Automated contract and regression tests
reports/                Frozen benchmark specifications and tables
```

## Scope and scientific limitations

This repository is a research pipeline and benchmark foundation with tested production-inference software contracts. The original frozen production artifact is not currently authenticated, and the benchmark is intentionally limited; it is not a claim of population-level ZTF performance.

The benchmark is intentionally small and balanced. Its labels originate from ALeRCE and therefore should not be interpreted as independent astrophysical ground truth.

Performance measured on the current 150-object benchmark should not be interpreted as representative of the full ZTF population.

The system is intended as a reproducible foundation for future scaling, broader validation, and deployment-oriented development. See `docs/DATA_CARD.md` and `docs/MODEL_CARD.md` for the current dataset and model limitations.


## Current platform direction and scientific-validation boundary

The project is evolving from a classifier-centered research pipeline into an **Astronomical Data Analysis & Discovery Platform**. The intended operational flow is:

`ZTF/source data -> ingestion -> normalization/QC -> scientific feature generation -> ML/statistical analysis -> uncertainty/calibration/OOD -> scientific outputs -> provenance/evidence`

A benchmark is evidence about this system; it is not the system's architecture.

### Current CPVS reconstruction finding

| Population | Objects |
|---|---:|
| CPVS parent | 781,602 rows |
| Published membership | 730,184 |
| Current Seq-based candidates | 741,786 |
| Published ∩ candidate | 730,184 |
| Published-only | 0 |
| Candidate-only | 11,602 |
| Duplicate / unmapped published names | 0 / 0 |

The Seq-based heavy run [#38121913146](https://github.com/saeed92m/ztf-classifier/actions/runs/38121913146) has completed derivation and an independent membership audit. All 730,184 published names map to actual Table2 Seq/SourceID values; the candidate set contains all published objects but 11,602 additional objects, so exact reconstruction remains **UNRESOLVED**. Earlier metrics 725,101 / 16,686 / 5,083 were invalid because they mapped names to row ordinals. The official CPVS ReadMe defines Table2 `Seq` at bytes 24–29 as the internal source identifier used by the lightcurve attachments. Source: https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/J/ApJS/249/18?format=html&tex=true

No threshold or predicate is to be introduced solely to force the candidate cardinality to 730,184 without independent scientific evidence.

### Scientific gate architecture

The repository separates:

- **Product Scientific Gate — release blocking:** validates the actual ingestion/analysis/inference product and its declared evidence contracts.
- **External CPVS Reproduction Evidence — claim-specific fail-closed:** exact historical 730,184/781,602 reproduction remains unresolved until source evidence proves the selection semantics.

An unresolved external reproduction claim must not silently become a product failure. Conversely, the project must not claim exact historical reproduction without exact evidence.

### v1.0.1 release state

- Software release: v1.0.1, published and immutable.
- Release infrastructure is event-driven from successful Scientific Validation and no longer depends on manual dispatch.
- Curated release notes are mandatory for every future release.
- The frozen scientific baseline remains v0.2.0 and the production model remains baseline_v0.2.
- Exact CPVS reconstruction remains UNRESOLVED: the current Seq-based run finds 741,786 candidates, all 730,184 published objects, and 11,602 candidate-only objects with zero published-only or unmapped names. Selection semantics for the extra candidates remain under investigation; no threshold or flag rule may be tuned solely to force the published cardinality.
- This reconstruction discrepancy is not an ML or production failure and must not be hidden or forced away by threshold tuning.

The v1.0.1 software release is published and immutable. The broader discovery platform continues through documented product expansion and independent scientific benchmarking.

## Astronomical Data Analysis & Discovery Platform layer



The classifier is being expanded into a unified astronomical analysis application while preserving the frozen scientific v0.2.0 baseline.

Current platform contracts include:

* normalized ALeRCE-backed observation APIs;
* source-backed single-object scientific analysis;
* persistent analysis jobs with leases and stable result references;
* a durable scientific-result repository;
* Workbench views backed by real observations and persisted results;
* paginated scientific catalog queries and deterministic CSV export;
* deterministic Markdown reports derived from persisted scientific results;
* restart-safe incremental result cursors and durable checkpoints;
* an extensible Scientific Feature Engine with explicit backend registration, schema versions, and provenance;
* optional API-key protection for versioned endpoints and generated request IDs.

The native feature backend remains the default and preserves the frozen 42-feature v0.2 contract. New feature backends are versioned independently and do not mutate historical results.

### API and Workbench

The FastAPI service exposes the versioned API contract documented in docs/api/API_V1.md. The Scientific Analysis Workbench is served at /workbench/ and consumes the same API boundaries rather than duplicating scientific logic.

Runtime result/job/checkpoint databases are external runtime state and are intentionally ignored by Git. Deployment configuration is documented in .env.example.


## Discovery-platform contract status

The platform architecture now has executable domain contracts for external catalog/cross-match context, diagnostic separation, discovery candidates and human review, controlled learning feedback, explainability evidence, and explicit light-curve/image/catalog modality declarations. These contracts extend the platform without changing the immutable v0.2.0 scientific baseline or introducing parity-driven GPU, LLM, DVC, or distributed infrastructure.

The current production model explicitly does **not** claim a scientific-anomaly detector: OOD diagnostics and scientific anomaly evidence are separate result channels. Scientific anomaly evidence remains `not_evaluated` until a dedicated analysis mode supplies and versions such evidence.


