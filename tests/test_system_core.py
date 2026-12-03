from __future__ import annotations

from typing import Any

import pytest

from ztf_classifier.api import system_core


def test_collect_system_core_returns_separate_read_only_telemetry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cpu = {"load_percent": 24.5, "status": "available"}
    ram = {"load_percent": 71.0, "status": "available"}
    gpu = {
        "load_percent": 12.0,
        "status": "available",
        "active": True,
        "provider": "test-provider",
        "measurement": "test-measurement",
    }
    npu = {"mode": "Standby", "status": "available", "active": False}
    monkeypatch.setattr(system_core, "_cpu_and_ram", lambda: (cpu, ram))
    monkeypatch.setattr(system_core, "_gpu_status", lambda: gpu)
    monkeypatch.setattr(system_core, "_npu_status", lambda: npu)

    result = system_core.collect_system_core()

    assert result["schema_version"] == "1.0"
    assert result["sampled_at_utc"]
    assert result["cpu"] == cpu
    assert result["ram"] == ram
    assert result["gpu"] == gpu
    assert result["npu"] == npu


@pytest.mark.parametrize("value", [-1.0, 100.1, float("nan")])
def test_windows_gpu_counter_rejects_invalid_percentages(
    monkeypatch: pytest.MonkeyPatch,
    value: float,
) -> None:
    class Result:
        returncode = 0
        stdout = str(value)

    monkeypatch.setattr(system_core.os, "name", "nt")
    monkeypatch.setattr(system_core.shutil, "which", lambda _: "powershell")
    monkeypatch.setattr(system_core, "_run_command", lambda *args, **kwargs: Result())

    assert system_core._windows_counter_value(r"\GPU Engine(*)\Utilization Percentage") is None


def test_missing_gpu_telemetry_is_not_reported_as_zero(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(system_core, "_windows_counter_value", lambda _: None)
    monkeypatch.setattr(system_core.shutil, "which", lambda _: None)

    result = system_core._gpu_status()

    assert result["status"] == "unsupported"
    assert result["load_percent"] is None
    assert result["active"] is None


def test_non_windows_npu_is_unknown_not_fabricated_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(system_core.os, "name", "posix")

    result = system_core._npu_status()

    assert result["mode"] == "Unknown"
    assert result["active"] is None
