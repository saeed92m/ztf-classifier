from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_preview6_installer_and_release_assets_have_distinct_version() -> None:
    installer = (ROOT / "packaging/windows/installer.nsi").read_text(encoding="utf-8")
    workflow = (
        ROOT / ".github/workflows/windows-desktop-shell-spike.yml"
    ).read_text(encoding="utf-8")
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
    workflow = (
        ROOT / ".github/workflows/windows-desktop-shell-spike.yml"
    ).read_text(encoding="utf-8")
    publish_job = workflow.split("publish-preview:", maxsplit=1)[1]

    assert "default: false" in workflow
    assert "park_acceptance_confirmed" in workflow
    assert "distribution_terms_confirmed" in workflow
    assert (
        "inputs.publish_preview == true && "
        "inputs.park_acceptance_confirmed == true && "
        "inputs.distribution_terms_confirmed == true"
    ) in publish_job
    assert "github.event_name == 'push'" not in publish_job
    assert 'grep -q "DRAFT — NO-GO"' in publish_job
