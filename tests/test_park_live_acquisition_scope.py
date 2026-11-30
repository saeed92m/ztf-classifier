"""Regression tests for the Park live-source execution scope."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS_WORKFLOW = ROOT / ".github" / "workflows" / "windows-desktop-shell-spike.yml"
DR24_WORKFLOW = ROOT / ".github" / "workflows" / "dr24-api-live-smoke.yml"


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
    assert "third_party_rights_confirmed:" in workflow
    assert "scientific_validation_run_id:" in workflow
    assert "inputs.third_party_rights_confirmed == true" in workflow
    assert "inputs.scientific_validation_run_id != ''" in workflow
    assert "Verify matching Scientific Validation run" in workflow
    assert "scientific-validation-heavy" in workflow
    assert "source_backed_scientific_evidence=PASS" in workflow
    assert (
        'run.get("path", "").split("@", 1)[0] != ".github/workflows/scientific-validation.yml"'
        in workflow
    )
    assert 'evidence.get("artifact_hashes_verified") != 5' in workflow
    assert 'len(data.get("schema_sha256", "")) != 64' in workflow
    assert 'audit.get("source_data_release") != "ZTF DR23"' in workflow


def test_dr24_live_smoke_is_limited_to_manual_or_heavy_branch_execution() -> None:
    workflow = DR24_WORKFLOW.read_text(encoding="utf-8")

    assert '      - "ci/heavy/**"' in workflow
    assert "research/dr24-api-live-smoke-20261105" not in workflow
    assert "workflow_dispatch:" in workflow
    assert "default: false" in workflow
    assert (
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in workflow
    )
    assert "startsWith(github.ref, 'refs/heads/ci/heavy/')" in workflow
