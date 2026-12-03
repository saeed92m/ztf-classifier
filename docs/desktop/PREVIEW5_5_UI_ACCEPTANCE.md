# Preview 5.5 — UI Acceptance and Hardware Telemetry Contract

**Status:** Owner accepted the UI/UX of the tested Preview 5.5 build. A later source revision includes a progress-correctness fix and requires exact-head revalidation.  
**Target:** Windows desktop pre-release, Preview 5.5.  
**Owner decision:** 2026-12-03.

## Scope

Preview 5.5 is an owner-testing checkpoint before Preview 6. It implements the agreed Workbench requirements A, B and C. It does not replace Preview 6 and does not establish Park scientific acceptance.

## A. Progress

- DR24 acquisition shows a visible progress panel.
- Server-side source query time is indeterminate because the API does not expose server progress.
- A numeric percentage is shown only while receiving a response with a usable Content-Length and compatible content encoding.
- Completion reaches 100% only after a successful response has been received and processed.
- Failure is shown as Failed; it is not represented as 100%.
- Progress state is associated with the initiating workspace session and restored after navigation.

## B. System Core

The desktop dashboard replaces System health with System Core:

- CPU Load (%)
- GPU Load (%)
- NPU Mode
- RAM Load (%)

CPU/GPU/RAM thresholds:

| Range | State |
| --- | --- |
| 0–33% | Green |
| 34–67% | Yellow |
| 68–100% | Red |

NPU states:

| State | Color |
| --- | --- |
| Active | Green |
| Standby | Yellow |
| Off | Red |
| Unknown / unsupported | Neutral |

Telemetry must come from a real provider. Missing or unsupported values are not replaced with zero.

## C. GPU and NPU indicators

A minimal indicator appears beside each device name:

- Blue: device is active according to available telemetry.
- Gray: device is inactive.
- Unknown telemetry is shown as Unknown/N/A and must not be represented as a confirmed active or inactive state.

The indicator reports device activity only. It does not mean the ZTF scientific workflow is executing on that device.

## Telemetry provider contract

- CPU and RAM use psutil when installed.
- Windows GPU telemetry first uses the Windows GPU Engine performance counters. The current reported value is the maximum sampled engine utilization, not a sum across all engines. NVIDIA systems may use nvidia-smi as a fallback.
- If no valid GPU provider responds, GPU load is N/A/Unsupported.
- NPU presence is checked through Windows Plug and Play device metadata. If no matching device is found, NPU is Off. If a device is found but the driver does not expose the expected utilization counter, NPU is Unknown. Active/Standby require a valid counter reading.
- Provider, measurement semantics and timestamp are returned by the local API.
- Telemetry is read-only and must not change device power state or start a workload.

## Scientific compute boundary

Preview 5.5 remains CPU-only for scientific computation. GPU/NPU telemetry is separate from compute-backend support. No CUDA, CuPy, GPU PyTorch, ONNX Runtime execution provider, Hybrid execution, or automatic backend switching is introduced by this UI change. The frozen scientific baseline and acceptance criteria remain unchanged.

## Owner acceptance record — 2026-12-03

The Project Owner downloaded, installed and used the following Preview 5.5 build and explicitly accepted its UI/UX as the frozen visual and interaction baseline:

- Version: `0.1.0-preview.5.5`
- Installer: `ZTFClassifier-0.1.0-preview.5.5-Setup.exe`
- Tested PR head: `2f9a3be5edb795b032f7458e19dabffb0016bab4`
- Actions artifact ID: `15720740898`
- Artifact ZIP SHA-256: `e30251e876e1bea022f0ea5b392bfa638561224c53b07b9d952cdb8008c7f062`
- Artifact retention at creation: 14 days

The exact tested build passed the recorded CI and hosted Windows runtime/installer/install/launch/uninstall checks. The installer was unsigned but checksummed. Scientific source-backed jobs were skipped and are not scientific validation.

A later code review found that the DR24 response helper could report 100% after JSON parsing but before the Workbench completed provenance/response validation. The implementation was changed to remain indeterminate during validation, and a malformed-response browser regression test was added. This follow-up source is not the same binary as the accepted build above. Its exact-head CI and Windows build must pass before it is considered ready for another owner test.

## Required verification

- API response schema and unavailable-state tests.
- Threshold boundary tests at 33/34 and 67/68.
- Browser UI contract tests for the progress panel and System Core binding.
- Windows build, packaged self-test, installer, install/uninstall and GUI smoke.
- Visual inspection of the packaged app.
- Checksum and release-manifest verification.
- Owner download, installation and manual acceptance test.

A green workflow alone is not owner acceptance. A skipped test is NOT RUN / NOT VERIFIED.

## Release gate

Do not publish Preview 5.5 until required engineering checks, Windows packaging, artifact integrity and distribution-rights review pass. After publication, the owner downloads, installs and tests the build. Preview 6 work resumes only after explicit owner approval.


## Screenshot reference inventory — 2026-12-03

The owner-supplied archive was inspected and its 12 PNG screenshots were inventoried. See [PREVIEW5_5_SCREENSHOT_INVENTORY_2026-12-03.md](PREVIEW5_5_SCREENSHOT_INVENTORY_2026-12-03.md) for filenames, dimensions and SHA-256 values. The ZIP itself was not found in the remote `main` or current PR source tree; only the conversation attachment is verified. A visual regression test suite has not yet been implemented.
