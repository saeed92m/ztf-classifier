# ZTF Classifier Windows Preview - User Manual

**Version:** 0.1.0-preview.5.5

## Purpose

This is a Windows desktop prototype for bounded inspection of public ZTF DR24 light curves from the IRSA HATS indexed source.

Supported functions:
- Create and open local workspaces.
- Retrieve 1 to 10 positive, unique ZTF object IDs per request.
- Display source-native HMJD and magnitude light curves.
- Inspect raw epoch records, diagnostic QC, descriptive statistics, and provenance.
- Compute experimental source-native DR24 features for one OID and filter.
- Save and restore raw JSON exports with QC and provenance.

This is a data-inspection prototype. It is not a scientifically accepted classifier for the Park target population.

## Install

1. Download the Preview 5.5 installer and SHA256SUMS.txt from the verified `Windows Desktop Preview Build` workflow artifact named `ztf-classifier-windows-preview-<commit>`.
2. In PowerShell, run: `Get-FileHash .\ZTFClassifier-0.1.0-preview.5.5-Setup.exe -Algorithm SHA256`.
3. Compare the hash with SHA256SUMS.txt. No public pre-release is approved at this stage.
4. Run the installer.
5. Start ZTF Classifier from the Desktop shortcut or Start Menu.

The installer is unsigned. A checksum confirms file integrity. It does not provide a publisher signature. Windows 10/11 x64 and Microsoft Edge WebView2 Runtime are required. The installer can install the Microsoft-signed Evergreen WebView2 bootstrapper when required.

## First launch

1. Wait for the API ready indicator.
2. Open Workspaces.
3. Enter a workspace name, such as Park demonstration.
4. Select Create workspace.
5. Confirm that the workspace is active.

Create or open a workspace before retrieval. Workspace manifests, operation history, logs, and exports are stored under the current Windows user's application-data directory.

## Retrieve DR24 data

1. Open DR24 Explorer (raw).
2. Enter 1 to 10 positive integer OIDs. Separate IDs with commas, spaces, or new lines.
3. Or select Tested sample OIDs. The built-in sample IDs are 264114400013085 and 264214400000912.
4. Select Load raw light curves.
5. Wait for the request to finish.
6. Review the status and returned records.

The application queries the indexed DR24 source. It does not scan the full catalogue. Separate OIDs remain separate records.

## Read the result

Each record can show the filter, field ID, rcid, epoch count, payload SHA-256, a light-curve plot, descriptive statistics, the first 50 raw epochs, and raw-preserving QC output.

The plot uses source-native HMJD and magnitude values. It shows reported magnitude errors when they are finite and non-negative. HMJD means HJD minus 2,400,000.5. It is not MJD.

The plot omits rows without finite numeric HMJD/magnitude pairs. Those rows remain in the raw payload and export. Descriptive statistics include all finite HMJD/magnitude pairs regardless of catalogue flags. No epoch filtering is applied.

Descriptive statistics are not model features. The separate DR24 feature action returns experimental features only. Diagnostic QC is not a production-approved quality mask.

## Provenance and export

Review Acquisition provenance for source, release, requested/returned/missing OIDs, query details, schema information, and payload hashes.

After a successful retrieval, select Download raw JSON + QC. The application saves the export to the active workspace and downloads a JSON file. The export contains the raw source payload, QC output, descriptive summaries, and provenance.

To restore the latest export, open Workspaces and select Restore export. Then open Reports and exports and download the restored JSON.

## Experimental DR24 feature analysis

For each DR24 record, select a quality policy and choose **Compute experimental features**.

- `strict_clean` uses `catflags == 0`.
- `likely_usable` uses `catflags < 32768`.
- The endpoint requires finite HMJD, magnitude and positive magnitude error.
- HMJD is used directly. No time conversion is applied.
- Native magnitude is used. No color correction is applied.
- The feature request accepts one OID, filter, field and quadrant.
- The schema contains 56 fixed feature slots. The absent band remains null.
- Null values are not imputed.
- The response includes the source, release, selected epoch counts, parameter manifest, input SHA-256, feature-order SHA-256, canonical feature-output SHA-256 and runtime provenance (Python, operating system, processor, and numerical/source-access package versions).
- Select **Export Markdown report** to download a report containing the feature values, diagnostics, raw-acquisition and feature-analysis provenance, execution environment, hashes and limitations. The feature-output SHA-256 is an exact serialization hash and is not a cross-platform numerical-equivalence test.
- The action does not perform classification or produce probabilities.

The feature schema is experimental and is not approved for production inference. It is not compatible with the frozen v0.2.0 model.

## Limitations

- Internet access is required for live DR24 retrieval.
- Each request is limited to 1–10 OIDs.
- The raw-data view does not convert HMJD to MJD or apply magnitude correction.
- The experimental feature action filters a copy of the epochs under the selected QC policy. It does not change the raw payload.
- The experimental feature schema is not compatible with the frozen v0.2.0 model. No model inference is performed.
- Cross-OID grouping is not performed. The feature action rejects mixed OIDs, filters, fields, or quadrants.
- Classification, calibrated probabilities, abstention, anomaly detection, and transferability are not accepted for the Park target population.
- Do not present raw summaries as model predictions.
- A ZTF OID is a catalogue identifier. It does not prove physical-source identity.
- A successful desktop build is not scientific validation.

## Troubleshooting

- API not ready: close and restart the application. Keep logs if the problem continues.
- Retrieval fails: check internet access and retry with one known OID.
- Workspace required: create or open a workspace.
- OID rejected: use positive integers and no more than 10 unique IDs.
- No plot points: inspect raw rows and the JSON export. The source may have no finite HMJD/magnitude pairs.
- Export fails: confirm retrieval succeeded and a workspace is active.
- WebView2 error: install or repair Microsoft Edge WebView2 Runtime.
- Windows blocks installer: verify the checksum. Continue only if it matches and you trust the source.

## Scientific status

This preview demonstrates desktop packaging, local workspace handling, bounded DR24 raw-data retrieval, diagnostic QC, descriptive summaries, and provenance-aware export. It adds experimental source-native DR24 feature extraction for one OID and one filter. The feature path preserves HMJD and native magnitudes. It does not apply color correction, combine OIDs, or invoke a model. The feature schema is not compatible with the frozen v0.2.0 model. The four-phase Park scientific acceptance plan remains incomplete. Labelled cohort verification, a separately versioned DR24 model, calibrated classification, abstention, anomaly detection, explainability, and independent/temporal validation remain separate acceptance requirements.

## Experimental DR24 feature analysis

For each DR24 record, select a quality policy and choose **Compute experimental features**.

- `strict_clean` uses `catflags == 0`.
- `likely_usable` uses `catflags < 32768`.
- The endpoint requires finite HMJD, magnitude and positive magnitude error.
- HMJD is used directly. No time conversion is applied.
- Native magnitude is used. No color correction is applied.
- The feature request accepts one OID, filter, field and quadrant.
- Features for an absent band remain null. The application does not impute them.
- Select **Export Markdown report** to download the feature table, diagnostics, provenance hashes and limitations.
- The action does not perform classification or produce probabilities.

The feature schema is experimental and is not approved for production inference. See the scientific feature contract in the repository documentation.



## System Core and hardware telemetry

The Overview dashboard includes System Core:

- CPU Load (%), GPU Load (%), NPU Mode and RAM Load (%).
- CPU, GPU and RAM use green for 0–33%, yellow for 34–67% and red for 68–100%.
- NPU Mode uses Active (green), Standby (yellow) and Off (red). Unknown or unsupported telemetry is shown separately.
- A blue dot beside GPU or NPU indicates active state from available telemetry. A gray dot indicates inactive state. A missing provider must not be interpreted as a confirmed inactive device.
- Windows GPU telemetry reports the maximum sampled GPU-engine utilization when that counter is available. It is not a sum across all GPU engines. NVIDIA systems may use nvidia-smi.
- NPU activity is only reported when the device driver exposes a compatible utilization counter. If a device is detected but the counter is unavailable, the mode is Unknown.

## DR24 progress

The progress panel shows a numeric percentage only when the response transfer can be measured from a valid Content-Length and compatible content encoding. Time spent waiting for the remote source is indeterminate. The panel reports completion only after the response has been received and processed. A failed acquisition is not displayed as 100%.

## Scientific compute boundary

This preview continues to run scientific operations on CPU. GPU/NPU telemetry is monitoring only; this build does not enable GPU/NPU inference or Hybrid execution.
