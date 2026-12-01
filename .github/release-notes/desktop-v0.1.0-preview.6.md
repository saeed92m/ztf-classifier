# ZTF Classifier Windows Preview 0.1.0-preview.6

**DRAFT — NO-GO. Do not publish this pre-release.**

This file prepares the Preview 6 release workflow. It is not an authorization to publish a GitHub release or distribute the installer.

## Summary

Preview 6 is an evaluation candidate for the Windows desktop application. It adds an experimental source-native DR24 feature-analysis action. It does not claim that the Park scientific acceptance worksheet is complete.

**Superseding scope decision (2026-12-01):** Preview 6 is a partial Phase 1 feature-analysis demonstrator. The WKS-01–WKS-15 identifiers are internal traceability aliases; the official DOCX uses worksheet sections 2-4 through 2-10 and phases 4-1/4-2. Preview 6 claims only WKS-01, WKS-03, WKS-04, WKS-11, WKS-12, WKS-13 and WKS-15. WKS-02, WKS-05–WKS-10 and WKS-14 remain in the development plan under worksheet Section 2-10. The full Phase 1 milestone in Section 4-1 is not complete because its required labelled subset has not been accepted. This supersedes older wording in this file that required all 15 internal WKS items to be PASS. It does not mark development-plan items as PASS. See [Preview 6 Release Scope Decision](../../docs/acceptance/PREVIEW6_RELEASE_SCOPE_DECISION_2026-12-01.md).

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

1. Every in-scope Preview 6 claim has PASS evidence from the exact release commit. The eight development-plan items remain unclaimed. Full acceptance of the four-phase worksheet is a separate, later milestone.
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


## Additional bounded source evidence — 2026-11-30

A push to the broad `ci/heavy/preview6-wks02-leaves-match-20261130` branch unintentionally triggered Scientific Validation run [46367971294](https://github.com/saeed92m/ztf-classifier/actions/runs/46367971294). The source-backed DR24/ALeRCE evidence and source-provenance jobs completed. The immutable historical ALeRCE reference job also completed successfully; no cancellation is now required.

The completed source evidence is limited:

- DR24 Objects Table: 150 unique OIDs, retrieved by deterministic lexicographic selection from one HATS partition. Only `oid`, `ra`, `dec` and `ngoodobsrel` were returned. No labels were returned. 57/150 rows have `ngoodobsrel=0`. This is metadata reachability evidence, not representative light-curve retrieval.
- ALeRCE: 150 unique OIDs and 8 predicted classes. The snapshot contains two classifier-version values and probabilities from 0.15336 to 0.773356; 119/150 are below 0.5. These are reference-system outputs, not independent truth or calibrated project probabilities.
- IRSA DR24 release documentation and ALeRCE TAP capabilities both returned HTTP 200. This is endpoint reachability only.

The intended WKS-02 workflow [46367971325](https://github.com/saeed92m/ztf-classifier/actions/runs/46367971325) failed in a unit test before the NADC download step. It did not download the official LEAVES CSV or query DR24. The test expectation was corrected in the WKS-02 PR branch. Heavy workflow triggers are now separated into dedicated scientific-validation, DR24 API and WKS-02 branch namespaces.

Frozen historical ALeRCE archive integrity was also verified. Artifact `15354045403` records archive `files_for_lc_classifier_SanchezSaez2020.tar.gz`, MD5 `f0c8c47fb530613718a3cf0c4678a3e4`, SHA-256 `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`, and all three required members. This verifies the publisher snapshot's bytes and member inventory only; it does not validate model performance or ground truth.

These additional results do not change the NO-GO release decision. WKS-01 remains partial; WKS-02 remains unverified; model training, calibration, abstention, anomaly detection, SHAP and independent evaluation remain unverified. No Preview 6 acceptance or Park approval is claimed.


## CI validation correction — 2026-11-30

A review of the Format Check logs found a false-pass condition on both PR #329 and PR #338. The job reported `no merge base`, then treated the empty changed-file list as a successful format check. The previous Format Check green statuses are therefore not valid formatting evidence.

The CI workflow now uses full Git history, resolves the merge base explicitly, includes `scripts/research/**/*.py` in format validation, and includes `scripts/research` in Ruff lint. A regression test covers these rules. This correction is implemented on the PR branches but remains unverified until new exact-head CI runs complete.


## Updated WKS-02 and CI evidence — 2026-11-30

This section supersedes earlier statements in this draft that described WKS-02 as unverified or as having no DR24 OID association. Those statements were accurate for the earlier failed run but are no longer the latest status.

### WKS-02 — PARTIAL, not PASS

- Successful workflow [46424633726](https://github.com/saeed92m/ztf-classifier/actions/runs/46424633726) verified the official NADC LEAVES CSV download and exact SHA-256 match, source audit, explicit exclusion ledger, fixed 100-source sample, DR24 Objects Table candidate search and bounded Lightcurves retrieval.
- Successful workflow [46427082638](https://github.com/saeed92m/ztf-classifier/actions/runs/46427082638) added the same-filter OID-pair diagnostic.
- The label CSV has 1,112,515 rows and 1,100,564 unique IDs across four namespaces: ASASSN-V 475,303; ZTFJ 477,947; GaiaID 12,722; AP 134,592. The current pilot uses only ASASSN-V; 625,261 IDs in the other namespaces are not yet matched.
- The NADC record reports 977,953 variable-star and 134,592 non-variable light curves (1,112,545 total), 30 more than the audited CSV row count. The cause remains unresolved.
- The source audit retains 490 ASASSN-V exclusions: 81 conflicting labels and 409 unparseable coordinate designations.
- The fixed 100-source sample found 701 DR24 OID candidates for 64 sources. This is positional candidate evidence, not a representative yield estimate.
- The diverse-source probe retrieved 10/10 OIDs and 3,668 epochs. The same-filter pair probe retrieved 10/10 OIDs for five sources and 3,189 epochs. All requested objects were returned with no query errors.
- The five same-filter pairs have different field IDs and readout channels, with pairwise positional separations of 0.0341–0.1332 arcsec. This is consistent with IRSA's documented per-filter, per-field, per-quadrant ZTF OID model. Multiple OIDs are not automatically multiple astrophysical sources.
- The workflow continues to set `identity_confirmed=false`. No proper-motion propagation or independent Gaia/TNS/spectroscopic identity adjudication was performed.

### CI format-gate correction — VERIFIED

The earlier Format Check false-pass was corrected. The latest verified PR #329 head at the time of the check was `71716de1a9a14f794f0f3f7ed9b087c52804a38d`, run [46426675851](https://github.com/saeed92m/ztf-classifier/actions/runs/46426675851). It resolved the merge base, selected 17 changed Python files, and Ruff confirmed all 17 were formatted. Ruff lint, lifecycle, full test suite and runtime smoke passed on the same head. PR #338 independently verified the correction on head `27bfd4daed77df94417079b92efe83389c29219c`.

The current PR #329 head is `85b1ac88bcc2da94a6b8dc2a797181865a9b6a95`. Its latest CI and Windows build runs are still in progress at this update. Do not treat those runs as passed until they complete.

### Acceptance boundary

WKS-02 remains PARTIAL. The sample is not stratified, and the other three source namespaces are not cross-matched. The LEAVES labels are catalogue-derived and are not independent spectroscopic ground truth. The 100-source pilot is not a complete labelled DR24 training cohort.

The following worksheet evidence remains unproven: accepted XGBoost/LightGBM training and comparison, calibrated probabilities, uncertainty/abstention, separate anomaly evaluation, SHAP, independent object/time validation, stability, and the complete installed end-to-end workflow. Park target-machine acceptance and written evaluation/distribution terms are also outstanding.

**Release decision remains NO-GO.** No tag or release is authorized.


## Latest verified Preview 6 candidate status — 2026-12-01

### Exact PR head and build evidence

- PR: [#329](https://github.com/saeed92m/ztf-classifier/pull/329), still OPEN and Draft.
- Branch head: `5df7572f1058fb2216e14ebed6a994652a166492`.
- Latest exact-head CI: [46527843991](https://github.com/saeed92m/ztf-classifier/actions/runs/46527843991), success.
- CodeQL: [46527843972](https://github.com/saeed92m/ztf-classifier/actions/runs/46527843972), success.
- Product Scope Audit: [46527843953](https://github.com/saeed92m/ztf-classifier/actions/runs/46527843953), success.
- DR24 Batch Workbench UI Contract: [46527843987](https://github.com/saeed92m/ztf-classifier/actions/runs/46527843987), success.
- Windows Desktop Preview Build: [46527844251](https://github.com/saeed92m/ztf-classifier/actions/runs/46527844251), success. Hosted Windows runtime, WebView2 GUI smoke, installer creation, silent install/launch/uninstall and checksum generation passed.
- Windows artifact ID: `15431220551`; size 174,467,595 bytes; archive SHA-256 `2aff7b3067e9f109eb6020766e9a178acba42ef109373d0b623ba9b8eb411c9d`. It is a temporary Actions artifact, not a GitHub Release.
- The installer is unsigned and checksum-verified. A clean Park target-machine acceptance run has not been recorded.

### Scientific evidence boundary

- Scientific Validation run [46527844003](https://github.com/saeed92m/ztf-classifier/actions/runs/46527844003) completed successfully, but only the benchmark/lifecycle contract job ran. The immutable historical reference, source provenance and source-backed DR24/ALeRCE jobs were skipped. This is **not** scientific model validation.
- The Windows build did not opt into the live DR24 smoke. Its manifest must be interpreted as `dr24_live_smoke_status=NOT_RUN`.
- Separate WKS-02 stratified source/match evidence is recorded in the acceptance matrix under Section 18. It remains a bounded candidate-association pilot, not an accepted training cohort.
- The current DR24 feature action remains feature-only and reports classification as `NOT_EVALUATED`. It does not establish accepted model training, calibration, abstention, anomaly detection, SHAP, or independent evaluation.

### Release decision

**DRAFT — NO-GO.** No Preview 6 tag or public pre-release has been created. Do not publish this candidate or distribute the installer until all applicable WKS-01–WKS-15 claims have working, reproducible product evidence; the installed end-to-end workflow and clean Windows acceptance pass; and the required written evaluation/distribution and third-party rights confirmations are available. Preview 5 remains unchanged.


## Superseding release-scope decision — 2026-12-01

The earlier release-gate wording in this historical draft that required all 15 WKS items and all model gates to PASS is superseded by the claim-specific release profile in the committed scope manifest.

The Preview 6 release claims are limited to WKS-01, WKS-03, WKS-04, WKS-11, WKS-12, WKS-13 and WKS-15. WKS-02, WKS-05, WKS-06, WKS-07, WKS-08, WKS-09, WKS-10 and WKS-14 remain explicitly marked `DEVELOPMENT_PLAN`. This follows AP-02-140503 Section 2-10. None of these development-plan items is represented as completed or scientifically validated.

The release remains **NO-GO** until every claimed WKS item has exact-commit runtime evidence, the Windows build and bounded live DR24 smoke pass on the same commit, the UI report-export contract passes, release assets and checksums are verified, and the required owner confirmations for Park evaluation/distribution terms and shipped-software third-party rights are supplied.

Preview 6 remains feature-only. Classification is `NOT_EVALUATED`. No labelled training cohort or StarEmbed model is included. The installer is unsigned and checksummed. Hosted Windows runner evidence is not target-machine acceptance.

The runtime evidence manifest will be generated by the release workflow after the build. It will bind the release commit to the Windows build manifest, the live DR24 smoke report, the successful workflow runs, and the SHA-256 hashes of the release assets. The committed scope manifest does not contain a self-referential `source_revision`.
