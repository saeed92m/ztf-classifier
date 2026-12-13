# ZTF Classifier — Documentation Index

**Updated:** 2026-12-13  
**Current handbook:** [Handbook v3.2](HANDBOOK_UPDATED_v3.2.md)

## Current operational documents

- [Preview 6 owner scope lock — 2026-12-13](acceptance/PREVIEW6_OWNER_SCOPE_LOCK_2026-12-13.md) — controlling worksheet-only acceptance and scope boundary.
- [Preview 6 acceptance target](acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md) — full worksheet claims and required product evidence.
- [Preview 6 evidence matrix snapshot — 2026-11-28](acceptance/PREVIEW6_WORKSHEET_ACCEPTANCE_EVIDENCE_MATRIX_2026-11-28.md) — historical evidence snapshot; use the 2026-12-13 ledger for current status.
- [DR24 200-OID artifact audit](scientific/evidence/DR24_200_OID_FULL_LIGHTCURVE_QC_ARTIFACT_AUDIT_2026-12-13.md) — supporting retrieval/QC evidence, not exact-head acceptance.

- [CPVS scientific discrepancy — Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170) — active, independent scientific root-cause investigation; not a Preview 6 WKS gate.

- [README](../README.md) — product summary, current status and usage.
- [Handbook v3.2](HANDBOOK_UPDATED_v3.2.md) — operating rules, baseline, current blockers and release policy.
- [Project Status & Execution Ledger — 2026-12-13](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-13.md) — exact evidence, PR state and next actions.
- [Park Preview 6 Roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md) — active acceptance path and deferred strategic work.
- [Think Tank Session 14](THINK_TANK_SESSION_2026-11-29_DOCUMENTATION_AND_SCOPE_REVIEW.md) — simulated 16-seat review and Red Team findings.

## Historical archives

- [Archived CPVS product adapters](../archive/legacy_catalogue_reconstruction/README.md) — not active product code; the independent Issue #170 investigation remains open.

## Scientific contracts

- [Model Card](MODEL_CARD.md)
- [Data Card](DATA_CARD.md)
- [Scientific Validation & External Benchmark Contract](SCIENTIFIC_VALIDATION_BENCHMARK.md)
- [Installation](INSTALLATION.md)

## Architecture and software boundaries

- [Architecture v0.3](architecture/ARCHITECTURE_v0.3.md)
- [Application / Scientific Core Boundary](architecture/APPLICATION_CORE_BOUNDARY.md)
- [Desktop UI Framework Evaluation](architecture/DESKTOP_UI_FRAMEWORK_EVALUATION.md)
- [Phase 0 heterogeneous-computing design](https://github.com/saeed92m/ztf-classifier/pull/335) — Draft, design-only; no runtime backend implementation.

## Active delivery trackers

- [Issue #158 — Park Windows delivery](https://github.com/saeed92m/ztf-classifier/issues/158)
- [Issue #253 — DR24 acquisition integration](https://github.com/saeed92m/ztf-classifier/issues/253)
- [Issue #293 — licensing and distribution](https://github.com/saeed92m/ztf-classifier/issues/293)
- [PR #402 — WKS-01 deterministic DR24 sample and retrieval](https://github.com/saeed92m/ztf-classifier/pull/402) — Draft; live retrieval job was skipped on the reviewed run.
- [PR #406 — Windows full-worksheet build profile](https://github.com/saeed92m/ztf-classifier/pull/406) — Draft; hosted build passed, publication skipped.
- [PR #408 — DR24 acquisition and feature-QC provenance](https://github.com/saeed92m/ztf-classifier/pull/408) — Draft; recorded checks passed.
- [PR #409 — cross-runtime feature reproducibility diagnostic](https://github.com/saeed92m/ztf-classifier/pull/409) — Draft; root cause remains unresolved.
- [PR #410 — owner scope and documentation synchronization](https://github.com/saeed92m/ztf-classifier/pull/410) — Draft; latest-head checks require re-verification.
- [PR #388 — WKS-02 source identity/provenance audit](https://github.com/saeed92m/ztf-classifier/pull/388) — Draft.
- [PR #389 — WKS-02 ALeRCE source and rights register](https://github.com/saeed92m/ztf-classifier/pull/389) — Draft.

## Documentation governance

- GitHub is authoritative for source code, commits, workflows, releases and repository artifacts.
- Notion is authoritative for project governance, founder decisions, think-tank sessions and the complete private knowledge index.
- Dated status records are snapshots. Newer verified evidence supersedes older snapshots; historical records are not deleted.
- A page or document does not establish implementation. Use linked code, test, artifact and acceptance evidence.
- Never report a test as PASS if it was skipped or not run.
