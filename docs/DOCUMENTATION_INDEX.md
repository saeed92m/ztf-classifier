# ZTF Classifier — Documentation Index

## Current documentation set — 2026-12-26

- [Unified Decision Chronicle](PROJECT_DECISION_CHRONICLE_2026-12-26.md) — current decisions, evidence boundaries, scientific baseline and roadmap.
- [Documentation Consistency Audit](DOCUMENTATION_CONSISTENCY_AUDIT_2026-12-26.md) — document-by-document status and required synchronization.
- [Preview 6 Roadmap — 2026-12-26](roadmap/PLATFORM_EXPANSION_ROADMAP_2026-12-26.md) — current dependency order and exit gates.
- [CPVS P0 scientific-validation issue](https://github.com/saeed92m/ztf-classifier/issues/170) — active separate scientific blocker.
- [Current project status](../README.md) — release and acceptance summary.

The existing Handbook v3.1, Status Ledger 2026-11-29, Model Card, Data Card, Installation, Scientific Validation and Architecture documents retain their historical sections. Their 2026-12-26 addenda identify current status. Older snapshot dates, PR heads and workflow results are not current evidence.

---


**Updated:** 2026-11-29  
**Current handbook:** [Handbook v3.1](HANDBOOK_UPDATED_v3.1.md)

## Current operational documents

- [README](../README.md) — product summary, current status and usage.
- [Handbook v3.1](HANDBOOK_UPDATED_v3.1.md) — operating rules, baseline, current blockers and release policy.
- [Project Status & Execution Ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-11-29.md) — exact evidence, PR state and next actions.
- [Park Preview 6 Roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md) — active acceptance path and deferred strategic work.
- [Think Tank Session 14](THINK_TANK_SESSION_2026-11-29_DOCUMENTATION_AND_SCOPE_REVIEW.md) — simulated 16-seat review and Red Team findings.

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
- [Issue #282 — original v0.2 production artifact](https://github.com/saeed92m/ztf-classifier/issues/282)
- [Issue #293 — licensing and distribution](https://github.com/saeed92m/ztf-classifier/issues/293)
- [PR #329 — Preview 6 candidate](https://github.com/saeed92m/ztf-classifier/pull/329)
- [PR #332 — heavy-workflow scope guard](https://github.com/saeed92m/ztf-classifier/pull/332)
- [PR #333 — DR24 metadata-probe contract correction](https://github.com/saeed92m/ztf-classifier/pull/333)
- [PR #335 — architecture Phase 0](https://github.com/saeed92m/ztf-classifier/pull/335)

## Documentation governance

- GitHub is authoritative for source code, commits, workflows, releases and repository artifacts.
- Notion is authoritative for project governance, founder decisions, think-tank sessions and the complete private knowledge index.
- Dated status records are snapshots. Newer verified evidence supersedes older snapshots; historical records are not deleted.
- A page or document does not establish implementation. Use linked code, test, artifact and acceptance evidence.
- Never report a test as PASS if it was skipped or not run.
- [Security Remediation Status — 2026-12-26](security/SECURITY_REMEDIATION_STATUS_2026-12-26.md) — current Pillow, LightGBM and XGBoost blockers.
