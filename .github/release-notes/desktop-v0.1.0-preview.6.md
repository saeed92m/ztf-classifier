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

Verified on PR head `84867ce678baf77e80157bbb7bd1cfc4e3ff4873` using GitHub merge ref `c22167c737aaac89bfc40a72fc83d3aa514ead7d`:

- Product Scope Audit: passed.
- CodeQL: passed.
- DR24 Batch Workbench UI Contract: passed; browser feature-action and workspace-restoration tests passed.
- Live DR24 HATS feature smoke: passed for three pinned OIDs. The report records source payload hashes, selected epochs, feature schema, input hash and feature status `NOT_EVALUATED`.
- Windows one-folder build, frozen-app self-test and WebView2 GUI smoke: passed.
- Quick Start and User Manual PDFs: generated.
- NSIS Preview 6 installer: built.
- Silent install, launch and uninstall: passed on a clean hosted Windows runner.
- SHA-256 manifest: generated and verified.
- Candidate artifact: `15274945702`, 174,445,429 bytes. Installer SHA-256: `9210fc8b43125b84b92576b1e1b996a05c217f7a8c2fcbf27c1df6dfda87d8a7`.

Limitations of this evidence:

- Full CI lint failed on this head because of export/import ordering. The ordering fixes and canonical feature-output hash were committed later. Final-head CI and Windows rerun are pending.
- The Scientific Validation workflow completed, but source-backed scientific validation jobs were skipped. No scientific validation claim is made.
- Hosted Windows acceptance is not Park target-machine acceptance.

## Distribution and release gate

**Release decision: NO-GO.**

Do not create the `desktop-v0.1.0-preview.6` tag or publish a GitHub pre-release until:

1. All 15 Park worksheet claims have matching, verified evidence.
2. Independent scientific evaluation and all required model gates pass.
3. Clean-machine acceptance is recorded.
4. Park evaluation and distribution terms are confirmed in writing.
5. The release notes are updated with exact commit hashes, workflow run IDs, test outcomes, compatibility, upgrade instructions and remaining risks.

Preview 5 tags, assets and release notes remain unchanged.


## Latest exact-head verification — 2026-11-29

Current PR #329 head: `10aec8f79aa18855f03f8f6bbcb7738259456d6e`.

- CI run [46277853378](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853378): all eight jobs passed; **822 passed, 14 skipped, 9 warnings**.
- CodeQL [46277853331](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853331): passed.
- Product Scope Audit [46277853342](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853342): passed.
- DR24 Batch Workbench UI Contract [46277853368](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853368): passed.
- Scientific Validation [46277853428](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853428): benchmark/lifecycle contracts passed; source provenance, DR24/ALeRCE and historical-reference jobs were skipped. This is not scientific model validation.
- Windows Desktop Preview Build [46277853468](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853468): installer build, frozen-app self-test, WebView2 GUI smoke, silent install, installed-app self-test, launch, uninstall and user-data preservation passed.
- The live DR24 smoke was skipped because `run_heavy=true` was not supplied. The build manifest records `dr24_live_smoke_status=NOT_RUN`.
- Temporary Actions artifact: ID `15316079760`, size 174,472,771 bytes, archive SHA-256 `81ae6ef9497cd8d66a5762837a5345ef3b8c789e3575f6c45dccf625a065fbad`. This is not a public release.
- The GitHub publish job was skipped. No Preview 6 tag or release exists.

The worksheet contains 15 mapped claims (WKS-01–WKS-15). It does not set a fixed 100,000-light-curve minimum. The Project Owner's active Preview 6 scope reset defers the separate 100,000-light-curve target until after Preview 6. Do not treat it as a Preview 6 acceptance gate.

**Release decision remains NO-GO.** The current feature action reports `classification_status=NOT_EVALUATED`. The labelled cohort, accepted classifier, calibration, abstention, distinct anomaly evaluation, SHAP, independent/temporal validation, full end-to-end installed workflow, Park target-machine acceptance and written evaluation/distribution terms remain incomplete.


## Latest exact-head verification — 2026-11-30

PR #329 head: `80fd2ce6d5bcad696593c95484c2551d62ed4b0b`.

- CI [46323070252](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070252): all 8 jobs passed; **824 passed, 14 skipped, 9 warnings**; 83% total coverage.
- CodeQL [46323070814](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070814): passed.
- Product Scope Audit [46323070261](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070261): passed.
- DR24 Batch Workbench UI Contract [46323070251](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070251): passed; this was the deterministic offline browser contract.
- Scientific Validation [46323070266](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070266): benchmark/lifecycle contract passed. Historical ALeRCE, source-provenance and DR24/ALeRCE source-backed jobs were skipped. This is not scientific model validation.
- Windows Desktop Preview Build [46323070255](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070255): hosted Windows runtime, installer, install, launch and uninstall passed. Live DR24 smoke and GitHub publication were skipped.
- Windows artifact ID: `15335252023`; size 174,470,133 bytes; archive SHA-256 `f193d2450abfff5544ea8c271fea4e63b83fbc12bb8b5fe306c1a933c7ddd474`; expires 2026-12-13. This is a temporary Actions artifact, not a GitHub Release.
- The current exact-head build did not run live DR24 acquisition. The manifest must record `dr24_live_smoke_status=NOT_RUN`.
- PR #329 remains open and Draft. No tag or release exists.

The scientific limitations remain unchanged: WKS-02 remains unverified. LEAVES DR1 is the primary conditional label-source candidate because the NADC record is public and displays CC BY 4.0, but its supplied CSV audit differs from the published total by 30 rows, has 81 ASASSN-V cross-band conflicts, and has no DR24 OID association. Its ZTF component is CPVS-derived and excluded from this Preview 6 path; Gaia-derived rows require rights clarification because Gaia@AIP displays CC BY-NC 3.0 IGO; ASAS-SN/Gaia labels are catalogue-derived, and the non-variable sample is a control sample rather than confirmed negative truth. DR24 QC/features remain experimental; model training/comparison, calibration, abstention, anomaly evaluation, SHAP and independent validation are not established; and the installed application does not yet execute the accepted scientific model workflow.

**Release decision remains NO-GO.** The 100,000-light-curve target is deferred and is not a Preview 6 worksheet gate. Do not publish or distribute this candidate until worksheet evidence, clean target-machine acceptance and written Park evaluation/distribution terms are complete.
