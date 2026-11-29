# Architecture Decision Log — Multi-Platform and Heterogeneous Computing

**Status:** Phase 0 decision record  
**Date:** 2026-11-29  
**Authority:** Project owner approval in conversation; implementation remains separately gated

## Decision D-001 — Approve the target architecture and begin Phase 0

**Status:** APPROVED  
**Decision:** Adopt the layered target architecture documented in `MULTI_LANGUAGE_CROSS_PLATFORM_HETEROGENEOUS_COMPUTING_ARCHITECTURE.md`.

**Approved Phase 0 scope:**
- architecture documentation;
- design contracts;
- regression test plan;
- decision log and lifecycle record.

**Explicit exclusions:**
- no scientific baseline changes;
- no model, feature, taxonomy, benchmark, or data changes;
- no dependency additions or upgrades;
- no compute backend implementation;
- no C++, Fortran, Rust, CUDA, NPU, or Qt/QML implementation;
- no packaging or workflow changes;
- no release publication.

## Decision D-002 — Keep Python as the primary implementation language

**Status:** APPROVED AS TARGET POLICY  
Python remains the required language for the application and scientific core. Native languages may be evaluated only for a demonstrated requirement or profiled hotspot.

C++, Fortran, and Rust remain optional. Rust must not become a mandatory dependency for CPU-only operation.

## Decision D-003 — CPU remains the mandatory reference provider

**Status:** APPROVED AS TARGET POLICY  
Every supported scientific operation must have a complete CPU execution path. CPU output is the reference for provider comparison unless an operation contract explicitly defines another reference.

This decision does not implement a Compute Abstraction Layer or change current execution behavior.

## Decision D-004 — Accelerator providers remain optional and operation-specific

**Status:** APPROVED AS TARGET POLICY  
GPU and NPU providers may be considered in later stages. Provider eligibility must be checked for each operation, precision, runtime, device, memory, and platform.

CUDA is a possible NVIDIA provider, not a universal compute abstraction. NPU is not treated as a generic GPU replacement.

No accelerator provider is approved for implementation by this decision.

## Decision D-005 — Keep the current desktop UI; defer framework selection

**Status:** CONFIRMED / DEFERRED  
WebView remains the current desktop implementation. Qt Quick/QML remains a candidate for a controlled prototype under the existing desktop UI evaluation. No full migration or PySide6 production dependency is approved.

Windows Preview 5 remains unchanged.

## Decision D-006 — Preserve existing data and storage choices

**Status:** CONFIRMED  
Current SQLite and Parquet usage remains unchanged. SQL is a data-access language and does not justify adding a new database by itself.

A new storage engine or format requires a separate decision with migration, integrity, backup, and reproducibility evidence.

## Decision D-007 — Require execution provenance and numerical validation

**Status:** APPROVED AS TARGET CONTRACT  
Future provider execution must record operation, provider, runtime, hardware, precision, input/output identity, software/data/model versions, validation result, and fallback reason where applicable.

Numerical tolerances must be operation-specific and approved before provider acceptance. No global tolerance is approved.

## Deferred decisions

| Topic | Current position | Evidence required before decision |
|---|---|---|
| Qt Quick/QML production UI | Deferred | Equivalent prototype, OS packaging, accessibility, reliability, performance, maintenance evidence |
| GPU provider | Deferred | Profiled workload, hardware, runtime, numerical parity, speed and memory measurements |
| NPU provider | Deferred | Supported runtime, operation coverage, precision, parity, portability |
| Hybrid scheduler | Deferred | Safe partition semantics, deterministic merge, failure recovery, measured benefit |
| C++/Fortran/Rust extensions | Deferred | Profiled hotspot, Python reference, ABI/package plan, parity, maintenance cost |
| Cross-platform desktop release | Not established | Clean install and workflow acceptance on Windows, Linux, macOS |
| UI localization | Not in this decision | Product requirements for languages, locale, direction, accessibility, translation workflow |

## Review rule

A deferred decision remains deferred until the required evidence is available and the project owner approves the next scope. A design document is not implementation authorization.
