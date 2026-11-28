# ZTF Classifier Windows Preview 0.1.0-preview.6

**DRAFT — NO-GO. Do not publish this pre-release.**

This file prepares the Preview 6 release workflow. It is not an authorization to publish a GitHub release or distribute the installer.

## Summary

Preview 6 is an evaluation candidate for the Windows desktop application. It adds an experimental source-native DR24 feature-analysis action. It does not claim that the Park scientific acceptance worksheet is complete.

## Changes

- Preserve desktop workspace session state across workspace navigation.
- Prevent Workbench analysis requests when the object ID is empty.
- Connect indexed IRSA ZTF DR24 HATS light curves to a separate, versioned feature backend.
- Add explicit `strict_clean` and `likely_usable` quality policies.
- Preserve HMJD and native DR24 magnitude semantics.
- Record the source, release, parameter manifest, input SHA-256, feature-order SHA-256 and canonical feature-output SHA-256.
- Add a feature-only API and a DR24 Explorer action.
- Return null for ineligible feature slots. Do not impute missing values.
- Reject mixed OIDs, filters, fields or quadrants. Do not infer physical-source identity.
- Keep the frozen v0.2.0 model contract unchanged.

## Scientific status and limitations

The DR24 feature schema `ztf-dr24-native-feature-v1` is experimental.

- It is not compatible with the frozen v0.2.0 feature schema or model.
- The feature action does not run a classifier.
- It does not return calibrated class probabilities or abstention decisions.
- The quality policies are not approved production masks.
- It does not provide a validated labelled DR24 cohort.
- It does not establish independent model performance.
- Calibrated uncertainty, abstention, scientific anomaly detection and SHAP explanations remain incomplete.
- The four-phase Park acceptance plan remains incomplete.
- A successful CI workflow does not establish scientific validity.

Do not use this preview to make scientific classification claims or research decisions.

## Windows compatibility

- Target: Windows 10/11 x64.
- Microsoft Edge WebView2 Runtime is required.
- The installer is unsigned.
- Verify the SHA-256 checksum before installation.
- The Windows CI build verifies package creation, runtime checks, installation, launch and uninstall on a clean hosted Windows runner. This is not the Park machine's acceptance test.

## Installation and upgrade

1. Download the installer and `SHA256SUMS.txt` from the verified Windows Desktop Preview Build workflow artifact.
2. Verify the installer hash in PowerShell.
3. Close any running ZTF Classifier process.
4. Back up workspace exports before changing the installed version.
5. Install the Preview 6 candidate.
6. Launch the application and verify the API-ready status.
7. Open a workspace and verify the DR24 Explorer.

Do not delete application data during an upgrade. Do not assume that a public release or automatic migration is available.

## Test evidence

Populate this section only after the final exact-head workflow runs complete.

- Format, lint and full test suite: pending.
- Product Scope Audit and CodeQL: pending.
- DR24 Batch Workbench UI Contract: pending.
- Live DR24 HATS feature smoke: pending.
- Windows installer build and install/launch/uninstall: pending.
- Scientific Validation: source-backed scientific validation is not established by a green workflow alone.

## Distribution and release gate

**Release decision: NO-GO.**

Do not create the `desktop-v0.1.0-preview.6` tag or publish a GitHub pre-release until:

1. All 15 Park worksheet claims have matching, verified evidence.
2. Independent scientific evaluation and all required model gates pass.
3. Clean-machine acceptance is recorded.
4. Park evaluation and distribution terms are confirmed in writing.
5. The release notes are updated with exact commit hashes, workflow run IDs, test outcomes, compatibility, upgrade instructions and remaining risks.

Preview 5 tags, assets and release notes remain unchanged.
