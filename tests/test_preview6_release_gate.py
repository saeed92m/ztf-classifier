from __future__ import annotations

import json
from pathlib import Path

import pytest

from ztf_classifier.validation.preview6_acceptance_manifest import (
    ALLOWED_DEVELOPMENT_PLAN_CLAIMS,
    EXPECTED_CLAIMS,
    validate_manifest,
)

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json"


def _passing_manifest(commit: str) -> dict:
    claims = {}
    for claim_id in EXPECTED_CLAIMS:
        if claim_id in ALLOWED_DEVELOPMENT_PLAN_CLAIMS:
            claims[claim_id] = {
                "status": "DEVELOPMENT_PLAN",
                "scope_rationale": "Not claimed in this Phase 1 demonstrator.",
                "scope_evidence": [
                    "docs/acceptance/PREVIEW6_RELEASE_SCOPE_DECISION_2026-12-01.md"
                ],
                "evidence": [],
            }
        else:
            claims[claim_id] = {
                "status": "IN_SCOPE",
                "evidence_requirements": ["exact-release runtime evidence"],
                "evidence": [],
                **(
                    {"acceptance_mode": "DOCUMENTARY_ONLY"}
                    if claim_id == "WKS-14"
                    else {}
                ),
            }

    return {
        "schema_version": "2.0",
        "worksheet_id": "AP-02-140503",
        "release_scope": {
            "profile": "FULL_WORKSHEET_DEMONSTRATOR",
            "worksheet_basis": {
                "section": "2-10",
                "rationale": (
                    "Unimplemented or unvalidated capabilities remain in the "
                    "development plan."
                ),
            },
            "claimed_wks": sorted(EXPECTED_CLAIMS),
            "development_plan_wks": [],
            "commit_binding": (
                "Exact commit binding is checked by runtime build and smoke evidence."
            ),
            "limitations": ["No model inference or scientific model validation."],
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
    assert '!define PRODUCT_VERSION_NUMERIC "0.1.0.6"' in installer
    assert 'VIProductVersion "${PRODUCT_VERSION_NUMERIC}"' in installer
    assert 'OutFile "dist\\ZTFClassifier-${PRODUCT_VERSION}-Setup.exe"' in installer
    assert 'if ($env:GITHUB_HEAD_REF -like "feat/preview5-5-*")' in workflow
    assert '$version = "0.1.0-preview.5.5"' in workflow
    assert '$numericVersion = "0.1.5.5"' in workflow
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
    assert "scientific_validation_run_id:" in workflow
    assert "inputs.scientific_validation_run_id != ''" in publish_job
    assert "alerce_reference" not in publish_job
    assert "frozen-reference-evidence" not in publish_job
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
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in live_step
    )
    assert "github.event_name == 'push' && github.ref == 'refs/heads/main'" in live_step
    assert (
        "contains(github.event.head_commit.message, '[dr24-live-smoke]')" in live_step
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


def test_current_worksheet_manifest_is_a_scope_manifest_not_runtime_pass() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert set(manifest["claims"]) == set(EXPECTED_CLAIMS)
    assert set(manifest["release_scope"]["claimed_wks"]) == set(EXPECTED_CLAIMS)
    assert manifest["release_scope"]["development_plan_wks"] == []
    assert manifest["release_scope"]["profile"] == "FULL_WORKSHEET_DEMONSTRATOR"
    for claim_id, claim in manifest["claims"].items():
        assert claim["status"] == "IN_SCOPE"
        if claim_id == "WKS-14":
            assert claim["acceptance_mode"] == "DOCUMENTARY_ONLY"
        assert claim["evidence"] == []
    assert validate_manifest(manifest, "b" * 40, ROOT) == []


def test_manifest_accepts_full_worksheet_scope_without_claiming_completion() -> None:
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
        "WKS-01 is a mandatory worksheet claim and must be IN_SCOPE" in error
        for error in errors
    )
    assert any("development_plan_wks must be empty" in error for error in errors)


def test_preview6_full_scope_does_not_mark_any_claim_as_accepted() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        RELEASE_PROFILE,
        REPOSITORY_FILES,
    )

    root = Path(__file__).resolve().parents[1]
    scope = json.loads(
        (root / REPOSITORY_FILES["scope_manifest"]).read_text(encoding="utf-8")
    )
    assert RELEASE_PROFILE == "FULL_WORKSHEET_DEMONSTRATOR"
    assert scope["release_scope"]["profile"] == RELEASE_PROFILE
    assert set(scope["release_scope"]["claimed_wks"]) == set(EXPECTED_CLAIMS)
    assert scope["release_scope"]["development_plan_wks"] == []
    assert all(
        claim["status"] == "IN_SCOPE" and claim["evidence"] == []
        for claim in scope["claims"].values()
    )
    assert scope["claims"]["WKS-14"]["acceptance_mode"] == "DOCUMENTARY_ONLY"
    # Scope inclusion is not acceptance. The runtime evidence builder still fails closed
    # until all claim adapters and exact-release evidence exist.


def test_runtime_claim_validator_rejects_partial_evidence_even_with_hashes() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_runtime_claims,
    )

    scope_claims = {"WKS-01": {"status": "IN_SCOPE"}}
    runtime_claims = {
        "WKS-01": {
            "status": "PARTIAL",
            "evidence": [
                {
                    "reference": "release-assets/live-smoke.json",
                    "sha256": "a" * 64,
                    "source_revision": "b" * 40,
                }
            ],
        }
    }

    with pytest.raises(
        ValueError,
        match="WKS-01 runtime evidence status is 'PARTIAL'; PASS is required",
    ):
        validate_runtime_claims(scope_claims, runtime_claims, "b" * 40)


def test_runtime_claim_validator_rejects_claims_outside_scope() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_runtime_claims,
    )

    with pytest.raises(ValueError, match="outside the committed scope: WKS-16"):
        validate_runtime_claims(
            {"WKS-01": {"status": "IN_SCOPE"}},
            {
                "WKS-01": {
                    "status": "PASS",
                    "evidence": [
                        {
                            "reference": "release-assets/live-smoke.json",
                            "sha256": "a" * 64,
                            "source_revision": "b" * 40,
                        }
                    ],
                },
                "WKS-16": {
                    "status": "PASS",
                    "evidence": [
                        {
                            "reference": "release-assets/extra.json",
                            "sha256": "c" * 64,
                            "source_revision": "b" * 40,
                        }
                    ],
                },
            },
            "b" * 40,
        )


def test_runtime_claim_validator_requires_nonempty_commit_bound_evidence() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_runtime_claims,
    )

    scope_claims = {"WKS-01": {"status": "IN_SCOPE"}}
    with pytest.raises(ValueError, match="no accepted runtime evidence records"):
        validate_runtime_claims(
            scope_claims,
            {"WKS-01": {"status": "PASS", "evidence": []}},
            "b" * 40,
        )

    with pytest.raises(ValueError, match="not bound to the release commit"):
        validate_runtime_claims(
            scope_claims,
            {
                "WKS-01": {
                    "status": "PASS",
                    "evidence": [
                        {
                            "reference": "release-assets/live-smoke.json",
                            "sha256": "a" * 64,
                            "source_revision": "c" * 40,
                        }
                    ],
                }
            },
            "b" * 40,
        )

