from __future__ import annotations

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

    assert (
        system_core._windows_counter_value(r"\GPU Engine(*)\Utilization Percentage")
        is None
    )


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


def test_system_core_api_and_workbench_contract() -> None:
    from fastapi.testclient import TestClient

    from ztf_classifier.api.app import create_app

    client = TestClient(create_app())
    response = client.get("/v1/system-core")
    assert response.status_code == 200
    payload = response.json()
    assert {"cpu", "gpu", "npu", "ram", "sampled_at_utc"} <= payload.keys()
    assert payload["gpu"]["status"] in {"available", "unsupported"}
    assert payload["npu"]["mode"] in {"Active", "Standby", "Off", "Unknown"}

    script = client.get("/workbench/app.js")
    styles = client.get("/workbench/styles.css")
    assert script.status_code == 200
    assert 'fetchJson("/v1/system-core")' in script.text
    assert "System Core" in script.text
    assert "NPU Mode" in script.text
    assert "item.load_percent" in script.text
    assert "value <= 33" in script.text
    assert "value <= 67" in script.text
    assert "fetchJsonWithProgress" in script.text
    assert 'response.headers.get("Content-Length")' in script.text
    assert 'id="dr24Progress"' in script.text
    assert styles.status_code == 200
    assert ".system-core-dot.active" in styles.text
    assert ".system-core-dot.off" in styles.text
    assert ".dr24-progress-fill.is-indeterminate" in styles.text

def test_npu_reports_off_only_when_no_matching_device_is_present(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from types import SimpleNamespace

    monkeypatch.setattr(system_core.os, "name", "nt")
    monkeypatch.setattr(system_core.shutil, "which", lambda _: "powershell")
    monkeypatch.setattr(
        system_core,
        "_run_command",
        lambda *args, **kwargs: SimpleNamespace(returncode=0, stdout=""),
    )

    result = system_core._npu_status()

    assert result["mode"] == "Off"
    assert result["active"] is False


def test_npu_reports_unknown_when_device_has_no_activity_counter(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from types import SimpleNamespace

    monkeypatch.setattr(system_core.os, "name", "nt")
    monkeypatch.setattr(system_core.shutil, "which", lambda _: "powershell")
    monkeypatch.setattr(
        system_core,
        "_run_command",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="Intel AI Boost"
        ),
    )
    monkeypatch.setattr(system_core, "_windows_counter_value", lambda _: None)

    result = system_core._npu_status()

    assert result["mode"] == "Unknown"
    assert result["active"] is None


@pytest.mark.parametrize(
    ("load", "expected_mode", "expected_active"),
    [(0.0, "Standby", False), (7.5, "Active", True)],
)
def test_npu_activity_counter_maps_to_active_or_standby(
    monkeypatch: pytest.MonkeyPatch,
    load: float,
    expected_mode: str,
    expected_active: bool,
) -> None:
    from types import SimpleNamespace

    monkeypatch.setattr(system_core.os, "name", "nt")
    monkeypatch.setattr(system_core.shutil, "which", lambda _: "powershell")
    monkeypatch.setattr(
        system_core,
        "_run_command",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="Intel AI Boost"
        ),
    )
    monkeypatch.setattr(system_core, "_windows_counter_value", lambda _: load)

    result = system_core._npu_status()

    assert result["mode"] == expected_mode
    assert result["active"] is expected_active
