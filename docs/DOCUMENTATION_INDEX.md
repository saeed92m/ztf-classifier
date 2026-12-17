# ZTF Classifier — Documentation Index

**Updated:** 2026-12-17  
**Current handbook:** [Handbook v3.2](HANDBOOK_UPDATED_v3.2.md)  
**Current Preview 6 status:** [Readiness audit — 2026-12-17](acceptance/PREVIEW6_READINESS_AUDIT_2026-12-17.md) — NO-GO; exact-release acceptance remains incomplete.

## Current operational documents

- [README](../README.md) — product summary, current status and usage.
- [Handbook v3.2](HANDBOOK_UPDATED_v3.2.md) — current operational rules, baseline, blockers and release policy.
- [Preview 6 readiness audit — 2026-12-17](acceptance/PREVIEW6_READINESS_AUDIT_2026-12-17.md) — current WKS status, GitHub evidence, PR decisions, think-tank review and execution order.
- [Submitted phase-to-evidence crosswalk](acceptance/PREVIEW6_PHASE_TO_EVIDENCE_CROSSWALK.md) — preserves the original 2+1+2+1 month phases and blank month grid.
- [Project Status & Execution Ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-11-29.md) — exact evidence, PR state and next actions.
- [Park Preview 6 Roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md) — active acceptance path and deferred strategic work.
- [Think Tank Session 14](THINK_TANK_SESSION_2026-11-29_DOCUMENTATION_AND_SCOPE_REVIEW.md) — historical 16-role review.
- [Preview 6 readiness audit — 2026-12-17](acceptance/PREVIEW6_READINESS_AUDIT_2026-12-17.md) — current 16-role review and evidence-based decisions.

## Scientific contracts

- [Model Card](MODEL_CARD.md)
- [Scientific Validation Workbench Operator Guide](acceptance/SCIENTIFIC_VALIDATION_WORKBENCH_GUIDE.md) — run and inspect the fixed source-provenance probe; benchmark evidence remains separate.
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
- [Issue #170 — CPVS membership discrepancy (open; root cause not proven)](https://github.com/saeed92m/ztf-classifier/issues/170)
- [Issue #414 — Scientific Validation Workbench](https://github.com/saeed92m/ztf-classifier/issues/414)
- [Issue #407 — DR24 feature reproducibility](https://github.com/saeed92m/ztf-classifier/issues/407)
- [Issue #282 — original v0.2 production artifact](https://github.com/saeed92m/ztf-classifier/issues/282)
- [Issue #293 — licensing and distribution](https://github.com/saeed92m/ztf-classifier/issues/293)
- [PR #329 — Preview 6 candidate](https://github.com/saeed92m/ztf-classifier/pull/329)
- [PR #332 — heavy-workflow scope guard](https://github.com/saeed92m/ztf-classifier/pull/332)
- [PR #333 — DR24 metadata-probe contract correction](https://github.com/saeed92m/ztf-classifier/pull/333)
- [PR #335 — architecture Phase 0](https://github.com/saeed92m/ztf-classifier/pull/335)
- [PR #421 — zero magnitude-error QC correction (merged)](https://github.com/saeed92m/ztf-classifier/pull/421)
- [PR #422 — raw acquisition vs feature QC provenance (merged)](https://github.com/saeed92m/ztf-classifier/pull/422)

## Documentation governance

- GitHub is authoritative for source code, commits, workflows, releases and repository artifacts.
- Notion is authoritative for project governance, founder decisions, think-tank sessions and the complete private knowledge index.
- Dated status records are snapshots. Newer verified evidence supersedes older snapshots; historical records are not deleted.
- A page or document does not establish implementation. Use linked code, test, artifact and acceptance evidence.
- Never report a test as PASS if it was skipped or not run.