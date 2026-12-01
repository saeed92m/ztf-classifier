"""Regression tests for the product/release evidence boundary."""

from pathlib import Path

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
                "status": "PASS",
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


def test_preview6_scope_manifest_accepts_explicit_development_plan(tmp_path: Path) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert errors == []


def test_preview6_scope_manifest_rejects_unverified_release_claim(tmp_path: Path) -> None:
    from ztf_classifier.validation.preview6_acceptance_manifest import (
        validate_manifest,
    )

    payload = _valid_preview6_scope_manifest(tmp_path / "scope.md")
    payload["claims"]["WKS-04"]["status"] = "PARTIAL"
    errors = validate_manifest(payload, "a" * 40, tmp_path)

    assert any("WKS-04 is a release claim and must be PASS" in error for error in errors)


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

    assert any("expected_commit must be a full lowercase 40-character Git SHA" in error for error in errors)
