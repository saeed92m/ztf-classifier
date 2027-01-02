from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest
from packaging.version import Version

ROOT = Path(__file__).resolve().parents[1]


def test_locked_filelock_version_includes_security_fixes() -> None:
    lock_text = (ROOT / "requirements.lock").read_text(encoding="utf-8")
    matches = re.findall(r"^filelock==([^\s]+)$", lock_text, flags=re.MULTILINE)

    assert len(matches) == 1
    assert Version(matches[0]) >= Version("4.3.0")


def test_api_factory_enforces_security_runtime_guard(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ztf_classifier.api import app as api_module
    from ztf_classifier.api.config import ApiSettings

    calls: list[bool] = []
    monkeypatch.setattr(
        api_module,
        "verify_runtime_dependencies",
        lambda: calls.append(True),
    )

    api_module.create_app(
        settings=ApiSettings.from_environment(),
        application_service=object(),
        observation_service=object(),
        analysis_executor=object(),
        feature_engine=object(),
    )

    assert calls == [True]


def test_cli_entrypoint_enforces_security_runtime_guard(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ztf_classifier.cli import main as cli_module

    calls: list[bool] = []
    monkeypatch.setattr(
        cli_module,
        "verify_runtime_dependencies",
        lambda: calls.append(True),
    )

    with pytest.raises(SystemExit) as error:
        cli_module.main(["--help"])

    assert error.value.code == 0
    assert calls == [True]


def test_worker_factory_enforces_security_runtime_guard(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ztf_classifier.api.config import ApiSettings
    from ztf_classifier.jobs import runner as runner_module

    calls: list[bool] = []
    monkeypatch.setattr(
        runner_module,
        "verify_runtime_dependencies",
        lambda: calls.append(True),
    )
    monkeypatch.setattr(runner_module, "Alerce", lambda: object())
    monkeypatch.setattr(runner_module, "ObservationService", lambda **kwargs: object())
    monkeypatch.setattr(
        runner_module,
        "SourceBackedAnalysisExecutor",
        lambda *args, **kwargs: object(),
    )
    monkeypatch.setattr(runner_module, "JobStore", lambda *args, **kwargs: object())
    monkeypatch.setattr(
        runner_module,
        "ScientificResultStore",
        lambda *args, **kwargs: object(),
    )
    monkeypatch.setattr(
        runner_module,
        "AnalysisJobWorker",
        lambda *args, **kwargs: "worker",
    )

    worker = runner_module.create_worker(settings=ApiSettings.from_environment())

    assert worker == "worker"
    assert calls == [True]


def test_macos_runtime_keeps_xgboost_baseline_and_blocks_unpatched_native_paths(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import ztf_security_guard as security_guard

    # Patch the interpreter platform, not an implementation detail of the guard.
    monkeypatch.setattr(sys, "platform", "darwin")

    assert security_guard.verify_runtime_dependencies() == {
        "ztf-security-guard": "0.1.0"
    }

    with pytest.raises(
        security_guard.SecurityPolicyError,
        match="only on Linux and Windows",
    ):
        security_guard.load_verified_lightgbm_model(
            "untrusted-model.txt",
            expected_sha256="0" * 64,
        )

    with pytest.raises(
        security_guard.SecurityPolicyError,
        match="only on Linux and Windows",
    ):
        security_guard.open_verified_image("untrusted-image.png")
