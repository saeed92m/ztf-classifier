from pathlib import Path


def test_windows_preview_live_dr24_smoke_requires_explicit_opt_in():
    workflow = Path(".github/workflows/windows-desktop-shell-spike.yml").read_text(
        encoding="utf-8"
    )
    assert "run_heavy:" in workflow
    assert "default: false" in workflow
    assert (
        "if: github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in workflow
    )
    assert "dr24_live_smoke_status = $dr24SmokeStatus" in workflow
    assert "dr24SmokeStatus = \"NOT_RUN\"" in workflow
    assert "inputs.park_acceptance_confirmed == true" in workflow
    assert "inputs.distribution_terms_confirmed == true" in workflow
