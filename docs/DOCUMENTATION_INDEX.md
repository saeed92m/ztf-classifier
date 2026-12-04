> **Owner decision — 2026-12-02 (binding for Preview 6):** Preview 6 is the full Windows-installable demonstrator for Park worksheet AP-02-140503, WKS-01–WKS-15. The 11,602-object CPVS discrepancy and all CPVS reconstruction work are explicitly outside Preview 6. They are not release blockers, acceptance criteria, tests, release-note content, installer content, Park-demo content or release evidence. Do not reopen CPVS as a Preview 6 task. Preserve Preview 5 and frozen v0.2.0; do not lower scientific criteria or claim unverified results. WKS-14 is schedule/phase evidence, not a model feature. A skipped check is NOT RUN / NOT VERIFIED, never PASS.

---

# ZTF Classifier — Documentation Index

**Updated:** 2026-12-02  
**Current handbook:** [Handbook v3.2](HANDBOOK_UPDATED_v3.1.md)

## Current operational documents

- [README](../README.md) — product summary, current status and usage.
- [Handbook v3.2](HANDBOOK_UPDATED_v3.1.md) — operating rules, baseline, current blockers and release policy.
- [Preview 6 owner decision (2026-12-02)](acceptance/PREVIEW6_CPVS_EXCLUSION_DECISION_2026-12-02.md) — binding scope and release boundary.
- [Project Status & Execution Ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-11-29.md) — exact evidence, PR state and next actions.
- [Park Preview 6 Roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md) — active acceptance path and deferred strategic work.
- [Think Tank Session 14](THINK_TANK_SESSION_2026-11-29_DOCUMENTATION_AND_SCOPE_REVIEW.md) — simulated 16-seat review and Red Team findings.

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
