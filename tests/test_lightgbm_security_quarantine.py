from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _normalise_name(value: str) -> str:
    match = re.match(r"^\s*([A-Za-z0-9_.-]+)", value)
    assert match is not None, f"Could not parse dependency: {value!r}"
    return re.sub(r"[-_.]+", "-", match.group(1)).lower()


def test_lightgbm_is_not_a_default_or_optional_project_dependency() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]
    declared = list(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        declared.extend(group)

    assert "lightgbm" not in {_normalise_name(item) for item in declared}


def test_lightgbm_is_absent_from_both_default_platform_locks() -> None:
    for name in ("requirements.lock", "requirements-windows-desktop.lock"):
        lock_text = (ROOT / name).read_text(encoding="utf-8")
        assert not re.search(
            r"(?im)^\s*lightgbm\s*(?:==|!=|<=|>=|~=|<|>|@|$)",
            lock_text,
        ), f"Vulnerable LightGBM dependency found in {name}"


def test_production_source_does_not_import_lightgbm() -> None:
    source_root = ROOT / "src"
    for path in sorted(source_root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported = {
                    alias.name.split(".", maxsplit=1)[0] for alias in node.names
                }
                assert "lightgbm" not in imported, f"LightGBM import in {path}"
            elif isinstance(node, ast.ImportFrom):
                module = (node.module or "").split(".", maxsplit=1)[0]
                assert module != "lightgbm", f"LightGBM import in {path}"
