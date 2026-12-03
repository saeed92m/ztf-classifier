"""Read-only system telemetry for the local desktop Workbench.

Telemetry is observational only. It does not select or execute scientific
compute backends.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from datetime import UTC, datetime
from typing import Any


def _run_command(
    command: list[str], *, timeout: float = 2.5
) -> subprocess.CompletedProcess[str] | None:
    """Run a fixed, read-only hardware query without opening a console window."""
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
    try:
        return subprocess.run(
            command,
            capture_output=True,
            check=False,
            text=True,
            timeout=timeout,
            creationflags=flags,
        )
    except (OSError, subprocess.SubprocessError):
        return None


def _cpu_and_ram() -> tuple[dict[str, Any], dict[str, Any]]:
    try:
        import psutil
    except ImportError:
        unavailable = {"load_percent": None, "status": "unsupported"}
        return dict(unavailable), dict(unavailable)

    try:
        cpu = round(float(psutil.cpu_percent(interval=0.1)), 1)
        cpu_result = {"load_percent": max(0.0, min(100.0, cpu)), "status": "available"}
    except (OSError, RuntimeError, ValueError):
        cpu_result = {"load_percent": None, "status": "unavailable"}

    try:
        ram = round(float(psutil.virtual_memory().percent), 1)
        ram_result = {"load_percent": max(0.0, min(100.0, ram)), "status": "available"}
    except (OSError, RuntimeError, ValueError):
        ram_result = {"load_percent": None, "status": "unavailable"}
    return cpu_result, ram_result


def _windows_counter_value(counter_path: str) -> float | None:
    """Read the maximum available Windows performance-counter sample."""
    if os.name != "nt" or shutil.which("powershell") is None:
        return None
    script = (
        "$ErrorActionPreference='Stop'; "
        f"$samples=(Get-Counter -Counter '{counter_path}' -MaxSamples 1).CounterSamples; "
        "if ($null -eq $samples -or $samples.Count -eq 0) { exit 3 }; "
        "$value=($samples | Measure-Object -Property CookedValue -Maximum).Maximum; "
        "if ($null -eq $value) { exit 4 }; "
        "[Console]::Out.Write([string]([double]$value))"
    )
    result = _run_command(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        timeout=3.5,
    )
    if result is None or result.returncode != 0:
        return None
    try:
        value = float(result.stdout.strip())
    except (TypeError, ValueError):
        return None
    if not 0.0 <= value <= 100.0:
        return None
    return round(value, 1)


def _gpu_status() -> dict[str, Any]:
    # Windows GPU Engine counters cover supported WDDM adapters, including
    # integrated GPUs. The displayed value is the maximum sampled engine
    # utilization, not a sum across engines.
    value = _windows_counter_value(r"\GPU Engine(*)\Utilization Percentage")
    if value is not None:
        return {
            "load_percent": value,
            "status": "available",
            "active": value > 0.0,
            "provider": "windows-gpu-engine",
            "measurement": "maximum_engine_utilization",
        }

    executable = shutil.which("nvidia-smi")
    if executable:
        result = _run_command(
            [
                executable,
                "--query-gpu=utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            timeout=2.5,
        )
        if result is not None and result.returncode == 0:
            values: list[float] = []
            for line in result.stdout.splitlines():
                try:
                    parsed = float(line.strip())
                except ValueError:
                    continue
                if 0.0 <= parsed <= 100.0:
                    values.append(parsed)
            if values:
                value = round(max(values), 1)
                return {
                    "load_percent": value,
                    "status": "available",
                    "active": value > 0.0,
                    "provider": "nvidia-smi",
                    "measurement": "maximum_device_utilization",
                }

    return {
        "load_percent": None,
        "status": "unsupported",
        "active": None,
        "provider": None,
        "measurement": None,
    }


def _npu_status() -> dict[str, Any]:
    if os.name != "nt" or shutil.which("powershell") is None:
        return {"mode": "Unknown", "status": "unsupported", "active": None}

    # Device presence is not proof that an NPU workload is running. Only use
    # the NPU performance counter when the driver exposes it.
    detect_script = (
        "$device=Get-PnpDevice -PresentOnly -ErrorAction Stop | "
        "Where-Object { $_.FriendlyName -match '(?i)npu|neural processor|ai accelerator|ai boost|hexagon|amd xDNA' } | "
        "Select-Object -First 1 -ExpandProperty FriendlyName; "
        "if ($device) { [Console]::Out.Write($device) }"
    )
    detected = _run_command(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", detect_script],
        timeout=3.5,
    )
    if detected is None or detected.returncode != 0:
        return {"mode": "Unknown", "status": "unavailable", "active": None}
    if not detected.stdout.strip():
        return {
            "mode": "Off",
            "status": "available",
            "active": False,
            "device": None,
        }

    value = _windows_counter_value(r"\Neural Processor(*)\Utilization Percentage")
    if value is None:
        return {
            "mode": "Unknown",
            "status": "telemetry_unsupported",
            "active": None,
            "device": detected.stdout.strip()[:160],
        }
    mode = "Active" if value > 0.0 else "Standby"
    return {
        "mode": mode,
        "status": "available",
        "active": value > 0.0,
        "load_percent": value,
        "device": detected.stdout.strip()[:160],
    }


def collect_system_core() -> dict[str, Any]:
    """Return truthful, best-effort telemetry without changing compute mode."""
    cpu, ram = _cpu_and_ram()
    return {
        "schema_version": "1.0",
        "sampled_at_utc": datetime.now(UTC).isoformat(),
        "cpu": cpu,
        "gpu": _gpu_status(),
        "npu": _npu_status(),
        "ram": ram,
    }
