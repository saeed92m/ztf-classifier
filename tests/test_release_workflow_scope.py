"""Regression tests for the product/release evidence boundary."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCIENTIFIC_WORKFLOW = ROOT / ".github" / "workflows" / "scientific-validation.yml"
RELEASE_WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"


def test_routine_scientific_workflow_does_not_acquire_deferred_or_cpvs_data() -> None:
    workflow = SCIENTIFIC_WORKFLOW.read_text(encoding="utf-8")

    forbidden = (
        "ztf_periodic_781k",
        "ztf_periodic_730k",
        "published_table4.dat",
        "derive-730k",
        "zenodo.org/records/3886372",
        "zenodo.org/records/5764899",
        "independent-benchmark-acquisition:",
        "--benchmark-id star_embed_ztf_40k",
        "Acquire independent StarEmbed source package",
    )
    for value in forbidden:
        assert value not in workflow

    assert "name: Scientific Validation" in workflow
    assert "name: Execute DR24 and ALeRCE source-backed evidence" in workflow
    assert "ztf_dr24_source_subset" in workflow
    assert "alerce_reference" in workflow


def test_heavy_scientific_acquisition_requires_explicit_scope() -> None:
    workflow = SCIENTIFIC_WORKFLOW.read_text(encoding="utf-8")

    assert "schedule:" not in workflow
    assert "tags:" not in workflow
    assert "default: false" in workflow
    assert "github.ref == 'refs/heads/main'" not in workflow
    assert "startsWith(github.ref, 'refs/tags/v')" not in workflow
    assert (
        "github.event_name == 'pull_request' && "
        "startsWith(github.head_ref, 'ci/heavy/')" not in workflow
    )
    assert (
        workflow.count(
            "(github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        )
        == 3
    )
    isolated_push_scopes = (
        "contains(github.ref, '/dr24-')",
        "contains(github.ref, '/full-scientific-audit-')",
    )
    for scope in isolated_push_scopes:
        assert workflow.count(scope) == 1
    assert (
        workflow.count(
            "github.event_name == 'push' && contains(github.ref, '/alerce-wks02-audit-')"
        )
        == 1
    )
    assert workflow.count("!contains(github.ref, '/alerce-wks02-audit-')") == 2

    external_evidence_block = workflow[
        workflow.index(
            "name: Execute DR24 and ALeRCE source-backed evidence"
        ) : workflow.index("name: Verify immutable historical ALeRCE reference")
    ]
    provenance_block = workflow[
        workflow.index(
            "name: Source provenance acquisition and scientific gate readiness"
        ) :
    ]
    assert "!contains(github.ref, '/alerce-wks02-audit-')" in external_evidence_block
    assert "!contains(github.ref, '/alerce-wks02-audit-')" in provenance_block
    assert "startsWith(github.ref, 'refs/heads/ci/heavy/')" not in workflow
    # Keep each OR operator attached to the next condition. This avoids a
    # dangling operator at the end of a YAML folded-scalar line.
    assert all(not line.strip().endswith("||") for line in workflow.splitlines())
    assert (
        workflow.count(
            "(github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        )
        == 3
    )


def test_release_workflow_requires_product_evidence_without_cpvs() -> None:
    workflow = RELEASE_WORKFLOW.read_text(encoding="utf-8")

    forbidden = (
        "ztf_periodic_781k",
        "ztf_periodic_730k",
        "frozen-reference-evidence-ztf_periodic",
        "scientific-frozen-cpvs",
        "cpvs_reconstruction_status.json",
    )
    for value in forbidden:
        assert value not in workflow

    assert "scientific-validation-heavy" in workflow
    assert "ztf_star_embed.acquisition.json" in workflow
    assert "ztf_dr24_source_subset" in workflow
    assert "alerce_reference" in workflow
    assert "frozen-reference-evidence-alerce_reference_frozen_20200609" in workflow


def test_release_publication_is_manual_and_explicitly_authorized() -> None:
    workflow = RELEASE_WORKFLOW.read_text(encoding="utf-8")

    assert "workflow_run:" not in workflow
    assert "workflow_dispatch:" in workflow
    assert "default: false" in workflow
    assert "inputs.publish == true" in workflow
    assert "inputs.validation_run_id" in workflow
    assert "inputs.release_sha" in workflow
    assert '"head_branch": "main"' in workflow
    assert '"conclusion": "success"' in workflow


def test_release_workflow_never_moves_existing_tags_or_overwrites_releases() -> None:
    workflow = RELEASE_WORKFLOW.read_text(encoding="utf-8")

    assert "gh api --method DELETE" not in workflow
    assert "--clobber" not in workflow
    assert "gh release edit" not in workflow
    assert "Repair existing mutable release in place" not in workflow
    assert "Refusing to delete or move an existing tag" in workflow
    assert "refusing to overwrite assets or edit release metadata" in workflow


def test_windows_preview_release_publishes_runtime_evidence_assets() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "windows-desktop-shell-spike.yml"
    ).read_text(encoding="utf-8")

    for asset in (
        "release-assets/preview6-runtime-evidence-manifest.json",
        "release-assets/desktop-gui-smoke-test-build.json",
        "release-assets/desktop-gui-smoke-test-installed.json",
    ):
        assert asset in workflow


def test_windows_build_manifest_records_hashes_required_by_runtime_evidence() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "windows-desktop-shell-spike.yml"
    ).read_text(encoding="utf-8")
    runtime_builder = (
        ROOT / "src" / "ztf_classifier" / "validation" / "preview6_release_evidence.py"
    ).read_text(encoding="utf-8")

    for field in (
        "desktop_self_test_sha256",
        "gui_smoke_test_build_sha256",
        "gui_smoke_test_installed_sha256",
        "dependency_manifest_sha256",
    ):
        assert field in workflow
        assert field in runtime_builder


def _valid_preview6_scope_manifest(scope_file: Path) -> dict:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        ALLOWED_DEVELOPMENT_PLAN_CLAIMS,
        EXPECTED_CLAIMS,
        EXPECTED_RELEASE_CLAIMS,
    )

    scope_file.write_text("Preview 6 scope evidence", encoding="utf-8")
    claims = {}
    for claim_id in EXPECTED_CLAIMS:
        if claim_id in ALLOWED_DEVELOPMENT_PLAN_CLAIMS:
            claims[claim_id] = {
                "status": "DEVELOPMENT_PLAN",
                "scope_rationale": "Not claimed in this Phase 1 demonstrator.",
                "scope_evidence": [scope_file.name],
                "evidence": [],
            }
        else:
            claims[claim_id] = {
                "status": "IN_SCOPE",
                "evidence_requirements": ["release artifact"],
                "evidence": [],
            }

    return {
        "schema_version": "2.0",
        "worksheet_id": "AP-02-140503",
        "release_scope": {
            "profile": "PHASE_1_FEATURE_ANALYSIS_DEMONSTRATOR",
            "worksheet_basis": {
                "section": "2-10",
                "rationale": "Unimplemented capabilities remain in the development plan.",
            },
            "claimed_wks": sorted(EXPECTED_RELEASE_CLAIMS),
            "development_plan_wks": sorted(ALLOWED_DEVELOPMENT_PLAN_CLAIMS),
            "commit_binding": "Runtime build manifest and same-commit DR24 smoke report.",
            "limitations": ["No model inference."],
        },
        "claims": claims,
    }


def test_preview6_scope_manifest_accepts_explicit_development_plan(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert errors == []


def test_preview6_scope_manifest_rejects_unverified_release_claim(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    payload["claims"]["WKS-04"]["status"] = "PARTIAL"
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any(
        "WKS-04 is a release claim and must be IN_SCOPE" in error for error in errors
    )


def test_preview6_scope_manifest_rejects_unapproved_development_plan_item(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    payload["release_scope"]["development_plan_wks"].append("WKS-03")
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any("development_plan_wks does not match" in error for error in errors)


def test_preview6_scope_manifest_rejects_missing_scope_evidence(tmp_path: Path) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    payload["claims"]["WKS-05"]["scope_evidence"] = ["missing.md"]
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any("scope_evidence path is missing or unsafe" in error for error in errors)


def test_preview6_scope_manifest_rejects_self_referential_source_revision(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    payload["claims"]["WKS-01"]["evidence"] = [
        {
            "reference": "runtime-report.json",
            "sha256": "b" * 64,
            "source_revision": "a" * 40,
        }
    ]
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any("must not contain source_revision" in error for error in errors)


def test_preview6_scope_manifest_requires_full_commit_sha(tmp_path: Path) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    errors = validate_manifest(payload, "not-a-commit", tmp_path)

    assert any(
        "expected_commit must be a full lowercase 40-character Git SHA" in error
        for error in errors
    )


def test_preview6_runtime_evidence_selects_exact_commit_main_push() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        select_successful_run,
    )

    expected = "a" * 40
    runs = [
        {
            "id": 1,
            "name": "CI",
            "head_sha": expected,
            "head_branch": "feature",
            "event": "pull_request",
            "status": "completed",
            "conclusion": "success",
            "created_at": "2026-12-01T10:00:00Z",
        },
        {
            "id": 2,
            "name": "CI",
            "head_sha": expected,
            "head_branch": "main",
            "event": "push",
            "status": "completed",
            "conclusion": "success",
            "created_at": "2026-12-01T11:00:00Z",
        },
    ]

    assert select_successful_run(runs, "CI", expected)["id"] == 2


def test_preview6_runtime_evidence_rejects_skipped_jobs() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        verify_successful_jobs,
    )

    jobs = [
        {"id": 1, "name": "Test Suite", "status": "completed", "conclusion": "success"},
        {
            "id": 2,
            "name": "Scientific Validation",
            "status": "completed",
            "conclusion": "skipped",
        },
    ]

    with pytest.raises(ValueError, match="not PASS"):
        verify_successful_jobs(jobs, "CI")


def test_preview6_runtime_manifest_binds_claims_and_development_plan() -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        ALLOWED_DEVELOPMENT_PLAN_CLAIMS,
        EXPECTED_CLAIMS,
        EXPECTED_RELEASE_CLAIMS,
    )
    from ztf_classifier.validation.preview6_release_evidence import (
        ASSET_FILES,
        RELEASE_PROFILE,
        REPOSITORY_FILES,
        REQUIRED_WORKFLOWS,
        build_runtime_evidence_manifest,
    )

    release_commit = "a" * 40
    scope = {
        "release_scope": {
            "profile": RELEASE_PROFILE,
            "claimed_wks": sorted(EXPECTED_RELEASE_CLAIMS),
            "development_plan_wks": sorted(ALLOWED_DEVELOPMENT_PLAN_CLAIMS),
            "limitations": ["No model inference."],
        },
        "claims": {},
    }
    for claim_id in EXPECTED_CLAIMS:
        if claim_id in ALLOWED_DEVELOPMENT_PLAN_CLAIMS:
            scope["claims"][claim_id] = {
                "status": "DEVELOPMENT_PLAN",
                "scope_rationale": "Not claimed in Preview 6.",
            }
        else:
            scope["claims"][claim_id] = {"status": "IN_SCOPE"}

    release_assets = {
        filename: "c" * 64
        for filename in ASSET_FILES.values()
        if filename != ASSET_FILES["checksums"]
    }
    repository_files = {key: "b" * 64 for key in REPOSITORY_FILES}
    workflow_runs = {}
    for index, name in enumerate(REQUIRED_WORKFLOWS, start=1):
        run = {
            "id": index,
            "name": name,
            "html_url": f"https://github.com/example/repo/actions/runs/{index}",
            "head_sha": release_commit,
            "head_branch": "main",
            "event": "push",
            "status": "completed",
            "conclusion": "success",
        }
        workflow_runs[name] = {
            "run": run,
            "record": {
                "run_metadata_sha256": "d" * 64,
                "artifacts": (
                    [
                        {
                            "id": 100,
                            "name": "dr24-ui-contract-report",
                            "digest": "sha256:" + "e" * 64,
                            "expired": False,
                        }
                    ]
                    if name == "DR24 Batch Workbench UI Contract"
                    else []
                ),
            },
        }

    build_manifest = {
        "source_commit": release_commit,
        "release_scope_profile": RELEASE_PROFILE,
        "signature_status": "UNSIGNED_CHECKSUMMED",
        "dr24_live_smoke_status": "PASS",
        "installer_sha256": release_assets[ASSET_FILES["installer"]],
        "user_manual_sha256": release_assets[ASSET_FILES["user_manual"]],
        "quick_start_sha256": release_assets[ASSET_FILES["quick_start"]],
        "park_demonstrator_brief_sha256": release_assets[ASSET_FILES["park_brief"]],
        "desktop_self_test_sha256": release_assets[ASSET_FILES["self_test"]],
        "gui_smoke_test_build_sha256": release_assets[ASSET_FILES["gui_smoke_build"]],
        "gui_smoke_test_installed_sha256": release_assets[
            ASSET_FILES["gui_smoke_installed"]
        ],
        "dependency_manifest_sha256": release_assets[ASSET_FILES["dependencies"]],
        "dr24_live_smoke_report_sha256": release_assets[ASSET_FILES["live_smoke"]],
    }
    live_smoke = {
        "status": "PASS",
        "code_revision": release_commit,
        "classification_status": "NOT_EVALUATED",
        "feature_output_sha256": ["f" * 64],
        "feature_order_sha256": ["e" * 64],
    }
    current_run = {
        "id": 999,
        "name": "Windows Desktop Preview Build",
        "head_sha": release_commit,
        "head_branch": "main",
        "event": "workflow_dispatch",
    }

    manifest = build_runtime_evidence_manifest(
        scope_manifest=scope,
        release_commit=release_commit,
        current_run=current_run,
        workflow_runs=workflow_runs,
        release_assets=release_assets,
        repository_files=repository_files,
        build_manifest=build_manifest,
        live_smoke_report=live_smoke,
    )

    assert manifest["release_commit"] == release_commit
    assert manifest["claims"]["WKS-01"]["status"] == "PASS"
    assert manifest["claims"]["WKS-13"]["evidence"][1]["artifact_id"] == 100
    assert manifest["development_plan"]["WKS-05"]["status"] == "DEVELOPMENT_PLAN"
    assert manifest["scientific_status"]["classification_status"] == "NOT_EVALUATED"
