# ZTF Classifier Windows Preview - Quick Start

**Version:** 0.1.0-preview.5.5

## Install

1. Download the Preview 5.5 installer and SHA256SUMS.txt from the verified `Windows Desktop Preview Build` workflow artifact named `ztf-classifier-windows-preview-<commit>`.
2. Verify the installer in PowerShell: `Get-FileHash .\ZTFClassifier-0.1.0-preview.5.5-Setup.exe -Algorithm SHA256`.
3. Compare the hash with SHA256SUMS.txt. No public pre-release is approved at this stage.
4. Run the installer.
5. Launch ZTF Classifier from the Desktop shortcut or Start Menu.

The installer is unsigned. The checksum verifies file integrity, not publisher identity.

## First DR24 inspection

1. Wait for API ready.
2. Open Workspaces.
3. Create a workspace named Park demonstration.
4. Open DR24 Explorer (raw).
5. Select Tested sample OIDs or enter 1 to 10 positive, unique ZTF OIDs.
6. Select Load raw light curves.
7. Review the light curve, raw epoch rows, diagnostic QC, descriptive statistics, and acquisition provenance.
8. Select Download raw JSON + QC to save the export to the active workspace and download it.

Built-in sample OIDs:
- 264114400013085
- 264214400000912

## Interpret the output

The preview displays source-native DR24 data. It preserves HMJD, magnitude, magnitude error, colour coefficient, and catalogue flags. HMJD is not MJD.

Descriptive statistics are not machine-learning features. The separate feature action returns experimental features only. Diagnostic QC is not a production-approved mask.

This preview does not provide validated classification, calibrated probabilities, abstention, or anomaly detection for the Park population. Do not present raw-data summaries as model predictions.

See User_Manual.pdf in the verified Windows Desktop Preview workflow artifact for full instructions and troubleshooting.

## Experimental DR24 feature analysis

The DR24 Explorer provides a separate feature action for each returned OID.

1. Choose `strict_clean` or `likely_usable`.
2. Select **Compute experimental features**.
3. Review the feature values, selected epoch counts, input hash, feature-output hash and QC diagnostics.
4. Select **Export Markdown report** to download a report with the feature table, diagnostics, provenance hashes and explicit limitations.

The action uses one OID and one filter. It preserves HMJD and native magnitudes. It does not convert HMJD to MJD, apply color correction, or combine OIDs. It does not run a classifier. Null feature values are not imputed.

The feature schema is experimental. It is not compatible with the frozen v0.2.0 model and is not approved for scientific classification.



## System Core and progress

- DR24 acquisition displays measured response-transfer progress. If the source does not provide a measurable percentage, the UI shows a waiting/indeterminate state.
- The System Core panel reports CPU and RAM load. GPU and NPU values depend on the hardware and driver telemetry supported by the computer. Unsupported or unknown values appear as N/A/Unknown, not zero.
- Blue GPU/NPU indicators mean active according to available telemetry; gray means inactive. Unknown telemetry is not treated as a confirmed inactive state.
- Scientific computation in this preview remains CPU-only. GPU/NPU monitoring does not mean GPU/NPU classification is available.
