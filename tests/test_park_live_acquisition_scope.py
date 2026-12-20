"""Regression tests for the Park live-source execution scope."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_WORKFLOW = ROOT / ".github" / "workflows" / "windows-desktop-shell-spike.yml"
DR24_WORKFLOW = ROOT / ".github" / "workflows" / "dr24-api-live-smoke.yml"
SCIENTIFIC_WORKFLOW = ROOT / ".github" / "workflows" / "scientific-validation.yml"
WKS02_WORKFLOW = ROOT / ".github" / "workflows" / "wks02-leaves-dr24-match.yml"


def test_windows_live_dr24_smoke_requires_explicit_manual_opt_in() -> None:
    workflow = WINDOWS_WORKFLOW.read_text(encoding="utf-8")

    assert "run_heavy:" in workflow
    assert "default: false" in workflow
    assert (
        "if: github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in workflow
    )
    assert 'dr24SmokeStatus = "NOT_RUN"' in workflow
    assert "dr24_live_smoke_status = $dr24SmokeStatus" in workflow
    assert "dr24_live_smoke_report_sha256 = $dr24SmokeHash" in workflow
    assert "inputs.park_acceptance_confirmed == true" in workflow
    assert "inputs.distribution_terms_confirmed == true" in workflow


def test_dr24_live_smoke_is_limited_to_manual_or_heavy_branch_execution() -> None:
    workflow = DR24_WORKFLOW.read_text(encoding="utf-8")

    assert '      - "ci/heavy/dr24-api/**"' in workflow
    assert "research/dr24-api-live-smoke-20261105" not in workflow
    assert "workflow_dispatch:" in workflow
    assert "default: false" in workflow
    assert (
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in workflow
    )
    assert "startsWith(github.ref, 'refs/heads/ci/heavy/dr24-api/')" in workflow


def test_heavy_workflows_use_disjoint_branch_namespaces() -> None:
    scientific = SCIENTIFIC_WORKFLOW.read_text(encoding="utf-8")
    dr24 = DR24_WORKFLOW.read_text(encoding="utf-8")
    wks02 = WKS02_WORKFLOW.read_text(encoding="utf-8")

    assert '"ci/heavy/scientific-validation/**"' in scientific
    assert (
        "startsWith(github.ref, 'refs/heads/ci/heavy/scientific-validation/')"
        in scientific
    )
    assert '"ci/heavy/dr24-api/**"' in dr24
    assert "startsWith(github.ref, 'refs/heads/ci/heavy/dr24-api/')" in dr24
    assert '"ci/heavy/wks02/**"' in wks02
    assert "startsWith(github.ref, 'refs/heads/ci/heavy/wks02/')" in wks02
    assert "group: wks02-leaves-dr24-match-${{ github.ref }}" in wks02
    assert "group: wks02-leaves-dr24-match-\\${{ github.ref }}" not in wks02

    assert '"ci/heavy/**"' not in scientific
    assert '"ci/heavy/**"' not in dr24
    assert '"ci/heavy/**"' not in wks02
