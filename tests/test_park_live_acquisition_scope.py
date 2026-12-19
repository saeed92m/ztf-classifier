"""Regression tests for the Park live-source execution scope."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_WORKFLOW = ROOT / ".github" / "workflows" / "windows-desktop-shell-spike.yml"
DR24_WORKFLOW = ROOT / ".github" / "workflows" / "dr24-api-live-smoke.yml"
SCIENTIFIC_WORKFLOW = ROOT / ".github" / "workflows" / "scientific-validation.yml"


def test_windows_live_dr24_smoke_requires_explicit_opt_in() -> None:
    workflow = WINDOWS_WORKFLOW.read_text(encoding="utf-8")

    assert "run_heavy:" in workflow
    assert "default: false" in workflow
    assert (
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in workflow
    )
    assert "github.event_name == 'push' && github.ref == 'refs/heads/main'" in workflow
    assert "contains(github.event.head_commit.message, '[dr24-live-smoke]')" in workflow
    assert 'dr24SmokeStatus = "NOT_RUN"' in workflow
    assert "dr24_live_smoke_status = $dr24SmokeStatus" in workflow
    assert "dr24_live_smoke_report_sha256 = $dr24SmokeHash" in workflow
    assert "inputs.park_acceptance_confirmed == true" in workflow
    assert "inputs.distribution_terms_confirmed == true" in workflow
    assert "third_party_rights_confirmed:" in workflow
    assert "inputs.third_party_rights_confirmed == true" in workflow
    assert "scientific_validation_run_id:" in workflow
    assert "inputs.scientific_validation_run_id != ''" in workflow
    assert "PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json" in workflow
    assert "preview6_acceptance_manifest.py" in workflow
    assert "frozen-reference-evidence" not in workflow
    assert "scientific-validation-heavy" not in workflow


def test_dr24_live_smoke_is_limited_to_manual_or_dedicated_heavy_branch() -> None:
    workflow = DR24_WORKFLOW.read_text(encoding="utf-8")

    assert '      - "ci/heavy/dr24-live-smoke/**"' in workflow
    assert "research/dr24-api-live-smoke-20261105" not in workflow
    assert "workflow_dispatch:" in workflow
    assert "default: false" in workflow
    assert (
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in workflow
    )
    assert "startsWith(github.ref, 'refs/heads/ci/heavy/dr24-live-smoke/')" in workflow


def test_dr24_live_smoke_branch_does_not_trigger_unrelated_scientific_acquisition() -> (
    None
):
    workflow = SCIENTIFIC_WORKFLOW.read_text(encoding="utf-8")
    assert "ci/heavy/dr24-live-smoke" not in workflow
    assert "ci/heavy/scientific-validation/" in workflow
