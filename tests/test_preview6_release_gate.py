from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_preview6_installer_and_release_assets_have_distinct_version() -> None:
    installer = (ROOT / "packaging/windows/installer.nsi").read_text(encoding="utf-8")
    workflow = (ROOT / ".github/workflows/windows-desktop-shell-spike.yml").read_text(
        encoding="utf-8"
    )
    preview5_notes = (
        ROOT / ".github/release-notes/desktop-v0.1.0-preview.5.md"
    ).read_text(encoding="utf-8")
    preview6_notes = (
        ROOT / ".github/release-notes/desktop-v0.1.0-preview.6.md"
    ).read_text(encoding="utf-8")

    assert '!define PRODUCT_VERSION "0.1.0-preview.6"' in installer
    assert 'VIProductVersion "0.1.0.6"' in installer
    assert 'OutFile "dist\\ZTFClassifier-0.1.0-preview.6-Setup.exe"' in installer
    assert "desktop-v0.1.0-preview.6" in workflow
    assert "ZTFClassifier-0.1.0-preview.6-Setup.exe" in workflow
    assert "0.1.0-preview.5" in preview5_notes
    assert "0.1.0-preview.6" in preview6_notes
    assert "DRAFT — NO-GO" in preview6_notes


def test_preview6_publication_requires_all_acceptance_and_terms_gates() -> None:
    workflow = (ROOT / ".github/workflows/windows-desktop-shell-spike.yml").read_text(
        encoding="utf-8"
    )
    publish_job = workflow.split("publish-preview:", maxsplit=1)[1]

    assert "default: false" in workflow
    assert "park_acceptance_confirmed" in workflow
    assert "distribution_terms_confirmed" in workflow
    for required_gate in (
        "github.event_name == 'workflow_dispatch'",
        "inputs.run_heavy == true",
        "inputs.publish_preview == true",
        "inputs.park_acceptance_confirmed == true",
        "inputs.distribution_terms_confirmed == true",
        "inputs.third_party_rights_confirmed == true",
        "inputs.scientific_validation_run_id != ''",
    ):
        assert required_gate in publish_job
    assert "github.event_name == 'push'" not in publish_job
    assert 'grep -q "DRAFT — NO-GO"' in publish_job


def test_live_dr24_source_access_requires_explicit_heavy_opt_in() -> None:
    api_workflow = (ROOT / ".github/workflows/dr24-api-live-smoke.yml").read_text(
        encoding="utf-8"
    )
    windows_workflow = (
        ROOT / ".github/workflows/windows-desktop-shell-spike.yml"
    ).read_text(encoding="utf-8")

    assert "workflow_dispatch:" in api_workflow
    assert "run_heavy:" in api_workflow
    assert "default: false" in api_workflow
    assert '"ci/heavy/dr24-api/**"' in api_workflow
    assert "feat/dr24-native-feature-analysis-20261128" not in api_workflow
    assert "research/dr24-api-live-smoke-20261105" not in api_workflow
    assert "pull_request:" not in api_workflow
    assert (
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in api_workflow
    )
    assert (
        "github.event_name == 'push' && startsWith(github.ref, 'refs/heads/ci/heavy/dr24-api/')"
        in api_workflow
    )

    live_step = windows_workflow.split(
        "Run bounded live DR24 single- and multi-OID smoke", maxsplit=1
    )[1]
    assert (
        "if: github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in live_step
    )
    assert '$dr24SmokeStatus = "NOT_RUN"' in windows_workflow
    assert "$dr24SmokeReport = $null" in windows_workflow
    assert "dr24_live_smoke_status = $dr24SmokeStatus" in windows_workflow
    assert "dr24_live_smoke_report_sha256 = $dr24SmokeHash" in windows_workflow
    assert "if-no-files-found: warn" in windows_workflow
    assert (
        "inputs.run_heavy == true"
        in windows_workflow.split("publish-preview:", maxsplit=1)[1]
    )



def test_frozen_reference_release_gate_matches_acquisition_manifest() -> None:
    workflow = (ROOT / ".github/workflows/windows-desktop-shell-spike.yml").read_text(
        encoding="utf-8"
    )
    acquisition = (ROOT / "scripts/acquire_frozen_reference_evidence.py").read_text(
        encoding="utf-8"
    )
    publish_job = workflow.split("publish-preview:", maxsplit=1)[1]

    assert '"benchmark_id": benchmark_id' in acquisition
    assert '"md5": actual_md5' in acquisition
    assert '"sha256": _sha256(archive)' in acquisition
    assert (
        'frozen.get("benchmark_id") != "alerce_reference_frozen_20200609"'
        in publish_job
    )
    assert 'frozen.get("md5") != "f0c8c47fb530613718a3cf0c4678a3e4"' in publish_job
    assert 're.fullmatch(r"[0-9a-f]{64}", frozen.get("sha256", ""))' in publish_job
    assert 'payload.get("immutable") is not True' in publish_job
    assert (
        '"frozen_reference/evidence_manifest.json"'
        not in publish_job.split("for relative in (", maxsplit=1)[1].split(
            "):", maxsplit=1
        )[0]
    )
