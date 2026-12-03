# Preview 5.5 — UI Acceptance and Hardware Telemetry Contract

**Status:** Implementation candidate; acceptance pending.  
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
