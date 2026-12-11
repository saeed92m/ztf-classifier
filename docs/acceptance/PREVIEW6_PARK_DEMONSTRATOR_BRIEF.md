# ZTF Classifier — Preview 6 Park Demonstrator Brief

> **Status update — 2026-12-02:** This brief describes the historical Phase 1 DR24 feature-analysis demonstrator. It is not the final Park acceptance brief. The Project Owner now requires Preview 6 to demonstrate the full worksheet AP-02-140503 (WKS-01–WKS-15) in the installed Windows application. This document must be replaced by a complete end-to-end demonstrator brief after the full workflow is implemented and verified. See [the full worksheet acceptance target](PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md).

**Date:** 2026-12-01  
**Release profile:** Phase 1 experimental DR24 feature-analysis demonstrator  
**Product version:** Windows Desktop Preview 0.1.0-preview.6  
**Scientific status:** Feature analysis only; classification is `NOT_EVALUATED`

## 1. Purpose

Preview 6 demonstrates a bounded, reproducible workflow for retrieving public ZTF DR24 light curves, applying documented quality policies, calculating DR24-native features, and reviewing or exporting the results through a Windows desktop workbench and API.

This is an experimental demonstrator. It is not a validated astronomical classifier and it is not a production research instrument.

## 2. Capabilities included

| Capability | Preview 6 implementation |
|---|---|
| Public data acquisition | Retrieve pinned ZTF DR24 light curves through the IRSA HATS service |
| Provenance | Record source metadata and SHA-256 hashes for retrieved payloads and feature outputs |
| Quality control | Apply the documented `strict_clean` policy; retain the separate `likely_usable` policy for controlled analysis |
| Feature engineering | Calculate the versioned 56-slot DR24-native feature schema |
| Desktop application | Windows GUI for the bounded DR24 acquisition and feature-analysis workflow |
| API | Retrieve individual light curves and perform bounded multi-object acquisition |
| Exports | Export raw JSON and a Markdown feature-analysis report |
| Documentation | User Manual, Quick Start, release notes, and this demonstrator brief |

The exact release commit, workflow results, report hashes, installer hash, and document hashes are recorded in the accompanying `preview6-runtime-evidence-manifest.json` and `SHA256SUMS.txt`.

## 3. Scientific limitations

- The DR24 feature path does not invoke a classification model.
- The classification result is always `NOT_EVALUATED` in this Preview 6 workflow.
- Feature values are experimental outputs. They are not validated class predictions.
- Feature extraction operates on one DR24 OID and its native filter at a time.
- The application does not group nearby OIDs or assert that different OIDs identify the same physical source.
- The application does not apply time-system conversion or colour correction.
- The source HMJD value is retained as supplied by DR24. It represents heliocentric-based MJD at exposure midpoint.
- A bounded live smoke test does not establish full-catalogue completeness, throughput, or scientific performance.
- No labelled training cohort or trained model is included in this release.

## 4. Capabilities that remain in the development plan

The following capabilities are not claimed as complete in Preview 6:

- Labelled training-data acceptance and provenance (WKS-02)
- XGBoost/LightGBM model training and comparison (WKS-05)
- Probability calibration and uncertainty estimation (WKS-06)
- Abstention and rejection evaluation (WKS-07)
- Scientific anomaly/OOD detection (WKS-08)
- SHAP model explanations (WKS-09)
- Independent model evaluation (WKS-10)
- Completion of all four worksheet phases (WKS-14)

The StarEmbed dataset is not included in the installer and is not used to train a Preview 6 model. Its source-release lineage and rights review remain open.

## 5. Installation and security

- Use the supplied Windows installer and follow the Quick Start guide.
- Verify the installer and documentation with `SHA256SUMS.txt` before use.
- The installer is **unsigned and checksummed**. It is not digitally signed.
- The installation, launch, GUI smoke, and uninstall checks run on a hosted Windows runner. A separate target-machine acceptance test is not recorded.
- Do not use Preview 6 as the basis for autonomous decisions or scientific classification claims.

## 6. Worksheet alignment

Preview 6 claims the bounded capabilities mapped to WKS-01, WKS-03, WKS-04, WKS-11, WKS-12, WKS-13, and WKS-15.

WKS-02, WKS-05 through WKS-10, and WKS-14 remain in the development plan. This scope follows AP-02-140503 Section 2-10, which states that capabilities that are not implemented or validated must remain in the development plan.

Preview 6 demonstrates Phase 1 functions. It does not claim that all four planned phases are complete.

## 7. Evidence and distribution

The runtime evidence manifest identifies the exact source commit and records the relevant GitHub Actions runs, test results, and SHA-256 hashes. The manifest and checksum file must accompany the installer.

Public distribution requires confirmation of the applicable Park evaluation/distribution terms and the rights for the software and dependencies that are actually shipped. No StarEmbed training data or model is part of this release.

**This brief describes a demonstrator scope. It is not a scientific validation report, a model card, or a certification of classification performance.**

## Superseding owner decision — 2026-12-03

This brief must be read with the full worksheet acceptance target. Preview 6 is not a raw-data-only or feature-only demonstrator. It must implement and demonstrate all 15 software claims in the submitted worksheet within the installed application. The Preview 5.5 UI/UX remains frozen.

The later internal six-month execution schedule is withdrawn. Preserve the original worksheet and its own four-phase record. WKS-14 is documentary; it is not a software feature or an active internal calendar. No WKS claim is PASS without exact-release product evidence.

See [Preview 6 Status Review — 2026-12-03](PREVIEW6_STATUS_REVIEW_2026-12-03.md).
