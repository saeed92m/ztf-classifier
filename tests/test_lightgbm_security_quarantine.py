from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _normalise_name(requirement: str) -> str:
    match = re.match(r"^\\s*([A-Za-z0-9_.-]+)", requirement)
    assert match is not None, f"Could not parse dependency: {requirement!r}"
    return re.sub(r"[-_.]+", "-", match.group(1)).lower()


def test_lightgbm_is_absent_from_all_installable_dependency_groups() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]
    declared = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        declared.extend(group)

    assert "lightgbm" not in {_normalise_name(item) for item in declared}


def test_lightgbm_is_absent_from_every_committed_lock_file() -> None:
    lock_files = sorted(ROOT.rglob("*.lock"))
    assert lock_files, "Expected committed dependency lock files"

    for lock_path in lock_files:
        text = lock_path.read_text(encoding="utf-8")
        assert not re.search(
            r"(?im)^\\s*lightgbm\\s*(?:==|!=|<=|>=|~=|<|>|@|$)", text
        ), f"Vulnerable LightGBM dependency found in {lock_path.relative_to(ROOT)}"


def test_weak_label_training_does_not_import_or_train_lightgbm() -> None:
    path = ROOT / "scripts/research/train_alerce_weak_label_models.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))

    imported_modules = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    imported_names = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }

    assert "lightgbm" not in imported_modules
    assert "LGBMClassifier" not in imported_names


def test_weak_label_workflow_is_explicitly_xgboost_only() -> None:
    workflow = (
        ROOT / ".github/workflows/alerce-weak-label-model-training.yml"
    ).read_text(encoding="utf-8")

    assert "Train XGBoost-only experimental model" in workflow
    assert "CVE-2026-92786" in workflow
    assert "Train XGBoost and LightGBM" not in workflow
