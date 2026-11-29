# Compute Abstraction Layer — Design Contract

**Status:** Proposed interface contract; design only  
**Date:** 2026-11-29  
**Implementation:** Not present. This document does not add code or dependencies.

## 1. Purpose

Define the future boundary between scientific operations and execution providers. The contract allows CPU, GPU, and NPU providers without allowing a provider to change scientific semantics.

The first implementation, if separately approved, must contain only the CPU provider. Accelerator providers are optional.

## 2. Core entities

### 2.1 Operation descriptor

Every dispatchable operation must declare:

| Field | Requirement |
|---|---|
| `operation_id` | Stable, versioned identifier |
| `operation_version` | Version of algorithm semantics |
| `input_contract` | Schema and semantic requirements |
| `output_contract` | Schema, units, dtype, shape, ordering |
| `supported_precisions` | Explicit precision modes |
| `determinism_level` | Required deterministic behavior |
| `partition_policy` | Whether and how work can be partitioned |
| `reference_provider` | Normally CPU |
| `validation_profile` | Tests and numerical tolerance contract |
| `resource_hints` | Optional memory/compute estimates |

An operation is not dispatchable until its descriptor and validation profile are defined.

### 2.2 Provider descriptor

A provider must report:
- stable provider ID and implementation version;
- provider type: CPU, GPU, or NPU;
- supported operation IDs and versions;
- supported precision modes;
- device and memory capabilities;
- runtime and driver requirements;
- deterministic capability declarations;
- availability status and a machine-readable reason.

A provider must not advertise a capability that it cannot verify at runtime.

### 2.3 Execution request

A future request contains:
- operation ID and version;
- validated input reference;
- requested policy: `CPU_ONLY`, `AUTO`, `MANUAL`, or `HYBRID`;
- requested provider for manual mode;
- precision and deterministic requirements;
- resource limits and cancellation context;
- provenance context (dataset/schema/model/application identity).

The request must not accept arbitrary executable code, library paths, or provider commands from untrusted input.

### 2.4 Execution result

A provider returns:
- output reference or value;
- output schema and identity;
- selected provider identity;
- execution status;
- provider diagnostics;
- resource measurements when available.

The abstraction layer validates the result against the operation descriptor before returning success.

## 3. Dispatch policy

### CPU_ONLY
- Select the CPU reference provider.
- Do not import, probe, or require GPU/NPU runtimes.
- Fail if the CPU provider itself cannot satisfy the operation contract.

### MANUAL
- Select only the explicitly requested provider.
- If unavailable or ineligible, return a structured failure.
- Do not silently fall back.

### AUTO
- Filter providers by operation, precision, determinism, memory, runtime, and platform requirements.
- Use documented policy and measured capability data.
- Include transfer and initialization overhead in performance evaluation.
- A CPU fallback is allowed only if the request permits it. Record the reason and selected provider.
- Never infer that a faster theoretical device is faster for the actual workload.

### HYBRID
- Allow only when the operation declares safe partitioning.
- Define partition identity, ordering, ownership, retry, and merge behavior.
- Preserve stable input-to-output mapping.
- Reject partial results unless the operation explicitly supports partial completion.
- Record each provider participating in the execution.

## 4. Scientific invariants

All providers must preserve:
1. input object and observation identity;
2. output row count and row alignment;
3. stable output ordering;
4. feature names, units, and schema versions;
5. class taxonomy and class ordering;
6. model and preprocessing identity;
7. null, missing, and non-finite value semantics;
8. error and rejection semantics.

The compute layer must not normalize, impute, clip, reorder, relabel, or otherwise transform scientific values unless the operation contract explicitly requires it.

## 5. Numerical comparison contract

Each operation defines a versioned validation profile before a non-CPU provider can be accepted.

A profile may use exact equality, ULP constraints, absolute/relative tolerance, or domain-specific scientific checks. The method must match the operation's numerical behavior and downstream scientific sensitivity.

The profile must specify:
- comparison method;
- absolute tolerance, if used;
- relative tolerance, if used;
- finite-value rules;
- shape and ordering checks;
- precision mode;
- deterministic requirements;
- acceptance rationale and reviewer.

No universal tolerance is defined here. A tolerance must not be selected after seeing the accelerator output. Failed comparison means rejected execution, not successful fallback disguised as an accelerator result.

## 6. Execution record

The future serialized record must be versioned. The following fields are the minimum design target:

| Field | Meaning |
|---|---|
| `record_schema_version` | Execution record schema |
| `execution_id` | Unique execution identifier |
| `operation_id` / `operation_version` | Scientific operation |
| `requested_policy` | CPU_ONLY, AUTO, MANUAL, HYBRID |
| `requested_provider` | Provider requested by caller, if any |
| `selected_provider` | Provider that performed the work |
| `provider_version` | Provider implementation version |
| `hardware_vendor/model/device` | Available hardware identity |
| `driver_version` | Driver version, if relevant |
| `runtime_name/version` | Runtime identity, if relevant |
| `precision_mode` | Actual precision used |
| `deterministic_mode` | Actual deterministic setting |
| `input_identity/hash` | Input traceability |
| `output_identity/hash` | Output traceability |
| `dataset_version/hash` | Dataset identity, if applicable |
| `feature_schema_version/hash` | Feature identity, if applicable |
| `model_version/hash` | Model identity, if applicable |
| `application_version/commit` | Software identity |
| `started_at/ended_at` | Execution interval |
| `duration_ms` | Measured duration |
| `peak_host_memory_bytes` | Host memory, if measured |
| `peak_device_memory_bytes` | Device memory, if measured |
| `reference_comparison` | Reference result and comparison status |
| `validation_profile_id` | Numerical and semantic acceptance profile |
| `validation_status` | PASS, FAIL, NOT_RUN, NOT_APPLICABLE |
| `fallback_reason` | Explicit fallback reason |
| `provider_participation` | Provider list for hybrid execution |

Unavailable fields must be null or explicitly marked unavailable. Do not synthesize device, driver, memory, or timing data.

## 7. Error model

The contract must distinguish at least:
- provider unavailable;
- operation unsupported;
- precision unsupported;
- resource limit exceeded;
- input contract violation;
- provider execution failure;
- output contract violation;
- numerical validation failure;
- cancellation;
- fallback denied by policy.

Errors must be machine-readable. They must not expose secrets, arbitrary filesystem paths, or internal runtime details to untrusted clients.

## 8. Import and dependency isolation

- Importing the CPU application path must not import optional accelerator libraries.
- Provider discovery must tolerate an absent optional runtime.
- Optional provider packages must remain optional extras or separate distributions if later approved.
- CPU-only installation and tests must work without CUDA, vendor SDKs, or NPU runtimes.
- No provider may modify the global numerical environment without an explicit, tested contract.

## 9. Observability and security

- Record selected provider and fallback decisions.
- Bound resource use where possible.
- Validate all provider outputs.
- Do not execute user-supplied kernels or load libraries from untrusted paths.
- Do not log secrets or private data.
- Keep provider-specific diagnostics separate from scientific result fields.

## 10. Compatibility

- Compute provider selection must not alter public API or persisted scientific result semantics.
- Execution record schema changes require versioning.
- Existing v0.2 model artifacts and scientific contracts remain immutable.
- A provider change must not silently change the model, features, preprocessing, taxonomy, or acceptance rules.

## 11. Implementation gate

A separate implementation proposal must provide:
1. operation inventory and candidate workload;
2. CPU reference behavior and regression tests;
3. benchmark dataset and hardware description;
4. numerical validation profile;
5. packaging and platform support matrix;
6. security review;
7. rollback and fallback behavior;
8. maintenance and dependency cost.

Until that proposal is approved, this document is a design contract only.
