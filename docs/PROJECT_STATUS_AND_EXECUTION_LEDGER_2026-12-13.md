# ZTF Classifier — Current Status & Execution Ledger

**Snapshot date:** 2026-12-13  
**Status:** PREVIEW 6 — NO-GO  
**Repository:** https://github.com/saeed92m/ztf-classifier  
**Acceptance source:** unchanged 10-page Park worksheet AP-02-140503, including the explicit CPVS scientific-revalidation commitment in §2-10  
**Internal traceability:** WKS-01–WKS-15

## 1. Authority and protected baselines

- AP-02-140503 is the only Preview 6 acceptance reference. WKS-01–WKS-15 are internal traceability aliases. Worksheet §2-10 also explicitly requires scientific revalidation of the reconstructed-candidate versus published-CPVS discrepancy until its cause is determined. Track this as a separate scientific-completion commitment under Issue #170; do not assume it is one of WKS-01–WKS-15 or a DR24 product-function gate.
- WKS-14 is documentary evidence for the four phases, their submitted durations and budgets, outputs, and actual deviations. Do not invent dates or fill the blank month grid.
- Preserve the frozen scientific baseline v0.2.0: 150 benchmark objects, 15 ALeRCE reference classes, 42 features, historical cutoff 59447.224132, and schema 1.1 diagnostics. ALeRCE labels are reference labels, not independent astrophysical ground truth.
- Preserve the published desktop Preview 5 and the Preview 5.5 release artifact. The unreleased Preview 6 branch removes only the retired dashboard panel under the later Owner scope decision; the Preview 5.5 artifact itself is unchanged. Preview 5.5 is not the latest public GitHub release.
- The original v0.2.0 model-artifact recovery issue (#282) is closed and deferred until after Preview 6. It is not a separate worksheet acceptance gate.
- No production baseline, model, feature schema, threshold, or published Preview 5.5 artifact was changed. PR #410 archives legacy CPVS product adapters from the DR24 runtime path; the §2-10 scientific-revalidation commitment remains open under Issue #170 and must be included in overall scientific readiness and final handover.

## 2. Repository and release state

- Verified `main` revision: `e355a74f91ae9a01721d68163b018d814d2e8226` (PR #408 merged). All six main-commit workflows passed: CI, CodeQL, Scientific Validation contract, Product Scope Audit, DR24 Workbench UI Contract, and Windows Desktop Preview Build.
- Latest published desktop pre-release: `desktop-v0.1.0-preview.5`, published 2026-11-27.
- Latest Python package release: `v1.0.1`, published 2026-10-07.
- Preview 6 has no published release or public installer asset.
- Preview 6 remains NO-GO. A successful CI run, a hosted installer build, or a temporary Actions artifact does not establish worksheet acceptance or Park readiness.

## 3. Worksheet status

| Claim | Current status | Verified evidence and remaining gap |
|---|---|---|
| WKS-01 — ZTF DR24 light-curve ingestion | PARTIAL | The bounded retrieval in [run 48894577747](https://github.com/saeed92m/ztf-classifier/actions/runs/48894577747) returned 200/200 OIDs and 21,365 epoch rows across 20 successful batches; no OIDs were missing and no batch failed. The downloaded artifact (ID 16585553685) was independently hashed and audited in [the artifact report](scientific/evidence/DR24_200_OID_FULL_LIGHTCURVE_QC_ARTIFACT_AUDIT_2026-12-13.md). Its code revision differs from PR #402 head. In [run 48974341079](https://github.com/saeed92m/ztf-classifier/actions/runs/48974341079), the live retrieval job was SKIPPED. Source reads were not atomic, so this is supporting evidence, not exact-head acceptance. The acquisition job ran for 91.15 minutes; do not repeat it without explicit owner approval for the Actions budget. |
| WKS-02 — labelled public data and traceable data management | BLOCKED | No approved, pinned, rights-reviewed labelled cohort with complete label provenance, source identity handling and leakage-safe splits is accepted. PRs #388 and #389 remain Draft. |
| WKS-03 — preprocessing and quality control | PARTIAL | The 200-OID diagnostic QC report covered 21,365 rows: no missing/zero-epoch OIDs, epoch-count mismatches, filtercode/filterid mismatches, duplicate HMJD values, non-finite HMJD/mag/magerr values or non-positive magnitude errors. It recorded 19,720 zero-flag rows and 1,645 non-zero-flag rows, but performed no row filtering. The run is not exact-head evidence and does not approve a production QC policy. |
| WKS-04 — scientific feature engineering | PARTIAL | The separate 56-slot DR24-native schema is experimental. PR #408 is merged and separates raw acquisition provenance from feature-QC provenance; its exact-head checks and six main-commit workflows passed. PR #409 records cross-runtime feature-output hash differences; the root cause is not established. Do not change algorithms or weaken tolerances without evidence. |
| WKS-05 — XGBoost/LightGBM classification and initial evaluation | BLOCKED | No accepted DR24 training cohort or reproducible XGBoost/LightGBM comparison on that cohort is evidenced. Existing exploratory experiments do not establish this claim. |
| WKS-06 — calibrated confidence and uncertainty | NOT VERIFIED | No accepted Preview 6 model has a verified calibration report tied to a pinned calibration split. |
| WKS-07 — abstention | NOT VERIFIED | No accepted end-to-end abstention policy with coverage/risk evidence is demonstrated in the installed application. |
| WKS-08 — anomaly detection | NOT VERIFIED | A distinct scientific-anomaly method and its evaluation are not evidenced. OOD scores are not a substitute. |
| WKS-09 — explainability / SHAP | NOT VERIFIED | No reproducible SHAP evidence on an accepted Preview 6 model and cohort is evidenced. |
| WKS-10 — independent scientific evaluation | NOT VERIFIED | No independent, leakage-aware evaluation report on an approved cohort is evidenced. |
| WKS-11 — installable application and dashboard | PARTIAL | PR #406 passed hosted Windows runtime, installer, install/launch/uninstall smoke. Artifact [16631892922](https://github.com/saeed92m/ztf-classifier/actions/runs/49009222591) has SHA-256 `6b29b80e0013a07e850c7f1b356caeaf948369c2fe0b0a813433e68b52a8492e`. Its publication job was SKIPPED. A clean target-machine owner acceptance record is not present. |
| WKS-12 — API and batch processing | PARTIAL | API and batch components exist. The same accepted scientific workflow is not yet demonstrated across desktop, API and batch paths. |
| WKS-13 — reports and exports | PARTIAL | Report and export infrastructure exists. Accepted model, uncertainty, anomaly and explanation outputs are not yet evidenced end to end. |
| WKS-14 — four phases and six-month delivery plan | DOCUMENTARY — INCOMPLETE | The four phases and submitted durations are known. Map planned outputs to actual artifacts, completion status and deviations. Do not fill the blank month grid with invented dates. |
| WKS-15 — documentation and commercialization preparation | PARTIAL | User and developer documentation exists. Limited Park evaluation terms, third-party rights review and complete handover/commercialization evidence remain open. Issue #293 is open. |

No overall percentage is reported. The 15 claims have different evidence requirements and are not a valid unweighted progress denominator. Separately, worksheet §2-10 CPVS scientific revalidation remains OPEN / NOT_PROVEN under Issue #170. It is not automatically one of the WKS aliases, but it is a required scientific-completion commitment and must appear in overall readiness and handover.

## 3A. Cross-cutting scientific commitment from worksheet §2-10

**CPVS membership revalidation: OPEN / NOT_PROVEN.** Worksheet section 2-10, item 5, explicitly requires the discrepancy between the reconstructed candidate set and the published CPVS reference to be followed as scientific revalidation until its cause is determined. This is not automatically one of WKS-01–WKS-15 and is not part of the DR24 product runtime path. It remains a required scientific-completion commitment. Track it in [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170), the overall scientific risk register, and final handover.

Historical counts (781,602 parent objects; 730,184 published references; 741,786 reconstructed candidates; 11,602 candidate-only; zero reference-only) are **not current verified results**. Reverify the exact source artifacts, dataset versions, full object-level IDs, schemas and hashes before reporting these figures as current. Required evidence includes the fixed 100-object diagnostic, a predeclared 1,000-object sample from the full parent including members and non-members, full false-positive/false-negative accounting, traceability to source records, review of the 55 control objects, 45 residual groups and MGPR/photometry lineage, and a source-backed root-cause analysis. Do not promote the four-field or per-band-count hypotheses to production rules. Do not place CPVS candidates in the WKS-02 labelled cohort or change production selectors.

## 4. Current open pull requests

| PR | Purpose | Latest verified state | Interpretation |
|---|---|---|---|
| [#402](https://github.com/saeed92m/ztf-classifier/pull/402) | WKS-01 deterministic DR24 sample, QC and bounded retrieval | OPEN / DRAFT; CI, sample-definition check, Scientific Validation, CodeQL, Product Scope and UI Contract passed | The live DR24 sample-build/retrieval job was SKIPPED. Separate run [48894577747](https://github.com/saeed92m/ztf-classifier/actions/runs/48894577747) returned 200/200 OIDs and 21,365 epochs on a different commit; see the linked artifact audit. This is supporting evidence only. |
| [#406](https://github.com/saeed92m/ztf-classifier/pull/406) | Full worksheet Windows build profile | OPEN / DRAFT; CI, Scientific Validation, CodeQL, Product Scope and Windows build passed | Hosted install/launch/uninstall smoke passed; publication job skipped. This is not owner clean-machine acceptance. |
| [#408](https://github.com/saeed92m/ztf-classifier/pull/408) | Separate raw acquisition and feature-QC provenance | MERGED to main as `e355a74f91ae9a01721d68163b018d814d2e8226` | Exact-head tests and Windows smoke passed; all six workflows on the merge commit passed. This is provenance engineering, not scientific acceptance. |
| [#409](https://github.com/saeed92m/ztf-classifier/pull/409) | Cross-runtime feature-output reproducibility diagnostic | OPEN / DRAFT; CI, Scientific Validation, CodeQL and Product Scope passed | Numerical differences are recorded; the underlying runtime/math-library cause remains unresolved. |
| [#410](https://github.com/saeed92m/ztf-classifier/pull/410) | Owner scope and documentation synchronization | OPEN / DRAFT; exact-head CI and Windows checks were running at the latest snapshot | Not merged. Recheck workflows against the current head after all scope-document corrections. |
| [#388](https://github.com/saeed92m/ztf-classifier/pull/388) and [#389](https://github.com/saeed92m/ztf-classifier/pull/389) | WKS-02 source identity/provenance and rights register | OPEN / DRAFT | Required input to labelled-cohort approval; neither PR alone approves the cohort. |

## 5. Verified Windows build evidence

PR #406 run [49009222591](https://github.com/saeed92m/ztf-classifier/actions/runs/49009222591) completed successfully:

- Windows runtime, installer and install/uninstall smoke: PASS.
- Installer artifact: ID 16631892922.
- Artifact SHA-256: `6b29b80e0013a07e850c7f1b356caeaf948369c2fe0b0a813433e68b52a8492e`.
- Publish GitHub Windows preview pre-release: SKIPPED.

This confirms a hosted engineering build only. It does not confirm the user's clean Windows acceptance, full worksheet workflow, scientific validity, or Park handover.

## 6. Current blockers

1. WKS-02: approve one pinned, lawful, traceable labelled cohort and its source identity and split contracts.
2. WKS-01/WKS-03: run real DR24 retrieval and QC on the exact candidate commit. The live retrieval job must not be skipped. The prior 200-OID acquisition job ran for 91.15 minutes; another heavy run requires explicit owner approval for the Actions budget.
3. WKS-04: validate the DR24 transformations and feature values against independent numerical references. Investigate the cross-runtime hash differences before changing the algorithm or tolerance.
4. WKS-05: train and compare XGBoost and LightGBM on the approved cohort with source-group-aware, leakage-safe splits.
5. WKS-06–WKS-10: produce calibration, abstention, distinct anomaly, SHAP and independent-evaluation evidence for that model and cohort.
6. WKS-11–WKS-13: connect the accepted workflow to the installed application, API, batch processing, reports and exports.
7. WKS-14/WKS-15: complete the documentary phase crosswalk, handover materials, rights and commercialization preparation.
8. Release: complete clean-Windows owner acceptance and the required distribution authorization before publication.

## 7. Next execution order

1. Complete PR #410 review and verify every latest-head workflow. Keep it Draft and unmerged until all checks pass and its documentation is internally consistent.
2. Run the exact-head source-backed DR24 retrieval and checkpoint/restore tests. Record the input sample, source revision, query, output, hashes and exclusions.
3. Complete WKS-02 source-rights, label-provenance, identity and split review. Do not train on an unapproved cohort.
4. Complete WKS-03/WKS-04 numerical and scientific validation. Preserve the current algorithm and tolerances until a reproducible cause is established.
5. Train and evaluate the new WKS-05 model as a separate model identity. Preserve v0.2.0 unchanged.
6. Complete WKS-06–WKS-10 and integrate their verified outputs through the product.
7. Verify WKS-11–WKS-13 on the installed Windows build and supported API/batch/report paths.
8. Complete WKS-14/WKS-15 evidence, clean-machine owner acceptance and the Park handover package.

## 8. Owner action

Owner action: approve or decline another long-running exact-head DR24 acquisition if that evidence is required; the previous 200-OID acquisition job ran for 91.15 minutes. A clean Windows owner test and any legal/distribution approval remain owner-controlled acceptance steps. No merge, tag, public release, production-data change or paid acquisition is authorized by this ledger.
