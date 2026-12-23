# ZTF Classifier — Handbook v3.3

**Revision date:** 2026-12-23  
**Status:** Current operational handbook candidate  
**Reviewed main:** `4a84ff1bee167b410e200159e2a235fff54fa3d0`  
**Repository:** https://github.com/saeed92m/ztf-classifier

## 1. Authority and scope

GitHub is authoritative for source code, commits, workflows, releases and repository artifacts. Notion is the project knowledge base for owner decisions, governance, review sessions and private project knowledge. The current public documentation must link to the current evidence snapshot.

The controlling Preview 6 acceptance source is the unchanged Park worksheet AP-02-140503. WKS-01–WKS-15 are internal traceability aliases. The target is a downloadable, installable Windows application that demonstrates the full accepted worksheet workflow. A raw-data viewer or feature-only demonstrator is not the final delivery.

The Project Owner retired the former external catalogue-membership reconstruction research line. It is not an active Preview 6 task, blocker, acceptance criterion, test dependency, report item, release item or progress denominator. Historical records remain only for audit traceability. This scope decision does not claim that the old scientific discrepancy was resolved.

## 2. Current verified state — 2026-12-23

| Area | Status | Evidence and limits |
|---|---|---|
| Software release | v1.0.1 published | Software release only; not scientific model acceptance. |
| Scientific baseline | v0.2.0 frozen | 150 objects, 15 ALeRCE reference classes, 42 features, frozen class order and historical cutoff. |
| Windows desktop | Preview 5 latest published | Preview 6 is not published. |
| Preview 6 | NO-GO | No final accepted WKS evidence set or current-main clean Windows acceptance. |
| Main engineering CI | PASS | Run 50607860065 on main commit 4a84ff1; eight jobs passed. |
| CodeQL | PASS | Run 50607860016. |
| Product Scope Audit | PASS | Run 50607859904. |
| Scientific Validation | PARTIAL | Contract job passed in run 50607859990; three source-backed jobs were skipped. |
| DR24 native features | Experimental | Separate 56-slot schema; not compatible with v0.2 42-feature inference. |
| Labelled cohort | BLOCKED | Candidate datasets and experimental cohorts exist, but no Preview 6 cohort is approved. |
| Original v0.2 model artifact | BLOCKED | Original schema-1.0 production artifact is not authenticated in accessible repository evidence; Issue #282. |
| Dependency security | BLOCKED | Issues #444 and #445 remain open. |
| Park distribution terms | BLOCKED | Written limited evaluation terms and third-party rights review remain open under Issue #293. |

The full WKS ledger and exact evidence are in [Project Status & Execution Ledger — 2026-12-23](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-23.md).

## 3. Protected scientific baseline

Preserve the following baseline without silent changes:

- Baseline release: v0.2.0.
- Benchmark: 150 objects, 15 classes, 10 objects per class.
- Label source: ALeRCE reference/weak labels, not independent astrophysical ground truth.
- Feature schema: 42 features, frozen order and semantics.
- Model identity: `baseline_v0.2`.
- Historical cutoff: 59447.224132.
- Existing artifact and provenance contracts.

The original schema-1.0 production artifact has not been recovered and independently authenticated in accessible repository evidence. A schema-1.1 lab-smoke artifact is not a replacement. Do not claim production inference is available without an authenticated compatible artifact and calibration state.

New datasets, features and models require distinct identities, lineage, schemas and evaluation protocols. The experimental DR24 56-slot feature schema and ALeRCE 142-feature experiments are not substitutes for the frozen v0.2 42-feature schema.

## 4. Data and identity rules

1. Preserve raw source values and metadata.
2. Keep ZTF catalogue OIDs separate from astrophysical source identity.
3. Preserve confirmed, probable, ambiguous, unmatched and rejected association states where supported by the relevant contract.
4. Do not promote a spatial candidate to confirmed identity without calibrated evidence and ambiguity controls.
5. Do not silently combine filters, fields, quadrants or different surveys.
6. Keep raw observations, normalized observations, features, predictions and scientific conclusions as distinct records.
7. Treat ALeRCE outputs as reference-system labels/predictions, not independent ground truth.
8. A metadata-only DR24 Objects Table row is not a labelled light curve.
9. Do not treat OOD as scientific anomaly evidence.
10. Preserve source, dataset revision, license, query, hashes, transformations, feature schema, model identity, software commit and validation status.

### Current source evidence

- ALeRCE current TAP acquisition: draft PR #441 reports 150 unique ZTF-survey OIDs from current classifier v2.2.0. The mapping of its internal numeric OIDs to DR24 remains NOT_ESTABLISHED.
- ALeRCE weak-label cohort: draft PR #437 reports 123,496 labelled OIDs and 117,591 source groups. This is experimental and not approved for Preview 6.
- Experimental model run: draft PRs #438/#440 report model and calibration diagnostics against weak catalogue labels. Independent evaluation approval remains NOT_GRANTED.
- SCoPe: the corrected audit method was committed in main at 4a84ff1. The exact-head rerun is still required before using object-group counts or label profiles. No training approval is granted.
- DR24–ALeRCE matching: draft PR #446 uses spatially stratified sampling and a positive control. Identity mapping remains NOT_ESTABLISHED until its exact-head validation passes and is reviewed.

## 5. Acceptance status and release gates

The 15-item acceptance status is recorded in the current ledger. No WKS item is promoted to final PASS in this review.

Preview 6 publication remains NO-GO until:

1. Every applicable WKS claim has reviewed evidence tied to the exact release commit.
2. The labelled cohort, identity policy, rights, model, feature schema and evaluation protocol are approved.
3. Calibration, abstention, anomaly, SHAP and independent evaluation meet their predeclared scientific criteria.
4. GUI, API, batch, reports and exports demonstrate the same accepted workflow.
5. Exact-release engineering, scientific, security, product-scope and Windows checks pass. Required source-backed jobs must run; skipped jobs are not passes.
6. A clean target Windows installation and owner-run demonstration are recorded.
7. Written Park evaluation/distribution terms and third-party rights review are recorded.
8. Release assets, manifests and documentation have verified hashes and accurate licensing/signature statements.

A green CI workflow or successful installer build does not establish scientific validity or Park acceptance.

## 6. Security and dependency policy

- Keep dependency locks synchronized across supported platforms.
- Do not suppress advisories or lower audit thresholds to obtain a green workflow.
- Issue #444 tracks Pillow CVE-2026-137940. The portable locks still use Pillow 13.0.0; the attempted direct VCS fix did not build on both target platforms.
- Issue #445 tracks LightGBM CVE-2026-92786. Draft PR #443 proposes quarantine, but WKS-05 still requires the specified XGBoost/LightGBM comparison.
- A dependency audit that passed on an earlier commit does not close a later advisory.

## 7. Engineering and evidence rules

1. Find root causes before changing code or methodology.
2. Add regression tests for every verified defect.
3. Preserve fail-closed scientific gates.
4. Never change baseline artifacts, features, class order, taxonomy or acceptance thresholds to make CI pass.
5. Separate unit/contract tests from live source-backed validation.
6. Record skipped and failed tests explicitly.
7. Keep secrets, private data and raw scientific datasets out of Git.
8. Do not merge or publish a draft branch as if it were accepted evidence.
9. Keep documentation aligned with the actual code and exact-head workflow evidence.
10. Record the source revision, blob/artifact hashes, command, environment and result for reproducible evidence.

## 8. Long-term architecture direction — deferred

The product vision is a broader Astronomical Data Analysis and Discovery Platform. Potential future areas include multi-source astronomical data integration, rare-object discovery, explainable scientific analysis, human-in-the-loop/citizen-science workflows, research dataset management, additional surveys and optional heterogeneous computing.

These are strategic directions, not current Preview 6 capabilities. The Cosmic Intelligence Network (CIN) and AOIC identity engine remain design/research work unless a separately reviewed implementation is merged and validated. Phase 0 heterogeneous-computing work is design-only. CPU remains the required reference path; GPU/NPU and cross-platform UI migration are deferred.

Do not add future platform scope to the Preview 6 critical path without a new written owner decision.

## 9. Operating sequence

1. Complete the corrected SCoPe audit rerun and record the actual output, hashes and limitations.
2. Complete spatially stratified DR24–ALeRCE identity diagnostics with positive controls.
3. Resolve dependency security issues with reproducible Linux and Windows evidence.
4. Review source rights, label provenance, identity fidelity and cohort splits.
5. Approve the WKS-05 model comparison protocol and execute it on an approved cohort.
6. Complete calibration, abstention, anomaly, SHAP and independent evaluation.
7. Integrate the accepted pipeline across GUI, API, batch and reporting.
8. Build and verify the exact Preview 6 candidate on Windows.
9. Complete clean-machine owner acceptance and Park handover.

## 10. Progress reporting

Do not publish an overall percentage without a fixed, weighted acceptance denominator. Report each WKS item as PASS, PARTIAL, BLOCKED, NOT VERIFIED or NOT RUN, with exact evidence and date. A skipped job is NOT RUN, never PASS.

## 11. Related documents

- [README](../README.md)
- [Project Status & Execution Ledger](PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-23.md)
- [Preview 6 Roadmap](roadmap/PLATFORM_EXPANSION_ROADMAP.md)
- [Preview 6 Readiness Audit](acceptance/PREVIEW6_READINESS_AUDIT_2026-12-23.md)
- [Full worksheet acceptance target](acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md)
- [Model Card](MODEL_CARD.md)
- [Data Card](DATA_CARD.md)
- [Architecture v0.3](architecture/ARCHITECTURE_v0.3.md)
- [AOIC identity architecture](architecture/AOIC_IDENTITY_AND_CROSSMATCH_ARCHITECTURE_v0.1.md)
- [Documentation Index](DOCUMENTATION_INDEX.md)
