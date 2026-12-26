from __future__ import annotations

import ast
import re
import tomllib
from pathlib import Path

from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]
LIGHTGBM = canonicalize_name("lightgbm")
DEFAULT_LOCKS = ("requirements.lock", "requirements-windows-desktop.lock")


def _canonical_requirement(name: str) -> str:
    return canonicalize_name(Requirement(name).name)


def _parse_requirement_file(path: Path) -> list[tuple[str, str]]:
    """Parse requirements-style lock entries with the standards-based parser."""
    logical_lines: list[str] = []
    pending = ""
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not pending and (not line or line.startswith("#")):
            continue
        if line.endswith("\\"):
            pending += line[:-1].strip() + " "
            continue
        line = (pending + line).strip()
        pending = ""
        if line and not line.startswith("#"):
            logical_lines.append(line)
    if pending.strip():
        logical_lines.append(pending.strip())

    entries: list[tuple[str, str]] = []
    for line in logical_lines:
        include_match = re.match(
            r"^(?:-r|--requirement|-c|--constraint)(?:\s+|=)(.+)$", line
        )
        if include_match:
            nested = (path.parent / include_match.group(1).strip()).resolve()
            entries.extend(_parse_requirement_file(nested))
            continue
        if line.startswith(("-e ", "--editable ")):
            line = line.split(maxsplit=1)[1].strip()
        if line.startswith(("-", "--")):
            continue
        cleaned = re.sub(r"(?<!\S)--hash(?:=|\s+)\S+", "", line)
        cleaned = cleaned.split(" #", maxsplit=1)[0].strip()
        if not cleaned or cleaned in {".", ".."} or cleaned.startswith((".", "/")):
            continue
        try:
            requirement = Requirement(cleaned)
        except InvalidRequirement as exc:
            raise AssertionError(
                f"Could not parse requirement in {path}: {line!r}"
            ) from exc
        entries.append((canonicalize_name(requirement.name), line))
    return entries


def _declared_dependencies(document: dict) -> list[str]:
    declared: list[str] = []
    declared.extend(document.get("build-system", {}).get("requires", []))
    project = document.get("project", {})
    declared.extend(project.get("dependencies", []))
    for group in project.get("optional-dependencies", {}).values():
        declared.extend(group)
    for group in document.get("dependency-groups", {}).values():
        for entry in group:
            if isinstance(entry, str):
                declared.append(entry)
            elif not isinstance(entry, dict) or "include-group" not in entry:
                raise AssertionError(f"Unsupported dependency entry: {entry!r}")
    return declared


def _lightgbm_references(source: str, filename: str) -> list[str]:
    tree = ast.parse(source, filename=filename)
    references: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".", maxsplit=1)[0] == "lightgbm":
                    references.append(f"line {node.lineno}: import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            module = (node.module or "").split(".", maxsplit=1)[0]
            if module == "lightgbm":
                references.append(
                    f"line {node.lineno}: from {node.module} import ..."
                )
        elif isinstance(node, ast.Name) and node.id == "LGBMClassifier":
            references.append(
                f"line {node.lineno}: LGBMClassifier reference"
            )
        elif isinstance(node, ast.Call):
            function = node.func
            is_dynamic_import = (
                isinstance(function, ast.Name) and function.id == "__import__"
            ) or (
                isinstance(function, ast.Attribute)
                and function.attr == "import_module"
            )
            if is_dynamic_import and node.args:
                first = node.args[0]
                if isinstance(first, ast.Constant) and isinstance(first.value, str):
                    if first.value.split(".", maxsplit=1)[0] == "lightgbm":
                        references.append(f"line {node.lineno}: dynamic import")
    return references


def test_lightgbm_is_absent_from_all_pyproject_dependency_groups() -> None:
    document = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    declared = _declared_dependencies(document)
    assert declared, "Expected declared project dependencies"
    names = {_canonical_requirement(item) for item in declared}
    assert LIGHTGBM not in names


def test_every_committed_lock_file_is_parsed_and_excludes_lightgbm() -> None:
    lock_files = sorted(
        path
        for path in ROOT.rglob("*.lock")
        if ".git" not in path.relative_to(ROOT).parts
    )
    assert lock_files, "Expected committed dependency lock files"
    relative_locks = {path.relative_to(ROOT).as_posix() for path in lock_files}
    for expected in DEFAULT_LOCKS:
        assert expected in relative_locks

    for lock_path in lock_files:
        entries = _parse_requirement_file(lock_path)
        assert entries, f"No dependencies parsed from {lock_path.relative_to(ROOT)}"
        names = {name for name, _line in entries}
        assert LIGHTGBM not in names, (
            f"Vulnerable LightGBM dependency found in {lock_path.relative_to(ROOT)}"
        )


def test_production_and_research_scripts_do_not_load_lightgbm() -> None:
    roots = [ROOT / "src"]
    scripts = ROOT / "scripts"
    if scripts.is_dir():
        roots.append(scripts)
    scanned = 0
    for base in roots:
        for path in sorted(base.rglob("*.py")):
            source = path.read_text(encoding="utf-8")
            references = _lightgbm_references(source, str(path))
            assert not references, f"{path.relative_to(ROOT)}: {references}"
            scanned += 1
    assert scanned > 0


def test_weak_label_training_path_is_quarantined_when_present() -> None:
    """Enforce the research quarantine when those files exist on the base ref."""
    script = ROOT / "scripts/research/train_alerce_weak_label_models.py"
    workflow = ROOT / ".github/workflows/alerce-weak-label-model-training.yml"
    if not script.exists() and not workflow.exists():
        return
    assert script.exists(), "Weak-label workflow exists without its training script"
    assert workflow.exists(), "Weak-label script exists without its workflow"

    source = script.read_text(encoding="utf-8")
    assert not _lightgbm_references(source, str(script))
    assert "LGBMClassifier" not in source
    workflow_text = workflow.read_text(encoding="utf-8")
    lowered = workflow_text.lower()
    assert "xgboost-only" in lowered
    assert "quarantined for cve-2026-92786" in lowered
    assert "Train XGBoost and LightGBM experimental models" not in workflow_text


def test_containment_workflow_audits_every_lock_without_suppression() -> None:
    workflow = (
        ROOT / ".github/workflows/lightgbm-cve-containment.yml"
    ).read_text(encoding="utf-8")
    assert "discover-locks" in workflow
    assert 'rglob("*.lock")' in workflow
    assert "GITHUB_OUTPUT" in workflow
    assert "pip_audit" in workflow
    assert "--ignore-vuln" not in workflow
    assert "CONTAINED_NOT_FIXED" in workflow
