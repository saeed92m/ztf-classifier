from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CI_WORKFLOW = ROOT / ".github" / "workflows" / "ci.yml"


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
    assert "|| true)" not in workflow
