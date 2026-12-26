# Documentation Consistency Audit — 2026-12-26

## Audit basis
- Repository: saeed92m/ztf-classifier
- Main revision inspected: 8ff7798431e4d81caf2492b8e8e0f9e2796fcf7a
- PR #455 head inspected: b0e4883c91fb626f1496b313356e3042dd993c4b
- Notion sources inspected: Complete Documentation Index (2026-12-23), Handbook v3.3, Status & Execution Ledger, README mirror and Unified Decision Chronicle.
- Acceptance authority: unchanged Park worksheet AP-02-140503.
- Scientific baseline: v0.2.0 remains frozen.

## Findings

| Document / source | Observed state | Classification | Required action |
|---|---|---|---|
| README.md (main) | Product scope and CPVS unresolved status are stated, but detailed status snapshot is dated 2026-12-02. | STALE / PARTIAL | Add dated current status, CPVS P0 note and current repository/PR evidence. |
| docs/HANDBOOK_UPDATED_v3.1.md | Operational snapshot dated 2026-11-29; references older main SHA and G1–G11 gate scheme. | STALE | Sync current main, WKS-01–WKS-15 traceability, current blockers and authority hierarchy. |
| docs/PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-11-29.md | Snapshot dated 2026-11-29 and old PR/main state. | STALE | Replace status snapshot with exact current evidence and separate CPVS P0 from WKS acceptance. |
| docs/roadmap/PLATFORM_EXPANSION_ROADMAP.md | Snapshot dated 2026-11-29; old PR numbers and gate model. | STALE | Use 2026-12-26 dependency order and preserve owner budget/schedule control. |
| docs/MODEL_CARD.md | Dated 2026-11-29; accurately distinguishes frozen baseline and unavailable original artifact, but CPVS description is too narrow. | PARTIAL / STALE | Add current security, source-identity and separate CPVS P0 status. |
| docs/DATA_CARD.md | Dated 2026-11-29; 150-object benchmark and weak-label limits remain consistent. | PARTIAL / STALE | Add current DR24 bounded evidence, identity and rights limitations; do not promote it to an approved cohort. |
| docs/INSTALLATION.md | Dated 2026-11-29; v1.0.1 and Preview 5 release boundary remains valid. | PARTIAL / STALE | Update status pointers and state that Preview 6 is not published. |
| docs/SCIENTIFIC_VALIDATION_BENCHMARK.md | Dated 2026-11-29; validation layers remain relevant. | PARTIAL / STALE | Add explicit CPVS object-level discrepancy protocol and active P0 status. |
| docs/architecture/ARCHITECTURE_v0.3.md | Draft architecture contract with 2026-11-29 snapshot. | HISTORICAL / STALE | Preserve design history; add current scope and proposed-vs-implemented status. |
| docs/DOCUMENTATION_INDEX.md | Updated 2026-11-29; lists only older handbook and ledger. | STALE | Point to current handbook, ledger, audit and specialist documents. |
| Notion Handbook v3.3 / Ledger | Updated with 2026-12-26 Chronicle pointer, but historical text still contains the 2026-12-19 CPVS retirement/closure. | CONFLICTING | Add current directive and clearly label old closure as superseded. |
| Notion README mirror | Explicitly says historical mirror; it does not replace GitHub README. | HISTORICAL | Keep as mirror only; update pointer to current GitHub README and audit. |
| PR #455 Chronicle/Roadmap/Cycle | Three documentation files; cycle record initially failed lifecycle validation. | BLOCKED | Correct lifecycle contract, reconcile CPVS priority, rerun exact-head CI. |

## Verified CI defect on PR #455
Exact-head PR CI run 51947074796 and push CI run 51947056851 failed at the Cumulative Lifecycle Gate. The new cycle JSON used unsupported metric names (scientific_correctness, security, application_readiness, documentation_sync) and decision DOCUMENT_AND_SYNCHRONIZE. The repository validator accepts only declared metric names and decisions ACCEPT, REVISE or BLOCKED. Because this gate failed, Test Suite, Runtime Smoke Tests, Build & Verify Package and Dependency Audit were skipped. Format Check and Lint passed. CodeQL, Scientific Validation contract and Product Scope Audit passed, but those results do not replace the skipped jobs or establish scientific validity.

## CPVS conflict resolution
The 2026-12-13 scope lock keeps CPVS outside Preview 6 WKS acceptance. The current Project Owner directive dated 2026-12-26 requires CPVS to remain the highest-priority unresolved scientific-validation issue. Therefore, CPVS is active as a separate project-level P0 scientific blocker, but it does not add a WKS item or authorize selector/baseline changes. Issue #170 must be open. Its 2026-12-19 NOT PLANNED closure is superseded.

## Completion boundary
This audit is a verified inventory and discrepancy report. It is not proof that all specialist documents have been synchronized. The next documentation batch must update README, Handbook, Status Ledger, Roadmap, Model Card, Data Card, Installation, Scientific Validation, Architecture and Documentation Index on a review branch, then validate every changed file and exact-head CI. Notion pages must mirror the same status with historical conflicts explicitly marked as superseded.

No code, dependency, lockfile, dataset, model artifact, threshold or release asset was changed by this audit.
