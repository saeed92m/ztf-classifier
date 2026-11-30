import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CI_WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"


def test_ci_workflow_is_valid_yaml_without_duplicate_job_keys() -> None:
    workflow_text = CI_WORKFLOW.read_text(encoding="utf-8")
    workflow = yaml.safe_load(workflow_text)

    assert isinstance(workflow, dict)
    jobs = workflow.get("jobs")
    assert isinstance(jobs, dict)

    jobs_block = workflow_text.split("\njobs:\n", maxsplit=1)[1]
    declared_job_names = re.findall(
        r"^  ([A-Za-z0-9_-]+):\\s*$",
        jobs_block,
        flags=re.MULTILINE,
    )

    assert declared_job_names
    assert len(declared_job_names) == len(set(declared_job_names)), (
        "Duplicate GitHub Actions job keys detected: "
        f"{declared_job_names}"
    )
    assert set(declared_job_names) == set(jobs)


def test_format_check_uses_complete_history_and_explicit_merge_base() -> None:
    workflow = CI_WORKFLOW.read_text(encoding="utf-8")
    format_job = workflow.split("  format:\n", maxsplit=1)[1].split(
        "\n  cumulative-lifecycle:", maxsplit=1
    )[0]

    assert "fetch-depth: 0" in format_job
    assert "git merge-base" in format_job
    assert "--depth=1" not in format_job
    assert "grep -E" in format_job
    assert "scripts/research" in format_job
    assert "Changed Python files selected for Ruff format" in format_job
    assert "git diff --name-only" in format_job


def test_lint_includes_research_python_scripts() -> None:
    workflow = CI_WORKFLOW.read_text(encoding="utf-8")
    assert "lint_paths=(src tests)" in workflow
    assert "if [ -d scripts/research ]" in workflow
    assert "lint_paths+=(scripts/research)" in workflow
    assert 'python -m ruff check "${lint_paths[@]}"' in workflow

    assert workflow.rstrip().endswith('echo "All gated CI stages passed."')
