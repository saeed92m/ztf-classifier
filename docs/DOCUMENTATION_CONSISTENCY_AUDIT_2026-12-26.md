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

## New evidence — CPVS retained artifact re-inventory (2026-12-26)

Downloaded GitHub Actions artifact 11935357767 from run 38635891449. Independently recomputed ZIP SHA-256: `346cd0a22d1490c9d3c5f6ff290ca2377e1c5458895c0c0d4b616b0708630c36`, matching the historical Issue #170 inventory. Recomputed parent metadata SHA-256 `3675b1274f73fcb15d47e7a780f194ef8fa335cd248c6ff53ea4f01559c86591` and selected TSV SHA-256 `699ff34bcf8dd4b5043eed48384973cb5109fd86ca260f831a502097370238df`.

Independent checks confirm 781,602 unique parent Seq values, 741,786 unique selected SourceIDs, and all selected IDs are contained in the parent Seq set. The artifact's diagnostics contain 11,602 unique candidate-only IDs; the sorted newline-delimited ID-list SHA-256 is `b891e2ef5a79841f23a7d4c8f5d45087280ba5de515d3f39463d9c1465286643`. However, the ZIP does not contain the complete Table 4 published membership rows or the full ZTF-name-to-Seq crosswalk. Therefore the historical membership aggregate cannot be independently recomputed from this artifact.

The 100-ID diagnostic sample is the first 100 candidate-only IDs in ascending order, not a fixed sample from the full parent population. No fixed 1,000-object full-parent sample is present. The parent metadata has no ZTF-name column. The photometry download logs are zero bytes.

Stored diagnostics show 11,585/11,602 candidate-only objects have at least one parent mean magnitude marked unknown; 17 have both mean magnitudes non-zero. A diagnostic-only filter on non-zero parent mean magnitudes leaves 17 candidate-only IDs. The artifact explicitly marks this as diagnostic-only and `selection_policy_changed=false`. This is not an accepted selection rule.

Full details and reproduction procedure: [CPVS retained-artifact inventory](scientific/CPVS_RETAINED_ARTIFACT_INVENTORY_2026-12-26.md).

## Exact-head CI result — PR #455

At head `19c3fa18a88d1f88a280a37ac2bbc30811185062`, PR CI run `51949014423` failed. Format Check, Lint, Cumulative Lifecycle Gate, Test Suite, Runtime Smoke Tests and Build & Verify Package all passed. Dependency Audit failed, which caused the final CI Gate to fail. The audit found two vulnerabilities in the locked runtime set: LightGBM 4.7.0 / `CVE-2026-92786` and Pillow 13.0.0 / `CVE-2026-137940`. CodeQL, Product Scope Audit and Scientific Validation contract checks passed; these do not override the failed dependency gate or establish scientific validity.

The existing Pillow PR #448 builds a candidate from upstream source version 13.1.0.dev0 with a downstream version label; it is not the previously approved minimum backport to exact Pillow 13.0.0 source. The existing LightGBM PR #452 is containment only and removes LightGBM from dependency groups and lockfiles. That conflicts with the Preview 6 model-comparison requirement and is not an acceptable final fix. Keep both PRs unmerged pending complete technical remediation.

## Security workstream recheck — 2026-12-26

A dedicated security status record is now included in this branch: [Security remediation status](security/SECURITY_REMEDIATION_STATUS_2026-12-26.md).

PR #455 exact-head Dependency Audit failed on two locked packages: Pillow 13.0.0 / CVE-2026-137940 and LightGBM 4.7.0 / CVE-2026-92786. The full CI gate therefore remains failed.

Pillow: the upstream fix commit is merged, but the official advisory still lists no patched package release. Pillow's official release page still shows 13.0.0; the upstream ticket schedules 13.1.0 for 2027-01-02. Project PR #448 latest candidate run 51944331816 passed Linux but failed Windows; the resolver and candidate-compatibility workflow therefore failed. Keep the candidate out of production locks.

LightGBM: the official repository is now `lightgbm-org/LightGBM`. Inspected main blobs remain without `Tree::ValidateStructure()`. PR #7366 (head `a4fdde19fd52b6f9582a771dcb152233a26b103c`) is open/unmerged and covers child/split-feature/topology/linear-leaf checks but not all categorical invariants. PR #7587 (head `7c04278718652206565be460bb3a1a002137c701`) is open/unmerged and covers OpenMP error handling/parser-size tests, not the complete direct memory-safety fix. PR #7583 (head `ccbbd540904c80833d788dc3c7b2b8361db3fdf5`) remains draft/WIP. Project PR #452 is containment only; its Ubuntu and Windows quarantine checks passed, while full audit jobs fail on Pillow. Do not merge it as a final fix or remove the WKS-05 comparison requirement.

No dependency lock, runtime, model, baseline or audit rule was changed.
