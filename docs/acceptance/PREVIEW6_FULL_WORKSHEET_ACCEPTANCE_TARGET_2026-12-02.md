# Preview 6 — Full Park Worksheet Acceptance Target

- Date: 2026-12-02
- Controlling acceptance source: Park acceptance worksheet AP-02-140503 (`261007-091750-354.docx`)
- Delivery target: downloadable, installable Windows application
- Status: **TARGET APPROVED BY PROJECT OWNER; IMPLEMENTATION AND ACCEPTANCE EVIDENCE INCOMPLETE**
- This document supersedes the Phase 1-only Preview 6 release profile as the final delivery target. It does not erase the historical decision or evidence recorded on 2026-12-01.

## 1. Product acceptance rule

Preview 6 is acceptable only when the installed Windows application can demonstrate the functional and technical claims made in the submitted worksheet. A raw-data viewer, a feature-only demonstration, a mock prediction, a notebook detached from the application, or a green CI workflow is not sufficient.

All 15 worksheet items WKS-01 through WKS-15 remain visible in the acceptance ledger. Each applicable functional claim must have an operational demonstration and inspectable evidence. A claim is PASS only after exact-release-commit evidence has been reviewed. Otherwise it remains BLOCKED or PARTIAL and must not be presented as complete.

WKS-14 is documentary-only. Preserve the original submitted AP-02-140503 worksheet without edits. Record the four phase names, their stated durations, budgets and outputs, then map actual evidence and deviations to those original entries. The submitted month-by-month grid has no phase start/end assignments. Do not invent month allocations, overlaps, dates or a replacement internal execution calendar. WKS-14 is not a software feature.

## 2. Full worksheet acceptance matrix

| ID | Worksheet claim | Required behavior in the installed product | Minimum acceptance evidence |
|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | Select DR24 explicitly; retrieve real light curves; preserve native identifiers, time and photometry semantics; show failures and missing data | Pinned live retrieval, query/source/release metadata, row counts, raw payload hashes, repeatability and failure-mode tests |
| WKS-02 | Traceable data management and labelled public data | Use an approved, rights-reviewed labelled source; preserve source labels, identifiers, taxonomy, exclusions and ambiguity; build a reproducible training cohort | Immutable source revision, file hashes, license/rights record, label provenance, identity adjudication policy, inclusion/exclusion ledger, dataset manifest and leakage-safe object splits |
| WKS-03 | Preprocessing and quality control | Execute documented QC and preprocessing on irregular/noisy light curves; expose exclusions and reasons | Versioned policy, source-native semantics, tests for flags, missing values, invalid errors, cadence and edge cases; QC report and hashes |
| WKS-04 | Scientific feature engineering | Extract a versioned feature set from eligible observations in the product workflow | Feature schema/order, numerical reference tests, input/output hashes, provenance and reproducible extraction |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | Train and compare the specified model families on the approved labelled cohort; run predictions in the application | Training configuration, source-group-aware split manifest, model artifacts/hashes, per-class metrics, confusion matrices, comparison report and reproducible inference |
| WKS-06 | Calibrated confidence and uncertainty | Return probabilities only when calibration is fitted and validated; show uncertainty tied to the exact model | Held-out calibration protocol, reliability/calibration metrics, calibration artifact/hash, uncertainty diagnostics and tests |
| WKS-07 | Abstention when evidence is insufficient | Refuse a definitive class when evidence is weak, missing or out of domain; explain the abstention reason | Versioned rejection rule, coverage-risk curve, threshold selection evidence, low-evidence/OOD tests and UI/API states |
| WKS-08 | Anomaly detection | Provide a distinct anomaly score/method, not a renamed classifier confidence or OOD score | Method/version, separate anomaly output, declared evaluation design, controls, limitations and reproducible results |
| WKS-09 | Explainability, including SHAP evaluation | Generate explanations for actual model outputs from the installed application | SHAP/TreeSHAP method, per-object explanations, feature mapping, reproducibility and sanity/stability checks |
| WKS-10 | Independent, leakage-aware scientific evaluation | Evaluate on independent objects/sources not used for training or calibration | Predeclared object/source split, immutable independent data, class-wise and aggregate metrics, calibration/abstention/anomaly results, leakage audit and limitations |
| WKS-11 | Installable application and analytical dashboard | Install and launch on clean supported Windows; run the complete scientific workflow from the GUI | Installer hash/signature status, clean-machine install/launch/uninstall evidence, GUI demonstration recording/logs, failure states and end-to-end acceptance script |
| WKS-12 | API and batch processing | Expose the same validated workflow through API and bounded batch operations | API contract tests, authentication/error handling, batch parity with GUI, deterministic outputs, provenance and resource-limit evidence |
| WKS-13 | Reports and exports | Generate downloadable scientific reports and machine-readable results from persisted runs | Report/export examples with source, dataset, model, schema, metrics, limitations and hashes; round-trip and reproducibility tests |
| WKS-14 | Four submitted phases and six-month total | Preserve the original worksheet. Provide a documentary mapping from each of its four phases, stated duration, budget and planned output to actual artifacts and recorded deviations. Do not assign months to phases because the submitted month grid is blank. | Unaltered submitted worksheet; phase-to-artifact traceability; actual completion/deviation record; owner review. No invented dates or internal schedule. |
| WKS-15 | Documentation and commercialization preparation | Provide complete user/developer documentation and truthful software-registration, licensing and commercialization status | User manual, quick start, API/developer docs, model/data cards, release notes, support/upgrade instructions, rights/licensing record and commercialization checklist |

## 3. Required end-to-end Park demonstration

The final demonstration must use the installed Preview 6 application and a documented sample manifest. It must show, in order:

1. Start the installed application and create/select a workspace.
2. Select ZTF DR24 and retrieve a pinned sample. Show source provenance and retrieval status.
3. Inspect the light curve and QC report. Show rejected observations and reasons.
4. Run versioned feature extraction and inspect the feature schema and hashes.
5. Load the approved model and show its model/data/feature lineage.
6. Run classification, calibrated confidence, uncertainty and abstention. Include at least one valid prediction and one justified abstention, if the approved evaluation supports both.
7. Run the separate anomaly method and inspect its score and explanation.
8. Open a SHAP explanation for an actual prediction.
9. Run the same supported analysis through API and batch paths and compare results.
10. Export a scientific report and machine-readable result. Verify provenance and checksums.
11. Show the independent evaluation summary, split definition, limitations and model card.
12. Present WKS-14 as a documentary crosswalk to the original four submitted phases and their stated durations, budgets and outputs. Show actual evidence and deviations without changing the worksheet or filling its blank month grid.

No synthetic prediction, fabricated confidence, mock anomaly score or fixture-only result may be shown as a live scientific result. If a capability is unavailable, the application must state that clearly.

## 4. Non-negotiable scientific controls

- Preserve the frozen v0.2.0 baseline and Preview 5. Do not overwrite, relabel or silently substitute historical artifacts.
- ALeRCE labels are reference/weak labels, not independent astrophysical ground truth.
- Do not train on an unapproved or rights-unclear dataset.
- Keep training, calibration and independent evaluation objects disjoint. Record grouping and split hashes.
- Do not merge DR24 OIDs or filters without a validated identity/grouping rule.
- Do not use OOD score as a substitute for scientific anomaly detection.
- Do not report calibrated probabilities until calibration has been fitted and evaluated on an appropriate held-out set.
- Do not claim model performance from fixture tests, synthetic data, or source retrieval success.
- Preserve the CPVS discrepancy as an explicit unresolved scientific issue. It is not silently resolved by Preview 6 and must not be hidden in reports.
- Do not expand this release into unrelated CIN, cross-platform packaging or other roadmap work unless a worksheet claim requires it.

## 5. Release gates

Publication remains NO-GO until:

1. Every WKS item has a reviewed status and supporting evidence; all functional claims in the final release scope are PASS.
2. The approved labelled dataset, model artifact, feature schema, calibration, anomaly method and evaluation report are immutable and traceable.
3. The installed GUI, API, batch, reporting and export paths demonstrate the same accepted workflow.
4. Exact-release-commit CI, scientific validation, CodeQL, product-scope and Windows build checks pass. Source-backed jobs must not be skipped where required by the acceptance matrix.
5. A clean target Windows machine install and Park demonstration are recorded.
6. The owner-confirmed Park evaluation/distribution terms and third-party rights review are recorded in the private release evidence package.
7. Installer, model, dataset manifest, reports, documentation and all release assets have verified SHA-256 hashes and accurate signature/licensing statements.

No publication workflow confirmation can override a failed scientific or product acceptance gate.


## Final submitted Park package — 2026-12-28

The Project Owner confirms that the final Park application and presentation have been submitted. Use the [Final Park submission package — 2026-12-28](acceptance/PARK_FINAL_SUBMISSION_PACKAGE_2026-12-28.md) as the source for the submitted product description, applications, commercial estimates, budget, 12-month plan, funding and requested Park support. Earlier draft commercial figures in this dated document are historical and are superseded for the submitted application; they are not deleted.

This addendum does not change the technical WKS acceptance requirements, the frozen v0.2.0 scientific baseline, implementation status, scientific validation, Preview 6 release status or Park acceptance. Submitted future capabilities remain unverified until supported by exact product and scientific evidence.
