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
            "(github.event_name == 'workflow_dispatch' && inputs.run_heavy == true) ||"
        )
        == 3
    )
    heavy_push_conditions = [
        line.strip()
        for line in workflow.splitlines()
        if "startsWith(github.ref, 'refs/heads/ci/heavy/scientific-validation/')"
        in line
    ]
    assert len(heavy_push_conditions) == 3
    assert "startsWith(github.ref, 'refs/heads/ci/heavy/')" not in workflow
    assert all(not line.endswith("||") for line in heavy_push_conditions)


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

    assert "scientific-validation-heavy" not in workflow
    assert "ztf_star_embed.acquisition.json" not in workflow
    assert "ztf_star_embed" not in workflow
    assert "scientific-validation-external-source-evidence" in workflow
    assert "scientific-validation-provenance" in workflow
    assert "source_probe.json" in workflow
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
    assert '"event": "workflow_dispatch"' in workflow
    assert '"conclusion": "success"' in workflow
    assert "Validate benchmark and cumulative lifecycle contracts" in workflow
    assert "Execute DR24 and ALeRCE source-backed evidence" in workflow
    assert "Verify immutable historical ALeRCE reference" in workflow
    assert "Source provenance acquisition and scientific gate readiness" in workflow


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


def test_preview6_windows_build_manifest_uses_full_worksheet_scope() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "windows-desktop-shell-spike.yml"
    ).read_text(encoding="utf-8")
    runtime_builder = (
        ROOT / "src" / "ztf_classifier" / "validation" / "preview6_release_evidence.py"
    ).read_text(encoding="utf-8")

    assert (
        '$scopeManifestPath = "docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json"'
        in workflow
    )
    assert (
        "$scopeManifest = Get-Content -LiteralPath $scopeManifestPath -Raw | ConvertFrom-Json"
        in workflow
    )
    assert (
        "$releaseScopeProfile = [string]$scopeManifest.release_scope.profile"
        in workflow
    )
    assert 'if ($releaseScopeProfile -ne "FULL_WORKSHEET_DEMONSTRATOR")' in workflow
    assert "PHASE_1_FEATURE_ANALYSIS_DEMONSTRATOR" not in workflow
    assert 'RELEASE_PROFILE = "FULL_WORKSHEET_DEMONSTRATOR"' in runtime_builder

    live_step = workflow.split(
        "- name: Run bounded live DR24 single- and multi-OID smoke", maxsplit=1
    )[1].split("- name:", maxsplit=1)[0]
    assert (
        "github.event_name == 'workflow_dispatch' && inputs.run_heavy == true"
        in live_step
    )
    assert "github.event_name == 'push' && github.ref == 'refs/heads/main'" in live_step
    assert (
        "contains(github.event.head_commit.message, '[dr24-live-smoke]')" in live_step
    )


def _valid_preview6_scope_manifest(scope_file: Path) -> dict:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        EXPECTED_CLAIMS,
    )

    scope_file.write_text("Preview 6 scope evidence", encoding="utf-8")
    claims = {}
    for claim_id in EXPECTED_CLAIMS:
        claim = {
            "status": "IN_SCOPE",
            "evidence_requirements": ["exact-release evidence"],
            "evidence": [],
        }
        if claim_id == "WKS-14":
            claim["acceptance_mode"] = "DOCUMENTARY_ONLY"
        claims[claim_id] = claim

    return {
        "schema_version": "2.0",
        "worksheet_id": "AP-02-140503",
        "release_scope": {
            "profile": "FULL_WORKSHEET_DEMONSTRATOR",
            "worksheet_basis": {
                "section": "2-10",
                "rationale": "All 15 worksheet claims remain mandatory; scope is not acceptance.",
            },
            "claimed_wks": sorted(EXPECTED_CLAIMS),
            "development_plan_wks": [],
            "commit_binding": "Runtime exact-commit evidence binds the release.",
            "limitations": ["No model inference."],
        },
        "claims": claims,
    }


def test_preview6_scope_manifest_accepts_full_worksheet_scope(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert errors == []


def test_preview6_scope_manifest_rejects_unverified_worksheet_claim(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    payload["claims"]["WKS-04"]["status"] = "PARTIAL"
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any(
        "WKS-04 is a mandatory worksheet claim and must be IN_SCOPE" in error
        for error in errors
    )


def test_preview6_scope_manifest_rejects_development_plan_exclusion(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    payload["release_scope"]["development_plan_wks"].append("WKS-03")
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any("development_plan_wks must be empty" in error for error in errors)


def test_preview6_scope_manifest_rejects_missing_evidence_requirements(
    tmp_path: Path,
) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    del payload["claims"]["WKS-05"]["evidence_requirements"]
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any(
        "WKS-05.evidence_requirements must be a non-empty list" in error
        for error in errors
    )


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


def test_preview6_runtime_manifest_fails_closed_for_unadapted_in_scope_claim() -> None:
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

    with pytest.raises(
        ValueError,
        match="WKS-02 is in scope but has no runtime evidence adapter",
    ):
        build_runtime_evidence_manifest(
            scope_manifest=scope,
            release_commit=release_commit,
            current_run=current_run,
            workflow_runs=workflow_runs,
            release_assets=release_assets,
            repository_files=repository_files,
            build_manifest=build_manifest,
            live_smoke_report=live_smoke,
            scientific_validation_run={
                "run_id": 321,
                "workflow_path": ".github/workflows/scientific-validation.yml",
                "head_sha": release_commit,
                "head_branch": "main",
                "event": "workflow_dispatch",
                "status": "completed",
                "conclusion": "success",
                "jobs": [
                    {
                        "id": index,
                        "name": name,
                        "status": "completed",
                        "conclusion": "success",
                    }
                    for index, name in enumerate(
                        (
                            "Validate benchmark and cumulative lifecycle contracts",
                            "Execute DR24 and ALeRCE source-backed evidence",
                            "Verify immutable historical ALeRCE reference (alerce_reference_frozen_20200609)",
                            "Source provenance acquisition and scientific gate readiness",
                        ),
                        start=1,
                    )
                ],
                "artifacts": [
                    {
                        "id": index,
                        "name": name,
                        "digest": "sha256:" + str(index) * 64,
                        "expired": False,
                        "size_in_bytes": 1024,
                    }
                    for index, name in enumerate(
                        (
                            "scientific-validation-external-source-evidence",
                            "frozen-reference-evidence-alerce_reference_frozen_20200609",
                            "scientific-validation-provenance",
                        ),
                        start=1,
                    )
                ],
            },
        )


def test_phase_alpha_bounded_source_workflow_is_manual_and_size_bounded() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "phase-alpha-bounded-source-evidence.yml"
    ).read_text(encoding="utf-8")

    assert "workflow_dispatch:" in workflow
    assert "run_bounded_evidence:" in workflow
    assert "default: false" in workflow
    assert "inputs.run_bounded_evidence == true" in workflow
    assert "scripts/acquire_external_source_evidence.py" in workflow
    assert "python -m ztf_classifier.validation.source_probe" in workflow
    assert "if-no-files-found: warn" in workflow
    assert "acquire_frozen_reference_evidence.py" not in workflow
    assert "frozen_reference" not in workflow
    assert "timeout-minutes: 45" in workflow


def test_phase_alpha_bounded_source_workflow_does_not_publish_raw_rows() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "phase-alpha-bounded-source-evidence.yml"
    ).read_text(encoding="utf-8")
    upload = workflow.split("Upload bounded source evidence", maxsplit=1)[1]

    assert "source_probe.json" in upload
    assert "source_partitions.json" in upload
    assert "response.tsv.evidence.json" in upload
    assert "alerce_reference/query.json" in upload
    assert "ztf_dr24_source_subset/query.json" in upload
    assert "ztf_dr24_source_subset/response.tsv\n" not in upload
    assert "alerce_reference/response.tsv\n" not in upload


def test_preview6_scientific_validation_run_is_bound_to_exact_main_commit() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_scientific_validation_run,
    )

    expected = "a" * 40
    run = {
        "id": 123,
        "name": "Scientific Validation",
        "path": ".github/workflows/scientific-validation.yml",
        "head_sha": expected,
        "head_branch": "main",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
        "html_url": "https://github.com/example/repo/actions/runs/123",
    }
    required_jobs = [
        "Validate benchmark and cumulative lifecycle contracts",
        "Execute DR24 and ALeRCE source-backed evidence",
        "Verify immutable historical ALeRCE reference",
        "Source provenance acquisition and scientific gate readiness",
    ]
    jobs = [
        {"id": index, "name": name, "status": "completed", "conclusion": "success"}
        for index, name in enumerate(required_jobs, start=1)
    ]
    required_artifacts = [
        "scientific-validation-external-source-evidence",
        "frozen-reference-evidence-alerce_reference_frozen_20200609",
        "scientific-validation-provenance",
    ]
    artifacts = [
        {
            "id": index,
            "name": name,
            "digest": "sha256:" + str(index) * 64,
            "expired": False,
            "size_in_bytes": 1024,
        }
        for index, name in enumerate(required_artifacts, start=1)
    ]

    record = validate_scientific_validation_run(run, jobs, artifacts, expected)

    assert record["run_id"] == 123
    assert record["head_sha"] == expected
    assert {item["name"] for item in record["artifacts"]} == set(required_artifacts)


def test_preview6_scientific_validation_run_rejects_wrong_commit() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_scientific_validation_run,
    )

    run = {
        "id": 123,
        "name": "Scientific Validation",
        "path": ".github/workflows/scientific-validation.yml",
        "head_sha": "b" * 40,
        "head_branch": "main",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
    }
    jobs = []
    artifacts = []

    with pytest.raises(ValueError, match="exact release commit"):
        validate_scientific_validation_run(run, jobs, artifacts, "a" * 40)


def test_preview6_scientific_validation_run_rejects_skipped_source_job() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_scientific_validation_run,
    )

    expected = "a" * 40
    run = {
        "id": 123,
        "name": "Scientific Validation",
        "path": ".github/workflows/scientific-validation.yml",
        "head_sha": expected,
        "head_branch": "main",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
    }
    jobs = [
        {
            "id": index,
            "name": name,
            "status": "completed",
            "conclusion": "skipped" if index == 1 else "success",
        }
        for index, name in enumerate(
            (
                "Validate benchmark and cumulative lifecycle contracts",
                "Execute DR24 and ALeRCE source-backed evidence",
                "Verify immutable historical ALeRCE reference (alerce_reference_frozen_20200609)",
                "Source provenance acquisition and scientific gate readiness",
            ),
            start=1,
        )
    ]
    artifacts = []

    with pytest.raises(ValueError, match="source-backed job"):
        validate_scientific_validation_run(run, jobs, artifacts, expected)


def test_preview6_scientific_validation_run_requires_all_retained_artifacts() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_scientific_validation_run,
    )

    expected = "a" * 40
    run = {
        "id": 123,
        "name": "Scientific Validation",
        "path": ".github/workflows/scientific-validation.yml",
        "head_sha": expected,
        "head_branch": "main",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
    }
    jobs = [
        {
            "id": index,
            "name": name,
            "status": "completed",
            "conclusion": "success",
        }
        for index, name in enumerate(
            (
                "Validate benchmark and cumulative lifecycle contracts",
                "Execute DR24 and ALeRCE source-backed evidence",
                "Verify immutable historical ALeRCE reference",
                "Source provenance acquisition and scientific gate readiness",
            ),
            start=1,
        )
    ]
    artifacts = [
        {
            "id": 1,
            "name": "scientific-validation-external-source-evidence",
            "digest": "sha256:" + "1" * 64,
            "expired": False,
            "size_in_bytes": 1024,
        }
    ]

    with pytest.raises(ValueError, match="required source evidence artifact"):
        validate_scientific_validation_run(run, jobs, artifacts, expected)


def test_windows_preview_publication_requires_scientific_validation_run_id() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "windows-desktop-shell-spike.yml"
    ).read_text(encoding="utf-8")

    assert "scientific_validation_run_id:" in workflow
    assert "inputs.scientific_validation_run_id" in workflow
    assert "--scientific-validation-run-id" in workflow
    assert (
        "scientific_validation_run_id"
        in workflow.split(
            "Generate exact-commit runtime evidence manifest", maxsplit=1
        )[1]
    )


def test_package_release_downloads_only_artifacts_produced_by_scientific_workflow() -> (
    None
):
    workflow = RELEASE_WORKFLOW.read_text(encoding="utf-8")

    assert "scientific-validation-heavy" not in workflow
    assert "ztf_star_embed.acquisition.json" not in workflow
    assert "ztf_star_embed" not in workflow
    assert "scientific-validation-provenance" in workflow
    assert "source_probe.json" in workflow
    assert "scientific-validation-external-source-evidence" in workflow
    assert "frozen-reference-evidence-alerce_reference_frozen_20200609" in workflow


def test_preview6_runtime_manifest_rejects_incomplete_development_plan_wks() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        ASSET_FILES,
        RELEASE_PROFILE,
        REPOSITORY_FILES,
        REQUIRED_SCIENTIFIC_ARTIFACTS,
        REQUIRED_WORKFLOWS,
        build_runtime_evidence_manifest,
    )

    release_commit = "a" * 40
    supported_claims = (
        "WKS-01",
        "WKS-03",
        "WKS-04",
        "WKS-11",
        "WKS-12",
        "WKS-13",
        "WKS-15",
    )
    scope = {
        "release_scope": {
            "profile": RELEASE_PROFILE,
            "development_plan_wks": ["WKS-14"],
            "limitations": ["Model inference is not evaluated."],
        },
        "claims": {f"WKS-{index:02d}": {"status": "IN_SCOPE"} for index in range(1, 16)},
    }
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
        artifacts = (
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
        )
        workflow_runs[name] = {
            "run": run,
            "record": {
                "run_metadata_sha256": "d" * 64,
                "artifacts": artifacts,
            },
        }

    build_manifest = {
        "source_commit": release_commit,
        "release_scope_profile": RELEASE_PROFILE,
        "signature_status": "UNSIGNED_CHECKSUMMED",
        "dr24_live_smoke_status": "PASS",
    }
    for field, asset_key in (
        ("installer_sha256", "installer"),
        ("user_manual_sha256", "user_manual"),
        ("quick_start_sha256", "quick_start"),
        ("park_demonstrator_brief_sha256", "park_brief"),
        ("desktop_self_test_sha256", "self_test"),
        ("gui_smoke_test_build_sha256", "gui_smoke_build"),
        ("gui_smoke_test_installed_sha256", "gui_smoke_installed"),
        ("dependency_manifest_sha256", "dependencies"),
        ("dr24_live_smoke_report_sha256", "live_smoke"),
    ):
        build_manifest[field] = release_assets[ASSET_FILES[asset_key]]

    live_smoke = {
        "status": "PASS",
        "code_revision": release_commit,
        "classification_status": "NOT_EVALUATED",
        "feature_output_sha256": ["f" * 64],
        "feature_order_sha256": ["e" * 64],
    }
    scientific_validation_run = {
        "run_id": 321,
        "workflow_path": ".github/workflows/scientific-validation.yml",
        "head_sha": release_commit,
        "head_branch": "main",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
        "jobs": [
            {
                "id": index,
                "name": name,
                "status": "completed",
                "conclusion": "success",
            }
            for index, name in enumerate(
                (
                    "Validate benchmark and cumulative lifecycle contracts",
                    "Execute DR24 and ALeRCE source-backed evidence",
                    "Verify immutable historical ALeRCE reference (alerce_reference_frozen_20200609)",
                    "Source provenance acquisition and scientific gate readiness",
                ),
                start=1,
            )
        ],
        "artifacts": [
            {
                "id": index,
                "name": name,
                "digest": "sha256:" + str(index) * 64,
                "expired": False,
                "size_in_bytes": 1024,
            }
            for index, name in enumerate(REQUIRED_SCIENTIFIC_ARTIFACTS, start=1)
        ],
    }
    current_run = {
        "id": 999,
        "name": "Windows Desktop Preview Build",
        "head_sha": release_commit,
        "head_branch": "main",
        "event": "workflow_dispatch",
    }

    assert "WKS-14" in scope["release_scope"]["development_plan_wks"]
    assert scope["claims"]["WKS-14"]["status"] == "IN_SCOPE"

    with pytest.raises(
        ValueError,
        match="WKS-02 is in scope but has no runtime evidence adapter",
    ):
        build_runtime_evidence_manifest(
            scope_manifest=scope,
            release_commit=release_commit,
            current_run=current_run,
            workflow_runs=workflow_runs,
            release_assets=release_assets,
            repository_files=repository_files,
            build_manifest=build_manifest,
            live_smoke_report=live_smoke,
            scientific_validation_run=scientific_validation_run,
        )


def test_preview6_scientific_validation_run_rejects_heavy_branch_push() -> None:
    from ztf_classifier.validation.preview6_release_evidence import (
        validate_scientific_validation_run,
    )

    expected = "a" * 40
    run = {
        "id": 123,
        "name": "Scientific Validation",
        "path": ".github/workflows/scientific-validation.yml",
        "head_sha": expected,
        "head_branch": "ci/heavy/scientific-validation/recheck-main-20261218",
        "event": "push",
        "status": "completed",
        "conclusion": "success",
    }

    with pytest.raises(ValueError, match="main-branch dispatch"):
        validate_scientific_validation_run(run, [], [], expected)
