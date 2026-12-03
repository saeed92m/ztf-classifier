# ZTF Classifier Windows Preview 5.5

**Release status:** Draft candidate — not published.  
**Target tag:** `desktop-v0.1.0-preview.5.5`

## Summary

Preview 5.5 is an owner-testing checkpoint for the Workbench progress and System Core interface. It is not Preview 6 and does not claim completion of the Park acceptance worksheet.

## Planned changes

- Add a truthful DR24 acquisition progress panel.
- Show numeric progress only when response transfer can be measured.
- Replace the System health card with System Core.
- Display CPU, GPU, NPU and RAM telemetry with explicit unavailable states.
- Add blue/gray GPU and NPU activity indicators.
- Preserve CPU-only scientific computation.

## Validation

Owner-tested Preview 5.5 checkpoint (PR head `2f9a3be5edb795b032f7458e19dabffb0016bab4`):

- CI PR and push jobs: Format, Lint, Lifecycle, Test Suite, Runtime Smoke, Package Verification, Dependency Audit and CI Gate passed.
- Windows hosted build: frozen-app self-test, WebView2 GUI smoke, silent install, launch, installed-app self-test, installed GUI smoke, uninstall and user-data preservation passed.
- Owner test: the Project Owner downloaded, installed and used this build and accepted the UI/UX.
- Installer signature: unsigned; checksum generated.
- Actions artifact ID: `15720740898`.
- Artifact ZIP SHA-256: `e30251e876e1bea022f0ea5b392bfa638561224c53b07b9d952cdb8008c7f062`.
- Scientific source-backed validation jobs were skipped. This build does not establish scientific validation or Park acceptance.

A post-acceptance progress-correctness fix and malformed-response regression test were added to the current PR head. That newer source revision is not represented by the owner-tested artifact above. Exact-head CI and Windows packaging are pending for the newer source. Do not reuse the previous artifact hash or describe the newer source as the same tested build.

Skipped checks must be reported as NOT RUN / NOT VERIFIED.

## Limitations

- GPU telemetry depends on supported Windows GPU Engine counters or nvidia-smi. The Windows metric is the maximum sampled engine utilization, not a sum across engines.
- NPU activity is only reported when a compatible device and utilization counter are available. Otherwise the state is Off (no matching device) or Unknown (device present, telemetry unavailable).
- GPU/NPU monitoring does not enable GPU/NPU scientific inference or Hybrid execution.
- The scientific compute path remains CPU-only.
- This release does not imply Park acceptance or scientific validation.

## Installation and test

The Windows installer and SHA-256 checksum will be attached only after the exact release build passes its required checks. The Project Owner must download, install and test this pre-release before Preview 6 work resumes.

## Upgrade and compatibility

Preview 5.5 is an interim Windows pre-release. Installation and upgrade instructions will be finalized from the verified installer build. Do not install over a production environment without a backup.


## Distribution status

The Project Owner explicitly authorized a public GitHub Actions artifact of the Preview 5.5 installer on 2026-12-03 for personal download and testing. The repository is public, so the artifact is publicly accessible. This is not authorization to publish a GitHub Release/pre-release or to distribute a Park evaluation package. Preview 5.5 remains an owner-testing checkpoint. Park acceptance and scientific validation are not claimed. Do not publish Preview 6.
