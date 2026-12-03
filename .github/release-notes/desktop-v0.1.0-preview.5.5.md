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

Pending. Populate this section only with results from the exact release commit:

- CI:
- Browser UI contract:
- Windows runtime and installer:
- Install/uninstall:
- Packaged application visual inspection:
- Artifact checksum:
- Distribution-rights review:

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

This release note is a draft. Do not publish a public pre-release or distribute the installer externally until the proprietary evaluation terms and third-party rights review tracked by [issue #293](https://github.com/saeed92m/ztf-classifier/issues/293) are complete. The approved proprietary ownership policy does not, by itself, authorize redistribution.
