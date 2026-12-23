# ZTF Classifier — Documentation Index

**Updated:** 2026-12-23  
**Current handbook:** [Handbook v3.3](HANDBOOK_UPDATED_v3.3.md)  
**Current status ledger:** [2026-12-23 ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-23.md)

## Current operational documents

- [README](../README.md) — product summary, current verified status and usage.
- [Handbook v3.3](HANDBOOK_UPDATED_v3.3.md) — authority, scientific baseline, evidence rules, blockers and release policy.
- [Project Status & Execution Ledger — 2026-12-23](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-23.md) — exact main commit, workflows, WKS status, evidence, open issues and next actions.
- [Preview 6 Roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md) — active worksheet delivery tracks and deferred strategic direction.
- [Preview 6 Readiness Audit — 2026-12-23](acceptance/PREVIEW6_READINESS_AUDIT_2026-12-23.md) — current NO-GO decision and acceptance summary.
- [Full worksheet acceptance target](acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md) — controlling internal WKS mapping to the unchanged worksheet.
- [Think Tank Session 14](THINK_TANK_SESSION_2026-11-29_DOCUMENTATION_AND_SCOPE_REVIEW.md) — historical simulated 16-role review; not external sign-off.

## Scientific contracts and cards

- [Model Card](MODEL_CARD.md) — frozen baseline and isolated experimental model evidence.
- [Data Card](DATA_CARD.md) — frozen benchmark and candidate labelled-source audits.
- [Scientific Validation Workbench Operator Guide](acceptance/SCIENTIFIC_VALIDATION_WORKBENCH_GUIDE.md) — source-provenance probe operation; source reachability is not benchmark validation.
- [Scientific Validation & External Benchmark Contract](SCIENTIFIC_VALIDATION_BENCHMARK.md)
- [Installation](INSTALLATION.md)
- [Scientific methodology](SCIENTIFIC_METHODOLOGY.md)

## Architecture and software boundaries

- [Architecture v0.3](architecture/ARCHITECTURE_v0.3.md)
- [Application / Scientific Core Boundary](architecture/APPLICATION_CORE_BOUNDARY.md)
- [AOIC identity and cross-match architecture](architecture/AOIC_IDENTITY_AND_CROSSMATCH_ARCHITECTURE_v0.1.md) — research/design contract; not accepted identity confirmation.
- [Multi-language, cross-platform and heterogeneous-computing architecture](architecture/MULTI_LANGUAGE_CROSS_PLATFORM_HETEROGENEOUS_COMPUTING_ARCHITECTURE.md) — future design; implementation deferred.
- [Desktop UI Framework Evaluation](architecture/DESKTOP_UI_FRAMEWORK_EVALUATION.md)

## Active delivery and issue trackers

- [Issue #158 — Park Windows delivery](https://github.com/saeed92m/ztf-classifier/issues/158)
- [Issue #253 — DR24 acquisition integration](https://github.com/saeed92m/ztf-classifier/issues/253)
- [Issue #282 — original v0.2 production artifact](https://github.com/saeed92m/ztf-classifier/issues/282)
- [Issue #293 — licensing and distribution](https://github.com/saeed92m/ztf-classifier/issues/293)
- [Issue #407 — DR24 feature-output hash drift](https://github.com/saeed92m/ztf-classifier/issues/407)
- [Issue #414 — Workbench scientific execution](https://github.com/saeed92m/ztf-classifier/issues/414)
- [Issue #444 — Pillow security blocker](https://github.com/saeed92m/ztf-classifier/issues/444)
- [Issue #445 — LightGBM security blocker](https://github.com/saeed92m/ztf-classifier/issues/445)
- [PR #441 — current ALeRCE TAP acquisition](https://github.com/saeed92m/ztf-classifier/pull/441)
- [PR #443 — LightGBM quarantine](https://github.com/saeed92m/ztf-classifier/pull/443)
- [PR #446 — spatially stratified DR24–ALeRCE matching](https://github.com/saeed92m/ztf-classifier/pull/446)
- [PR #437 — experimental ALeRCE weak-label cohort](https://github.com/saeed92m/ztf-classifier/pull/437)
- [PR #438 — experimental weak-label model training](https://github.com/saeed92m/ztf-classifier/pull/438)
- [PR #440 — calibration and SHAP validation corrections](https://github.com/saeed92m/ztf-classifier/pull/440)

## Documentation governance

- GitHub is authoritative for source code, commits, workflows, releases and repository artifacts.
- Notion is the project knowledge base for owner decisions, governance, think-tank sessions and the complete private knowledge index.
- Dated status records are snapshots. Newer verified evidence supersedes older snapshots; historical records are retained.
- A page or document does not establish implementation. Use linked code, test, artifact and acceptance evidence.
- Draft PR evidence must be labelled as draft evidence.
- Never report a skipped test as PASS.
- Keep the Preview 6 scope, scientific baseline and release criteria synchronized across README, Handbook, Roadmap, Status Ledger and acceptance records.
