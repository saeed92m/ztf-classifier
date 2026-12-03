# Preview 6 — Current Readiness and GitHub Portfolio Review

- **Review date:** 2026-12-03
- **Repository baseline inspected:** `main@565dd1eaab0791ac2f0dc5659773d61bc32e9524`
- **Controlling acceptance source:** Park worksheet AP-02-140503
- **Decision:** **NO-GO for Preview 6 publication**
- **Purpose:** Current status snapshot. This file is not acceptance evidence and does not mark any worksheet claim PASS.

## 1. Executive status

The Project Owner has downloaded, installed and used Preview 5.5 and accepted its UI/UX. The accepted UI/UX is frozen as the reference for subsequent development.

Preview 6 remains a full worksheet delivery target. The installed application must implement and demonstrate all applicable software claims in the submitted worksheet. A data viewer, feature-only endpoint, notebook, mock, fixture-only test, manual, or successful installer does not prove the complete scientific workflow.

No WKS claim is currently recorded as fully PASS in the inspected evidence matrix. Do not calculate a single project percentage without an approved weighting and denominator.

## 2. Owner decisions

1. Preserve the submitted worksheet AP-02-140503 unchanged.
2. The later internal six-month execution schedule is withdrawn. It is not the active execution calendar, deadline, prioritisation framework or progress denominator.
3. Preserve the worksheet's own four phases, durations, outputs and costs as submitted documentary content. Do not invent phase start/end months where the form is blank.
4. Preview 5.5 UI/UX is accepted and frozen. Major design or interaction changes require explicit owner approval.
5. The v0.2.0 scientific baseline remains frozen. New DR24-native features or models must have separate identities and provenance.
6. CPU is the only active scientific compute path. GPU/NPU indicators are telemetry/future-facing only; no GPU/NPU compute backend is implemented or authorized.
7. Scientific validation claims require source-backed, reproducible evidence. Skipped checks are NOT RUN / NOT VERIFIED.

## 3. Preview 5.5 accepted build

- Version: `0.1.0-preview.5.5`
- Tested PR head: `2f9a3be5edb795b032f7458e19dabffb0016bab4`
- Actions artifact ID: `15720740898`
- ZIP SHA-256: `e30251e876e1bea022f0ea5b392bfa638561224c53b07b9d952cdb8008c7f062`
- Installer: `ZTFClassifier-0.1.0-preview.5.5-Setup.exe`

This was an Actions artifact, not a GitHub Release. The owner's authorization covered personal download and testing only. It did not authorize Park distribution, a GitHub Release, or Preview 6 publication.

## 4. WKS-01 to WKS-15 status

| ID | Claim | Current status | Main gap |
|---|---|---|---|
| WKS-01 | ZTF DR24 ingestion | PARTIAL | Bounded real retrieval and batch exist; no full labelled cohort and no complete model path. |
| WKS-02 | Traceable labelled public data | BLOCKED | No training source is approved for lineage, taxonomy, identity and rights. |
| WKS-03 | Preprocessing and quality control | PARTIAL | QC policies are experimental and not production-approved. |
| WKS-04 | Scientific feature engineering | PARTIAL | Experimental 56-slot DR24 schema lacks independent numerical validation; it is not the frozen 42-feature v0.2 contract. |
| WKS-05 | XGBoost/LightGBM classification | BLOCKED | No accepted labelled cohort or reproducible Preview 6 model artifact. |
| WKS-06 | Calibrated confidence and uncertainty | NOT VERIFIED | No validated DR24 model/calibration workflow. |
| WKS-07 | Abstention | NOT VERIFIED | No validated end-to-end abstention rule and risk-coverage evidence. |
| WKS-08 | Anomaly detection | NOT MET | No distinct, independently evaluated anomaly method in the installed product. |
| WKS-09 | Explainability / SHAP | NOT VERIFIED | No reproducible SHAP evidence for an accepted model. |
| WKS-10 | Independent evaluation | NOT VERIFIED | No source-backed, leakage-aware independent evaluation report. |
| WKS-11 | Installable application and dashboard | PARTIAL | Preview 5.5 is installed and accepted; it does not yet run the full scientific workflow. |
| WKS-12 | API and batch | PARTIAL | Raw DR24 batch and feature API exist; a shared validated model pipeline is missing. |
| WKS-13 | Reports and exports | PARTIAL | Raw/feature reports exist; full model, uncertainty and evaluation reports are missing. |
| WKS-14 | Worksheet phases and schedule | DOCUMENTARY / NOT COMPLETE | Phase outputs are not complete; the submitted month allocation grid has no phase start/end assignments. |
| WKS-15 | Documentation and commercialization preparation | PARTIAL | Manuals exist; software-registration, third-party rights and Park distribution terms remain open. |

## 5. The +1 hardware decision

- CPU remains the required and reference scientific compute path.
- GPU and NPU may appear as status/telemetry indicators.
- Hardware telemetry does not mean that a scientific workload uses that device.
- GPU/NPU compute providers, CUDA, Rust, C++, Fortran and new accelerator dependencies are not part of the current implementation.
- Do not add GPU/NPU backend work before the full CPU path is complete and validated.

## 6. WKS-14: submitted worksheet record

The submitted worksheet Section 4-1 records:

| Phase | Duration | Cost (million IRR) | Planned output |
|---|---:|---:|---|
| 1. Infrastructure, data and feature engineering | 2 months | 1,500 | Development environment, DR24 access, labelled subset and feature set |
| 2. Main XGBoost/LightGBM model | 1 month | 1,200 | Baseline and main model with initial evaluation |
| 3. Uncertainty, anomaly and validation | 2 months | 1,600 | Calibrated confidence, abstention rule, anomaly score and transferability report |
| 4. Dashboard, documentation and commercialization preparation | 1 month | 1,200 | Live dashboard, documentation and software-registration preparation |
| **Total** | **6 months** | **5,500** | — |

Section 4-2 provides month columns 1–12, but the phase allocation cells are blank. The form therefore does not define phase start/end months or overlap. Preserve this source fact. Do not create a replacement internal six-month plan.

## 7. Open GitHub Issues

Seven Issues are currently open (five in the initial repository scan, plus two added after screenshot review):

- **#158 — Park prototype delivery:** controlling delivery issue; update its status to reflect the 2026-12-03 owner decision.
- **#249 — Source identity/association:** keep work limited to the minimum needed for WKS-02; the complete identity engine is future architecture.
- **#253 — DR24 integration:** PR #329 merged on 2026-12-01; the normal application analysis path still needs full DR24-to-model integration and explicit no-fallback behavior.
- **#293 — Rights and distribution:** Preview 5.5 personal-test artifact exception is not Park distribution approval. Written evaluation terms and third-party rights remain unresolved.
- **#331 — BTS candidate source:** candidate only; do not download, package or train until exact data rights, source lineage, taxonomy and identity are verified.
- **#357 — Scientific Validation path disclosure:** absolute local Windows profile path is visible in a blocker message; redact it without changing fail-closed behavior.
- **#358 — Update-channel downgrade guard:** the updater warns when installed Preview 5.5 is newer than the latest published Preview 5, but still enables the older installer download. Require explicit downgrade confirmation or disable the action.

## 8. Open Pull Requests

Ten Pull Requests are open:

| PR | Topic | Disposition |
|---|---|---|
| #356 | Preview 5.5 Progress and System Core | Candidate for merge after exact-head CI, browser contract and Windows build pass. Follow-up progress correctness fix is not the same binary as the owner-tested artifact. |
| #355 | Binding owner decision and schedule withdrawal | Candidate for merge after exact-head CI/lifecycle/build checks pass. |
| #351 | WKS-14 schedule integration | Do not merge as-is. The owner withdrew the later internal schedule. Review non-schedule release-gate code separately. |
| #353 | ALeRCE source audit and DR24 association | Stacked on #351. WKS-02 remains blocked; no training source approval. |
| #354 | Exploratory XGBoost/LightGBM comparison | Stacked on #353. Weak-label agreement only; no accepted model artifact or scientific PASS. |
| #347 | Handbook/roadmap/documentation sync | Older than the 2026-12-03 owner decision; reconcile before merge. |
| #343 | DR24 smoke and validation workflow audit | Not mergeable and uses an outdated partial Phase 1 framing; selectively review useful workflow changes. |
| #340 | StarEmbed source audit | Not mergeable; source lineage/time semantics and rights remain unresolved. |
| #338 | LEAVES source audit | Not mergeable; source taxonomy, identity and rights issues remain unresolved. |
| #341 | Earlier Progress implementation | Superseded/overlapping with #356; close after #356 is merged. |

PR #353 is based on PR #351; PR #354 is based on PR #353. Do not merge these stacked branches directly into main before resolving the #351 dependency and reviewing each source claim.

## 9. GitHub Releases and screenshot archive

- There are 11 GitHub Releases.
- The latest desktop pre-release is `desktop-v0.1.0-preview.5`.
- Preview 5.5 is an Actions artifact, not a published GitHub Release.
- No Preview 6 Release exists.
- The screenshot ZIP was not found in the complete `main` tree or the current PR #356 tree. Its presence in the remote repository is not verified. It may exist only in a local workspace or another branch.

## 10. Priority order

### P0 — Close current governance and UI work
1. Finish PR #355 after all exact-head checks pass.
2. Finish PR #356 after exact-head CI, browser contract and Windows build pass.
3. Close duplicate PR #341 only after #356 merges.
4. Keep the accepted UI/UX frozen; create Screenshot Inventory and UI Regression tests from the actual archive.
5. Confirm the screenshot ZIP is pushed to a known repository path.

### P1 — Qualify data and complete the DR24 path
1. Select a labelled source only after rights, immutable revision, taxonomy, label provenance and identity are reviewed.
2. Build a deterministic cohort and exclusion ledger.
3. Integrate DR24 into the normal application path, with native semantics and explicit source selection.
4. Validate QC and feature calculations independently.

### P2 — Train and evaluate a new model
1. Train XGBoost and LightGBM on the accepted cohort.
2. Split by physical source identity and prevent leakage.
3. Compare per-class metrics and confusion matrices.
4. Save a separately versioned model with full provenance.

### P3 — Validate advanced scientific claims
1. Calibration and uncertainty.
2. Abstention and risk-coverage.
3. Distinct anomaly detection.
4. SHAP and explanation stability.
5. Independent evaluation and transferability limits.

### P4 — Integrate and prepare handover
1. Use one validated pipeline in GUI, API and batch.
2. Persist results and provenance.
3. Produce complete reports and exports.
4. Complete clean Windows install/launch/uninstall acceptance.
5. Close legal, licensing, documentation and Park handover requirements.

## 11. Final release rule

Preview 6 remains NO-GO until every applicable worksheet claim is implemented in the installed product and has exact-release evidence. No scientific PASS may be inferred from skipped checks, mock data, a successful installer or a green workflow.

## 12. Non-software worksheet readiness

The submitted worksheet also contains team, market, budget, financing and commitment information. These are separate from WKS-01–WKS-15 but remain relevant to the Park application.

### Team and requested support
- Two team members are named; three roster rows are blank.
- Full-time/part-time participation fields are not selected for the named members.
- Requested support: 2,500 million IRR in credit/financing and 30 m² workspace.
- The reviewed copy has the manager's name but no visible signature/date entry. Confirm that the final submitted copy is signed and dated.

### Budget and funding assumptions
- Total project budget: 5,500 million IRR.
- Consumables/equipment: 1,600 million IRR — storage 300, CPU cloud for six months 600, 32 GB RAM upgrade 400, domain/hosting/SSL 300.
- Services: 3,900 million IRR — ML/dashboard staff 2,400, astronomy consulting 400, software registration/legal/finance 500, conferences/publication/marketing 600.
- Funding plan: Park growth-centre loan 2,500; partner contribution 1,000; investor/bank financing 2,000 million IRR.

These are submitted estimates and planned sources, not proof of committed funding or incurred costs. Verify quotations, partner commitments and investor/bank evidence before the Park defence.

### Market assumptions
- Annual SAM estimate: 40,000 million IRR, based on 100 research/education/observatory organizations × 400 million IRR average.
- SOM: 8 subscriptions/projects, 2,400 million IRR; stated market share 6%.
- Cost per sale: 180 million IRR; sale price 300 million IRR; stated margin 40%.
- First-year revenue estimate: 2,400 million IRR.
- Competitors named in the form: ALeRCE, SCoPe, SNAD/BTSbot; no direct domestic competitor identified.

These are assumptions, not independently verified market evidence. Support them with source citations, customer interviews/letters of interest, pricing evidence and a defensible competitor comparison. The 15 software claims do not replace these non-software application requirements.

## 13. Cross-platform acceptance interpretation

Worksheet Section 2-10 states that the architecture is designed for Windows, macOS and Linux. The verified Preview 5.5 installer and current desktop build evidence are Windows-only. The worksheet does not clearly state whether the Park prototype must include installable binaries for all three operating systems or whether a Windows prototype with a documented cross-platform architecture is sufficient at this stage.

Do not mark cross-platform support PASS without evidence. Before final Preview 6 acceptance, obtain a clear interpretation from the Park reviewer or record the agreed boundary. If all three platforms are required, macOS/Linux packaging and clean-machine tests are additional delivery work. If Windows is sufficient for the prototype, document that scope and keep the other platforms as future work.

## 14. Main-branch release-gate mismatch — P0

Direct inspection of `main/src/ztf_classifier/validation/preview6_acceptance_manifest.py` confirms that `ALLOWED_DEVELOPMENT_PLAN_CLAIMS` currently excludes WKS-02 and WKS-05 through WKS-10, plus WKS-14, from `EXPECTED_RELEASE_CLAIMS`. The main-branch release gate therefore does not yet enforce all 15 claims required by the current owner decision.

PR #351 contains the necessary all-15-claims gate change, but also packages an internal phase schedule that the owner withdrew. Do not merge PR #351 as-is. Preserve the fail-closed all-15-claims gate and replace its schedule asset/validator with a documentary WKS-14 record of the original worksheet only. Do not infer phase start/end months or create a new internal calendar.

## 15. Post-review merge update — 2026-12-03

- PR #356 was merged into `main` at `a2dfa305a14f91e9293681730849efadab60fadc`.
- PR #341 was closed as superseded by the merged implementation.
- Current main includes the Progress/System Core UI, the post-acceptance progress correctness fix, the progress contract tests, and the 12-image screenshot inventory.
- The updated Windows Actions artifact is ID `15736020249`, ZIP SHA-256 `8d94b96310647705849890356411fbbe330910b236087c62d43388036a02c5fb`, size 174,477,567 bytes. It is an Actions artifact, not a GitHub Release. The owner-tested earlier artifact remains a different build identity.
- The PR #356 scientific workflow did not establish scientific validation: source-backed evidence jobs and bounded live DR24 smoke were skipped.
- Current open PR count is eight; current open Issue count is seven.
- PR #355 remains the documentation/owner-decision candidate. Its exact-head checks must complete against the updated main before merge.

This update does not change the Preview 6 NO-GO decision or the requirement to refactor PR #351's full-scope release gate without the withdrawn internal schedule.
