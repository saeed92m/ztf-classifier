from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "phase-alpha-alerce-wks02-audit.yml"
LOCK = ROOT / "requirements" / "alerce-wks02-audit.lock"


def test_alerce_audit_workflow_pins_python_and_dependency_lock() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")
    lock = LOCK.read_text(encoding="utf-8")

    assert 'python-version: "3.11.18"' in workflow
    assert "requirements/alerce-wks02-audit.lock" in workflow
    assert "python -m pip check" in workflow
    assert "s3fs>=" not in workflow
    assert "fsspec>=" not in workflow

    package_lines = [
        line.strip()
        for line in lock.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert package_lines
    assert all(
        re.fullmatch(r"[A-Za-z0-9_.-]+==[A-Za-z0-9_.+!-]+", line)
        for line in package_lines
    )
    normalized_names = {
        line.split("==", maxsplit=1)[0].lower().replace("_", "-")
        for line in package_lines
    }
    assert len(package_lines) == len(normalized_names)


def test_alerce_audit_artifact_records_and_hashes_environment() -> None:
    workflow = WORKFLOW.read_text(encoding="utf-8")

    assert "python -m pip freeze --all" in workflow
    assert "environment.lock.txt" in workflow
    assert "environment.lock.sha256" in workflow
    assert "sha256sum" in workflow
    assert "path: reports/scientific_validation/alerce_wks02/*" in workflow
    assert "if-no-files-found: error" in workflow


def test_alerce_audit_lock_pins_core_source_audit_packages() -> None:
    lock = LOCK.read_text(encoding="utf-8")

    for requirement in (
        "pytest==9.1.1",
        "lsdb==0.11.1",
        "hats==0.11.1",
        "s3fs==2026.9.0",
        "fsspec==2026.9.0",
        "astropy==8.0.3",
        "numpy==2.4.6",
        "pandas==3.1.2",
        "pyarrow==26.0.1",
    ):
        assert requirement in lock
