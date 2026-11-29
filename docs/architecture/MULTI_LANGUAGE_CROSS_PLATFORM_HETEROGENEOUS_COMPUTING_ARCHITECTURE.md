# ZTF Classifier — Multi-Platform and Heterogeneous Computing Target Architecture

**Status:** Approved target architecture; Phase 0 documentation only  
**Date:** 2026-11-29  
**Protected references:** scientific baseline v0.2.0; Windows Preview 5  
**Implementation status:** Design only. No compute backend, language runtime, UI framework, dependency, or packaging change is authorized by this document.

## 1. Purpose

This document defines a staged target architecture for ZTF Classifier. The platform must provide a complete CPU execution path. It may add optional GPU or NPU acceleration when measurements show a scientific or operational benefit.

The target includes Windows, Linux, and macOS. It preserves the Python scientific implementation as the primary implementation. It permits native extensions only when profiling and validation justify them.

The architecture must preserve scientific correctness, reproducibility, provenance, security, and maintainability. Hardware availability must never determine whether a scientific workflow can run.

## 2. Current state and target state

### 2.1 Verified current state on `main`

The following facts were checked against the repository tree and source files at the base revision recorded in this change:

- The repository has a Python package and Python scientific/application modules.
- `pyproject.toml` declares Python `>=3.11.5,<3.12`.
- The package exposes CLI, API, worker, and desktop entry points.
- The current desktop entry point uses the WebView-based Workbench and a local Python API.
- SQLite is used by the desktop runtime for job and result persistence. Parquet is used for scientific tabular artifacts.
- The architecture documents already separate Domain, Application, Infrastructure, API, and Presentation concerns.
- The Application / Scientific Core boundary already states that presentation code must not own scientific algorithms or mutate scientific artifacts.
- Qt Quick/QML is a prototype candidate only. The existing UI evaluation explicitly defers full migration.
- No first-party C++, C, Rust, Fortran, CUDA, or QML source files were found in the `main` tree at the inspected revision.

This is a repository snapshot, not a claim that native code is absent from third-party dependencies.

### 2.2 Target capabilities not yet implemented or verified

The repository does not yet establish:

- a formal Compute Abstraction Layer;
- a hardware capability registry or Intelligent Compute Manager;
- a GPU or NPU execution backend;
- a hybrid CPU/GPU/NPU scheduler;
- complete desktop packaging and acceptance on Windows, Linux, and macOS;
- a production Qt/QML UI;
- first-party native scientific extensions.

These are future capabilities. This Phase 0 change does not implement them.

## 3. Architectural principles

1. **CPU completeness:** every supported scientific operation has a correct CPU path.
2. **Python first:** Python remains the default language for application orchestration and scientific algorithms.
3. **Optional acceleration:** an accelerator is an optional execution provider, not a mandatory installation requirement.
4. **Reference semantics:** CPU behavior defines the reference result unless a scientific method explicitly defines another reference.
5. **No silent substitution:** a requested backend, precision, model, feature schema, or algorithm must not be silently changed.
6. **Explicit fallback:** fallback is permitted only by policy and must be visible in the execution record.
7. **Scientific invariance:** backend selection must not alter input identity, object ordering, feature definitions, class ordering, units, or scientific meaning.
8. **Measured complexity:** add a language, framework, or backend only after evidence supports its value.
9. **Replaceable infrastructure:** storage, UI, and compute providers must remain behind stable contracts.
10. **Fail closed:** missing evidence, unsupported hardware, invalid output, or failed numerical checks cannot be reported as successful scientific execution.

## 4. Target logical architecture

```text
+-----------------------------------------------------------+
| Presentation                                               |
| Web Workbench | Desktop Shell | Future Qt/QML Candidate   |
+----------------------------+------------------------------+
                             |
                  Versioned Application API
                             |
+----------------------------v------------------------------+
| Application / Workflow Layer                              |
| CLI | API | Jobs | Configuration | Workflow Orchestration |
+----------------------------+------------------------------+
                             |
+----------------------------v------------------------------+
| Scientific Core                                           |
| Ingestion | QC | Features | Inference | Calibration       |
| Conformal | OOD | Anomaly | Validation | Reporting         |
+----------------------------+------------------------------+
                             |
+----------------------------v------------------------------+
| Compute Abstraction Layer (future contract)               |
| Operation Registry | Capability Query | Dispatch Policy   |
| Result Validation | Fallback Policy | Execution Record    |
+----------------------------+------------------------------+
                             |
+----------------------------v------------------------------+
| Execution Providers (optional, operation-specific)        |
| CPU Reference | GPU Provider(s) | NPU Provider(s)          |
| Native CPU Kernels (only if justified)                    |
+----------------------------+------------------------------+
                             |
+----------------------------v------------------------------+
| Data and Provenance                                        |
| Raw Data | Parquet | SQLite | Model Artifacts | Reports    |
| Dataset/Schema/Model Identity | Hashes | Execution Ledger |
+-----------------------------------------------------------+
```

The diagram describes logical ownership. It does not prescribe a specific package layout, process model, or runtime.

## 5. Layer responsibilities and dependency rules

### 5.1 Presentation

Responsibilities:
- render application state;
- collect user intent;
- submit versioned requests;
- display results, provenance, warnings, and errors;
- support accessibility and localization.

Rules:
- no scientific calculations;
- no direct access to model or dataset artifacts;
- no direct dependency on compute-provider implementations;
- no hardware selection logic in UI components.

WebView remains the current implementation. Qt Quick/QML remains an evaluation candidate. The UI framework decision remains separate from the scientific and compute architecture.

### 5.2 Application and workflow

Responsibilities:
- expose CLI/API use cases;
- validate workflow requests;
- orchestrate scientific services;
- manage jobs, cancellation, configuration, and result persistence;
- select an operation policy and pass it to the compute boundary.

Rules:
- must not embed GPU vendor APIs;
- must not duplicate scientific algorithms;
- must not make desktop UI a requirement for CLI, API, batch, or reproducible execution.

### 5.3 Scientific Core

Responsibilities:
- own scientific semantics, data validation, feature generation, inference, diagnostics, and scientific acceptance;
- define operation inputs, outputs, units, and invariants;
- provide the CPU reference implementation;
- define scientific tolerances for any operation that permits non-identical floating-point results.

Rules:
- backend adapters cannot redefine scientific meaning;
- model and feature contracts remain versioned;
- ALeRCE/reference predictions remain distinct from independent ground truth;
- a performance improvement does not establish scientific validity.

### 5.4 Compute Abstraction Layer

This is a future boundary, not an implemented module in Phase 0.

Responsibilities:
- register available execution providers;
- expose operation-specific capability information;
- evaluate explicit execution policy;
- dispatch an operation to an eligible provider;
- validate the returned result;
- record fallback and execution metadata.

The abstraction must be operation-specific. A device that supports one tensor operation is not automatically eligible for all scientific operations.

### 5.5 Execution providers

- **CPU:** mandatory reference provider and fallback.
- **GPU:** optional provider. CUDA is one possible future provider for supported NVIDIA hardware; it is not the architecture itself.
- **NPU:** optional provider. It requires an operation-specific runtime and capability contract. It is not treated as a generic GPU substitute.
- **Native CPU kernels:** optional implementation detail for profiled hotspots. A native extension must not become a required CPU-only dependency.

### 5.6 Data and provenance

Responsibilities:
- preserve source and dataset identity;
- preserve schemas, model versions, feature definitions, and hashes;
- store job state, scientific results, reports, and execution records;
- support reproducible export.

Current SQLite and Parquet usage remains unchanged by this design. A future storage change requires a separate decision and migration plan.

## 6. Language and technology policy

| Technology | Target role | Adoption rule |
|---|---|---|
| Python | Primary application and scientific language | Remains required |
| SQL | Query and persistence language | Use through the selected database; do not add a new database solely for this architecture |
| C++ | Optional CPU/native performance kernels or system integration | Only after profiling identifies a hotspot and a measurable gain |
| Fortran | Optional numerical/physics routines | Only where a suitable validated routine or measurable advantage exists |
| Rust | Optional system component or safe native library | Must not be required for CPU-only use |
| CUDA | Optional NVIDIA GPU provider | Add only with supported hardware, packaging, correctness, and fallback evidence |
| Qt Quick/QML | Candidate presentation framework | Prototype and compare against WebView; no production dependency approval in this phase |

Interfaces such as C ABI, pybind11, or f2py are candidate integration mechanisms. This document does not select or add any of them.

“Multi-language” describes implementation-language options. User-interface translation and locale support are a separate product requirement. The current desktop tests explicitly assert English UI strings and left-to-right layout; this Phase 0 decision does not change that behavior.

## 7. Compute execution policy

A future execution request may declare one of these policies:

- `CPU_ONLY`: use the CPU reference provider.
- `AUTO`: choose an eligible provider using documented policy and measured capability.
- `MANUAL`: use the explicitly requested provider or fail with a clear reason.
- `HYBRID`: partition eligible work across providers only when the operation declares safe partitioning and deterministic result assembly.

Policy requirements:

- CPU-only execution must not import or require accelerator libraries.
- Manual selection must not silently fall back.
- Auto fallback must be explicit, recorded, and visible to the caller.
- Hybrid execution must preserve stable object identity and output ordering.
- The manager must account for data-transfer overhead, memory capacity, precision, latency, concurrency, and provider availability.
- NPU eligibility must be evaluated per operation and runtime.
- A provider is unavailable when its driver, runtime, device, memory, or declared operation capability is missing.

No scheduling thresholds or performance claims are set in Phase 0. They require measured data.

## 8. Numerical correctness and reproducibility

The CPU provider is the reference for cross-provider comparison unless an operation contract states otherwise.

For each operation that permits accelerated execution, a future validation contract must define:
- output shape and row/object alignment;
- units, dtype, and precision requirements;
- finite-value and domain constraints;
- exact or tolerance-based comparison method;
- absolute and relative tolerances, justified for that operation;
- deterministic mode requirements;
- allowed nondeterminism and its scientific impact;
- behavior when validation fails.

Do not use one global tolerance for every operation. Do not choose tolerances after observing a failing accelerator result. Tolerances must be specified before acceptance testing and tied to the algorithm and scientific use.

A result that fails its declared numerical contract must be rejected. The system must not quietly replace invalid values or mark the operation successful.

## 9. Execution provenance contract

Every future compute execution must be traceable to its request, input, software, provider, and output. The design contract is specified in `COMPUTE_ABSTRACTION_DESIGN_CONTRACT.md`.

At minimum, the execution record identifies:
- execution and operation IDs;
- requested policy and selected provider;
- provider/runtime/driver versions when applicable;
- hardware identity and relevant capability summary;
- precision and deterministic settings;
- input and output identities or hashes;
- dataset, feature-schema, model, application, and commit versions where applicable;
- duration and memory measurements when available;
- reference-comparison result and tolerance contract;
- fallback or rejection reason;
- validation state.

Unknown values must be recorded as unknown or not available. They must not be inferred.

## 10. Cross-platform strategy

Target operating systems:
- Windows;
- Linux;
- macOS.

Cross-platform support is a release claim only after clean-environment installation, launch, core workflow, data access, export, and uninstall/upgrade checks pass on the declared OS and architecture.

The current Windows desktop preview does not prove Linux or macOS desktop support. Linux/WSL scientific workflow support does not prove native Linux desktop packaging. macOS support is not established by the current repository evidence.

Keep these dimensions separate:
1. Python core portability;
2. CLI/API portability;
3. desktop UI portability;
4. packaging and installer portability;
5. accelerator-provider portability.

A platform may support the CPU scientific core before it supports a packaged desktop application or an accelerator provider.

## 11. Security and operational constraints

- Do not load arbitrary native libraries from user-controlled paths.
- Do not execute provider-supplied code or downloaded kernels without a reviewed trust model.
- Validate all provider inputs and outputs at the boundary.
- Keep local API authentication and origin restrictions.
- Do not log secrets, access tokens, or private user data.
- Treat device discovery and driver metadata as untrusted environment input.
- Bound memory allocation and execution time where the application controls them.
- A failed or unavailable accelerator must not corrupt persisted data or job state.

## 12. Staged implementation roadmap

| Stage | Scope | Exit evidence |
|---|---|---|
| 0 — Architecture | Documents, design contracts, ADRs, regression plan | Owner-approved design; no runtime changes |
| 1 — CPU contract | Formalize operation inputs/outputs and CPU reference behavior | Contract tests and reproducible CPU execution |
| 2 — Compute abstraction | Add a provider-neutral boundary with CPU only | CPU-only tests; no optional runtime import |
| 3 — Cross-platform core | Verify CLI/API/core on Windows, Linux, macOS | OS-matrix evidence and clean-environment tests |
| 4 — GPU evaluation | One operation-specific GPU prototype | Correctness, performance, packaging, fallback evidence |
| 5 — NPU evaluation | One operation-specific NPU prototype | Runtime support and equivalent evidence |
| 6 — Hybrid execution | Partition eligible workloads | Stable assembly, determinism, failure recovery |
| 7 — Native optimization | Evaluate C++/Fortran/Rust per measured hotspot | Benchmark and maintenance justification |
| 8 — Product acceptance | Full scientific and platform acceptance | Release gates pass; no unresolved blocker |

Stages may be deferred. A later stage does not automatically authorize all technologies listed in it.

## 13. Phase 0 acceptance

Phase 0 is complete when:
- this target architecture is committed;
- the compute design contract is committed;
- the regression test plan is committed;
- the decision log records approved and deferred decisions;
- a machine-readable lifecycle record identifies scope, evidence, and non-goals;
- review confirms that no baseline, runtime, dependency, backend, workflow, or packaging change is included.

Phase 0 does not claim cross-platform acceptance, compute acceleration, scientific validation, or release readiness.

## 14. References

- `docs/architecture/ARCHITECTURE_v0.3.md`
- `docs/architecture/APPLICATION_CORE_BOUNDARY.md`
- `docs/architecture/DESKTOP_UI_FRAMEWORK_EVALUATION.md`
- `docs/architecture/SCIENTIFIC_VALIDATION_ARCHITECTURE.md`
- `docs/INSTALLATION.md`
