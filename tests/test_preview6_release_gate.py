from __future__ import annotations

import json
from pathlib import Path

import pytest

from ztf_classifier.validation.preview6_acceptance_manifest import (
    EXPECTED_CLAIMS,
    EXPECTED_RELEASE_CLAIMS,
    validate_manifest,
)
from ztf_classifier.validation.preview6_release_evidence import (
    ASSET_FILES,
    CURRENT_WINDOWS_REQUIRED_JOBS,
    RELEASE_PROFILE,
    REPOSITORY_FILES,
    REQUIRED_JOBS,
    REQUIRED_WORKFLOWS,
    require_full_worksheet_claims,
    select_successful_run,
    validate_wks14_schedule,
    verify_successful_jobs,
)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json"


def _passing_manifest(commit: str) -> dict:
    claims = {
        claim_id: {
            "status": "IN_SCOPE",
            "evidence_requirements": ["exact-release runtime evidence"],
            "evidence": [],
        }
        for claim_id in EXPECTED_CLAIMS
    }
    return {
        "schema_version": "2.0",
        "worksheet_id": "AP-02-140503",
        "release_scope": {
            "profile": "FULL_WORKSHEET_DEMONSTRATOR",
            "worksheet_basis": {
                "section": "2-10",
                "rationale": "All 15 worksheet claims must pass before publication.",
            },
            "claimed_wks": sorted(EXPECTED_RELEASE_CLAIMS),
            "development_plan_wks": [],
            "commit_binding": (
                "Exact commit binding is checked by runtime build and smoke evidence."
            ),
            "limitations": ["IN_SCOPE does not mean implemented or accepted."],
        },
        "claims": claims,
    }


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


def test_preview6_publication_requires_claim_evidence_and_human_terms_gates() -> None:
    workflow = (ROOT / ".github/workflows/windows-desktop-shell-spike.yml").read_text(
        encoding="utf-8"
    )
    publish_job = workflow.split("publish-preview:", maxsplit=1)[1]

    assert "default: false" in workflow
    for required_gate in (
        "github.event_name == 'workflow_dispatch'",
        "inputs.run_heavy == true",
        "inputs.publish_preview == true",
        "inputs.park_acceptance_confirmed == true",
        "inputs.distribution_terms_confirmed == true",
        "inputs.third_party_rights_confirmed == true",
    ):
        assert required_gate in publish_job
    assert "scientific_validation_run_id" not in workflow
    assert "build_preview6_runtime_evidence_manifest.py" in publish_job
    assert "preview6-runtime-evidence-manifest.json" in publish_job
    assert "PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json" in publish_job
    assert "preview6_acceptance_manifest.py" in publish_job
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
    assert '"ci/heavy/dr24-live-smoke/**"' in api_workflow
    assert "feat/dr24-native-feature-analysis-20261128" not in api_workflow
    assert "research/dr24-api-live-smoke-20261105" not in api_workflow
    assert "pull_request:" not in api_workflow
    assert (
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in api_workflow
    )
    assert (
        "github.event_name == 'push' && startsWith(github.ref, 'refs/heads/ci/heavy/dr24-live-smoke/')"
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


def test_current_worksheet_manifest_is_full_scope_not_runtime_pass() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert set(manifest["claims"]) == set(EXPECTED_CLAIMS)
    assert set(manifest["release_scope"]["claimed_wks"]) == set(EXPECTED_CLAIMS)
    assert manifest["release_scope"]["development_plan_wks"] == []
    assert manifest["release_scope"]["profile"] == RELEASE_PROFILE
    for claim in manifest["claims"].values():
        assert claim["status"] == "IN_SCOPE"
        assert claim["evidence"] == []
    assert validate_manifest(manifest, "b" * 40, ROOT) == []


def test_full_scope_decision_supersedes_phase_one_only_decision() -> None:
    current = (
        ROOT / "docs/acceptance/PREVIEW6_RELEASE_SCOPE_DECISION_2026-12-02.md"
    ).read_text(encoding="utf-8")
    historical = (
        ROOT / "docs/acceptance/PREVIEW6_RELEASE_SCOPE_DECISION_2026-12-01.md"
    ).read_text(encoding="utf-8")

    assert "WKS-01 through WKS-15" in current
    assert "FULL SCOPE APPROVED" in current
    assert "Superseded for Preview 6 scope on 2026-12-02" in historical


def test_manifest_accepts_full_worksheet_scope() -> None:
    commit = "b" * 40
    errors = validate_manifest(_passing_manifest(commit), commit, ROOT)
    assert errors == []


def test_manifest_rejects_missing_claims_and_invalid_scope_assignments() -> None:
    commit = "b" * 40
    manifest = _passing_manifest(commit)
    del manifest["claims"]["WKS-15"]
    manifest["claims"]["WKS-01"]["status"] = "PASS"
    manifest["release_scope"]["development_plan_wks"].append("WKS-03")

    errors = validate_manifest(manifest, commit, ROOT)
    assert any("missing worksheet claims: WKS-15" in error for error in errors)
    assert any(
        "WKS-01 is in the full worksheet scope and must be IN_SCOPE" in error
        for error in errors
    )
    assert any("development_plan_wks must be empty" in error for error in errors)


def test_wks02_identity_reports_are_mandatory_release_assets() -> None:
    assert (
        ASSET_FILES["identity_association"] == "dr24-identity-association-report.json"
    )
    assert (
        ASSET_FILES["wks02_evidence_validation"]
        == "wks02-evidence-validation-report.json"
    )


def test_all_worksheet_delivery_artifacts_are_mandatory_release_assets() -> None:
    required = {
        "Park_End_to_End_Acceptance_Script.md",
        "target-windows-clean-install-report.json",
        "park-demo-recording.mp4",
        "api-contract-test-report.json",
        "batch-gui-parity-report.json",
        "api-batch-provenance-log.json",
        "report-export-examples.zip",
        "Data_Card.md",
        "API_Developer_Guide.md",
        "Developer_Guide.md",
        "Rights_Licensing_Record.md",
        "Commercialization_Readiness_Checklist.md",
        "Support_Upgrade_Instructions.md",
    }

    assert required.issubset(set(ASSET_FILES.values()))


def test_release_evidence_uses_real_workflow_and_job_names() -> None:
    assert REQUIRED_WORKFLOWS == (
        "CI",
        "CodeQL",
        "Product Scope Audit",
        "Scientific Validation",
    )
    assert (
        "Verify immutable historical ALeRCE reference"
        in REQUIRED_JOBS["Scientific Validation"]
    )
    assert CURRENT_WINDOWS_REQUIRED_JOBS == (
        "Windows runtime, installer and install/uninstall smoke",
    )


def test_successful_workflow_dispatch_is_accepted_for_exact_commit_evidence() -> None:
    commit = "c" * 40
    runs = [
        {
            "name": "Scientific Validation",
            "head_sha": commit,
            "head_branch": "main",
            "event": "workflow_dispatch",
            "status": "completed",
            "conclusion": "success",
            "created_at": "2026-12-02T12:00:00Z",
        }
    ]
    assert select_successful_run(runs, "Scientific Validation", commit) == runs[0]


def test_required_jobs_pass_even_when_non_release_publish_job_is_skipped() -> None:
    jobs = [
        {
            "name": "Windows runtime, installer and install/uninstall smoke",
            "status": "completed",
            "conclusion": "success",
            "id": 1,
        },
        {
            "name": "Publish GitHub Windows preview pre-release",
            "status": "completed",
            "conclusion": "skipped",
            "id": 2,
        },
    ]
    verified = verify_successful_jobs(
        jobs,
        "Windows Desktop Preview Build",
        CURRENT_WINDOWS_REQUIRED_JOBS,
    )
    assert len(verified) == 1
    assert verified[0]["conclusion"] == "success"


def test_full_worksheet_release_gate_blocks_until_all_claim_adapters_exist() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["release_scope"]["profile"] == RELEASE_PROFILE
    assert set(manifest["release_scope"]["claimed_wks"]) == set(EXPECTED_CLAIMS)

    implemented_claims = {
        "WKS-01",
        "WKS-03",
        "WKS-04",
        "WKS-11",
        "WKS-12",
        "WKS-13",
        "WKS-15",
    }
    with pytest.raises(ValueError, match="missing evidence adapters"):
        require_full_worksheet_claims({claim_id: {} for claim_id in implemented_claims})

    passing_claims = {
        claim_id: {
            "status": "PASS",
            "evidence": [
                {
                    "reference": f"evidence/{claim_id}.json",
                    "sha256": "a" * 64,
                    "source_revision": "b" * 40,
                }
            ],
        }
        for claim_id in EXPECTED_CLAIMS
    }
    require_full_worksheet_claims(passing_claims, release_commit="b" * 40)

    passing_claims["WKS-14"]["status"] = "IN_SCOPE"
    with pytest.raises(ValueError, match="claims without PASS evidence: WKS-14"):
        require_full_worksheet_claims(passing_claims, release_commit="b" * 40)

    passing_claims["WKS-14"]["status"] = "PASS"
    passing_claims["WKS-14"]["evidence"][0]["source_revision"] = "c" * 40
    with pytest.raises(ValueError, match="claims without PASS evidence: WKS-14"):
        require_full_worksheet_claims(passing_claims, release_commit="b" * 40)


def test_wks14_schedule_source_is_present_in_release_evidence_contract() -> None:
    schedule_path = REPOSITORY_FILES["phase_schedule_source"]
    assert schedule_path == (
        "docs/acceptance/PREVIEW6_SIX_MONTH_PHASE_SCHEDULE_2026-12-03.md"
    )
    assert (ROOT / schedule_path).is_file()


def test_wks14_schedule_blocks_pending_owner_and_execution_records() -> None:
    schedule_path = ROOT / REPOSITORY_FILES["phase_schedule_source"]
    schedule_text = schedule_path.read_text(encoding="utf-8")

    with pytest.raises(ValueError, match="project owner approval is not APPROVED"):
        validate_wks14_schedule(schedule_text)


def test_wks14_schedule_passes_only_after_approval_and_assignments() -> None:
    schedule_path = ROOT / REPOSITORY_FILES["phase_schedule_source"]
    schedule_text = schedule_path.read_text(encoding="utf-8")
    approved_text = (
        schedule_text.replace(
            "- Project owner approval: **PENDING**",
            "- Project owner approval: **APPROVED**",
        )
        .replace(
            "- Calendar start date: **PENDING**",
            "- Calendar start date: **2026-12-03**",
        )
        .replace(
            "- Named delivery owners: **PENDING**",
            "- Named delivery owners: **Recorded in section 6**",
        )
        .replace(
            "- Actual milestone register: **PENDING**",
            "- Actual milestone register: **Updated in section 3**",
        )
        .replace("Named person not recorded", "Assigned: Test Engineer")
        .replace("Appointment not evidenced", "Assigned: Test Reviewer")
        .replace("- [ ]", "- [x]")
    )

    validate_wks14_schedule(approved_text)
