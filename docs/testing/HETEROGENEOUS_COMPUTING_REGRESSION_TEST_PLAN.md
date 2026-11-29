# Regression Test Plan — Multi-Platform and Heterogeneous Computing

**Status:** Test design; no tests or workflows added in Phase 0  
**Date:** 2026-11-29  
**Applies to:** Future compute abstraction, provider, and platform work  
**Protected references:** v0.2.0 scientific baseline and Windows Preview 5

## 1. Purpose

Define the regression evidence required before introducing a compute abstraction, a new execution provider, native extensions, or additional platform support.

This document does not claim that these tests exist or pass. It is a plan for future implementation.

## 2. Test principles

- CPU is the reference provider.
- CPU-only installation is a required supported configuration.
- Missing hardware is `NOT_RUN`, not `PASS`.
- A skipped test cannot satisfy a release gate.
- Every accelerator result is checked against the operation-specific numerical profile.
- Tests use pinned, versioned, non-sensitive fixtures.
- Ordinary CI must not require large external data downloads or accelerator hardware.
- Source-backed scientific acceptance remains separate from compute-provider correctness.
- Baseline artifacts, schemas, model taxonomy, and Preview 5 behavior must remain unchanged.

## 3. Test layers

| Layer | Goal | Environment |
|---|---|---|
| Static contract | Validate descriptors, schemas, and provider declarations | Every CI run |
| Unit | Validate dispatch rules, errors, and deterministic helpers | Every CI run |
| CPU integration | Validate complete CPU execution and provenance | Every CI run |
| Provider contract | Run the same contract suite against each provider | Provider-specific CI |
| Numerical regression | Compare provider output with CPU reference | Pinned fixtures and declared precision |
| Hybrid integration | Validate partitioning, ordering, retry, and merge | Dedicated deterministic tests |
| Platform | Validate installation and execution on target OS | OS matrix |
| Packaging | Validate clean install, launch, upgrade, uninstall | Platform release candidates |
| Scientific acceptance | Validate end-to-end scientific outputs and independent evidence | Scientific release gate |

## 4. Required regression suites

### R0 — Frozen baseline protection

Tests:
- verify the v0.2.0 feature schema identity and 42-feature order;
- verify frozen class order and model configuration;
- verify the selected v0.2 artifact identity and manifest hashes where artifacts are available;
- verify historical evaluation cutoff and benchmark manifest compatibility;
- verify no compute-provider selection changes the baseline inference contract;
- compare frozen reference outputs with approved tolerances already defined by the baseline.

Acceptance:
- no baseline file or semantic contract changes as a side effect of compute work;
- any missing baseline artifact remains a blocker and is not reconstructed silently;
- no new backend can become the default path for v0.2 inference without separate approval.

### R1 — CPU-only installation and import isolation

Tests:
- install the package in a clean environment without GPU/NPU SDKs;
- import CLI, API, worker, and scientific modules;
- execute a representative CPU operation;
- assert optional accelerator packages are not imported by the CPU-only path;
- simulate missing vendor runtimes and devices;
- verify CPU execution remains available.

Acceptance:
- no optional accelerator dependency is required;
- no device probe is required for CPU-only operation;
- the operation produces the same reference output and provenance.

### R2 — Operation and provider contracts

Tests:
- reject duplicate or invalid operation IDs;
- reject provider declarations with missing required capabilities;
- reject unsupported operation versions;
- reject unsupported precision or deterministic requirements;
- validate input and output schema, units, shape, dtype, and row alignment;
- ensure provider errors map to stable error codes.

Acceptance:
- invalid descriptors fail closed;
- no unsupported operation is dispatched;
- output contract violations cannot be reported as success.

### R3 — Dispatch policy

Tests:
- `CPU_ONLY` selects CPU and does not load optional runtimes;
- `MANUAL` selects only the requested provider;
- unavailable manual provider fails without fallback;
- `AUTO` selects only an eligible provider;
- `AUTO` fallback occurs only when allowed and records a reason;
- `HYBRID` is rejected for non-partitionable operations;
- memory, precision, platform, and runtime constraints affect eligibility.

Acceptance:
- policy behavior is deterministic for a fixed capability snapshot;
- no silent provider substitution occurs;
- all decisions are traceable.

### R4 — Numerical and semantic parity

For every operation/provider/precision combination:
- run identical pinned inputs on CPU and the candidate provider;
- compare output shapes and stable object/row identity;
- compare finite, missing, and non-finite behavior;
- compare units and feature semantics;
- apply the operation's pre-approved validation profile;
- verify class and feature ordering where applicable;
- record precision and deterministic settings.

Acceptance:
- all declared checks pass;
- no tolerance is invented or widened after a failure;
- any unresolved numerical difference blocks provider acceptance for that operation.

### R5 — Determinism and repeatability

Tests:
- repeat execution with identical input, configuration, provider, and precision;
- verify exact equality where deterministic mode promises it;
- otherwise verify the documented repeatability envelope;
- verify stable output order across process restarts;
- verify execution record identity and hashes.

Acceptance:
- behavior matches the operation's declared determinism level;
- unexplained nondeterminism blocks acceptance.

### R6 — Execution provenance

Tests:
- verify all required execution record fields;
- verify input/output hashes against actual artifacts;
- verify software commit, dataset, schema, and model identities;
- verify provider, runtime, driver, hardware, precision, and deterministic settings;
- verify unknown values remain explicitly unknown;
- verify fallback and validation failure reasons;
- verify records survive serialization and reload.

Acceptance:
- provenance is complete for the declared execution mode;
- a missing required field fails the provenance gate;
- records do not contain credentials or secrets.

### R7 — Failure, fallback, and recovery

Tests:
- provider unavailable before dispatch;
- provider disappears during execution;
- out-of-memory and resource-limit conditions;
- timeout and cancellation;
- malformed provider output;
- numerical mismatch;
- partial hybrid provider failure;
- retry and recovery without duplicate or corrupted outputs.

Acceptance:
- errors are explicit;
- fallback follows the request policy;
- partial results are not silently accepted;
- persisted job and scientific state remain consistent.

### R8 — Hybrid scheduling

Tests:
- reject unsafe partitioning;
- partition and reassemble deterministic synthetic workloads;
- preserve input-to-output mapping and ordering;
- detect missing, duplicate, and overlapping partitions;
- simulate one provider failure;
- test memory limits and transfer overhead accounting;
- compare hybrid result with CPU reference.

Acceptance:
- hybrid execution is enabled only for operations with an explicit partition contract;
- merged output passes the same scientific validation as CPU output;
- failed partitions cannot be hidden.

### R9 — Native extension safety

For each proposed C++, Fortran, or Rust extension:
- test Python/native boundary validation;
- test memory ownership and lifetime;
- test exceptions and error translation;
- test ABI and wheel compatibility on supported Python/OS/architecture combinations;
- test absence of the extension and CPU fallback;
- compare output against the Python reference;
- run sanitizer or equivalent checks where the toolchain supports them.

Acceptance:
- the extension is optional unless a separate product decision states otherwise;
- Python reference remains available;
- extension failure cannot corrupt process state or scientific artifacts.

### R10 — Cross-platform core and desktop acceptance

Target matrix: Windows, Linux, macOS.

Core tests:
- clean installation;
- CLI/API startup;
- CPU scientific workflow;
- path and filesystem behavior;
- Unicode and locale-safe serialization;
- Parquet/SQLite read-write behavior;
- export and provenance verification.

Desktop tests:
- clean install, launch, close, upgrade, uninstall;
- user data directory and permissions;
- local API authentication and origin policy;
- UI navigation, error states, and accessibility;
- package integrity and checksum verification.

Acceptance:
- report results separately for each OS, architecture, Python version, and packaging type;
- do not infer macOS or Linux support from Windows success;
- unsupported platform/provider combinations are reported explicitly.

## 5. Suggested test matrix

| Dimension | Required values |
|---|---|
| Execution policy | CPU_ONLY, AUTO, MANUAL, HYBRID |
| Provider | CPU reference; each separately approved accelerator |
| Precision | Each precision mode declared by the operation |
| Determinism | Required deterministic mode and documented relaxed mode |
| Platform | Windows, Linux, macOS |
| Python | Supported release interpreter(s) declared by packaging |
| Data scale | Small deterministic fixture; representative workload; bounded stress workload |
| Failure | Missing runtime, insufficient memory, timeout, invalid output, cancellation |

Do not create a full Cartesian matrix when a combination is not supported. Record unsupported combinations as such. Do not count them as passing tests.

## 6. CI and evidence policy

### Ordinary CI
- run static, unit, CPU-only, and deterministic contract tests;
- do not download large astronomy archives;
- do not require accelerator hardware;
- verify optional provider imports remain isolated;
- preserve test reports and exact commit identity.

### Provider CI
- run only on eligible hardware runners;
- record device, driver, runtime, operating system, and toolchain;
- pin test fixtures and validation profiles;
- mark unavailable hardware as `NOT_RUN`.

### Scientific release gate
- retain all existing scientific validation requirements;
- require source-backed evidence where the benchmark requires it;
- require provider numerical parity for every accelerator operation used by the release;
- require provenance completeness;
- fail closed on missing, skipped, or unresolved required checks.

## 7. Test identifiers and traceability

Use stable test IDs from this plan in test names, reports, or test metadata:
`R0` through `R10`.

Each future provider acceptance report should record:
- repository commit;
- test ID and test command;
- test fixture and hash;
- operation and version;
- provider/runtime/driver;
- hardware and OS;
- precision and deterministic mode;
- numerical profile ID;
- pass/fail/not-run state;
- raw report and artifact hashes;
- known limitations and owner disposition.

## 8. Phase 0 boundary

This plan does not add tests, fixtures, CI jobs, dependencies, hardware runners, or provider code. Those require a separate implementation proposal after the CPU operation inventory and contract design are reviewed.

## 9. References

- `docs/architecture/ARCHITECTURE_v0.3.md`
- `docs/architecture/APPLICATION_CORE_BOUNDARY.md`
- `docs/architecture/SCIENTIFIC_VALIDATION_ARCHITECTURE.md`
- `docs/architecture/COMPUTE_ABSTRACTION_DESIGN_CONTRACT.md`
