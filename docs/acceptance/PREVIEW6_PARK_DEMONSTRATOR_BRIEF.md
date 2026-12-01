# ZTF Classifier — Preview 6 Park Demonstrator Brief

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

The candidate build includes `desktop-build-manifest.json` and `SHA256SUMS.txt`. The exact-commit `preview6-runtime-evidence-manifest.json` is generated only by the gated publication workflow after all required evidence and owner confirmations pass. It is not present in an ordinary CI candidate artifact.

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

The StarEmbed dataset is not included in the installer and is not used to train a Preview 6 model. Its source-release lineage and rights review remain open. No alternative labelled cohort has been approved for training. ALeRCE outputs are reference/weak labels, not independent astrophysical ground truth.

## 5. Installation and security

- Use the supplied Windows installer and follow the Quick Start guide.
- Verify the installer and documentation with `SHA256SUMS.txt` before use.
- The installer is **unsigned and checksummed**. It is not digitally signed.
- The installation, launch, GUI smoke, and uninstall checks run on a hosted Windows runner. A separate target-machine acceptance test is not recorded.
- Do not use Preview 6 as the basis for autonomous decisions or scientific classification claims.

## 6. Worksheet alignment

Preview 6 claims the bounded capabilities mapped to WKS-01, WKS-03, WKS-04, WKS-11, WKS-12, WKS-13, and WKS-15.

WKS-02, WKS-05 through WKS-10, and WKS-14 remain in the development plan. This scope follows AP-02-140503 Section 2-10, which states that capabilities that are not implemented or validated must remain in the development plan.

Preview 6 demonstrates only part of Phase 1. It does not complete Phase 1 under worksheet Section 4-1 because the required labelled subset has not been accepted. Phases 2–4 are not complete.

## 7. Evidence and distribution

Before publication, the gated release workflow must generate the runtime evidence manifest. A candidate installer without that manifest is not a complete release evidence package. The final release package must include the manifest and checksum file.

Public distribution requires confirmation of the applicable Park evaluation/distribution terms and the rights for the software and dependencies that are actually shipped. No StarEmbed training data or model is part of this release.

**This brief describes a demonstrator scope. It is not a scientific validation report, a model card, or a certification of classification performance.**
