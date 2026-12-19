"""Build exact-commit runtime evidence for the Preview 6 release."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# The committed scope manifest declares all 15 worksheet claims.
# This runtime builder currently has evidence adapters for only a subset.
# It must fail closed until every in-scope WKS claim has an evidence adapter.
RELEASE_PROFILE = "FULL_WORKSHEET_DEMONSTRATOR"
REQUIRED_WORKFLOWS = (
    "CI",
    "CodeQL",
    "Product Scope Audit",
    "DR24 Batch Workbench UI Contract",
)
ASSET_FILES = {
    "installer": "ZTFClassifier-0.1.0-preview.6-Setup.exe",
    "user_manual": "User_Manual.pdf",
    "quick_start": "Quick_Start.pdf",
    "park_brief": "Park_Demonstrator_Brief.md",
    "live_smoke": "dr24-live-smoke.json",
    "build_manifest": "desktop-build-manifest.json",
    "self_test": "desktop-self-test.json",
    "gui_smoke_build": "desktop-gui-smoke-test-build.json",
    "gui_smoke_installed": "desktop-gui-smoke-test-installed.json",
    "dependencies": "desktop-windows-dependencies.txt",
    "checksums": "SHA256SUMS.txt",
}
REPOSITORY_FILES = {
    "scope_manifest": "docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json",
    "scope_decision": "docs/acceptance/PREVIEW6_RELEASE_SCOPE_DECISION_2026-12-01.md",
    "acceptance_matrix": "docs/acceptance/PREVIEW6_WORKSHEET_ACCEPTANCE_EVIDENCE_MATRIX_2026-11-28.md",
    "release_notes": ".github/release-notes/desktop-v0.1.0-preview.6.md",
    "readme": "README.md",
    "feature_ui": "src/ztf_classifier/web/static/app.js",
    "api": "src/ztf_classifier/api/app.py",
    "live_smoke_test": "tests/integration/test_dr24_api_live_smoke.py",
    "ui_contract_test": "tests/integration/test_dr24_batch_workbench_ui.py",
    "user_manual_source": "docs/desktop/User_Manual.md",
    "quick_start_source": "docs/desktop/Quick_Start.md",
    "park_brief_source": "docs/acceptance/PREVIEW6_PARK_DEMONSTRATOR_BRIEF.md",
    "dependency_lock": "requirements-windows-desktop.lock",
}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_json(value: Any) -> str:
    encoded = json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return sha256_bytes(encoded)


def select_successful_run(
    runs: list[dict[str, Any]],
    workflow_name: str,
    expected_commit: str,
) -> dict[str, Any]:
    """Select a successful push run on main for the exact release commit."""
    candidates = [
        run
        for run in runs
        if run.get("name") == workflow_name
        and run.get("head_sha") == expected_commit
        and run.get("head_branch") == "main"
        and run.get("event") == "push"
        and run.get("status") == "completed"
        and run.get("conclusion") == "success"
    ]
    if not candidates:
        raise ValueError(
            f"no successful {workflow_name!r} push run exists for {expected_commit}"
        )
    return max(candidates, key=lambda item: item.get("created_at", ""))


def verify_successful_jobs(
    jobs: list[dict[str, Any]], workflow_name: str
) -> list[dict[str, Any]]:
    if not jobs:
        raise ValueError(f"{workflow_name} has no recorded jobs")
    summaries = []
    for job in jobs:
        summary = {
            "id": job.get("id"),
            "name": job.get("name"),
            "status": job.get("status"),
            "conclusion": job.get("conclusion"),
        }
        summaries.append(summary)
        if job.get("status") != "completed" or job.get("conclusion") != "success":
            raise ValueError(
                f"{workflow_name} job {job.get('name')!r} is not PASS "
                f"(status={job.get('status')!r}, "
                f"conclusion={job.get('conclusion')!r})"
            )
    return summaries


REQUIRED_SCIENTIFIC_JOBS = (
    "Validate benchmark and cumulative lifecycle contracts",
    "Execute DR24 and ALeRCE source-backed evidence",
    "Verify immutable historical ALeRCE reference",
    "Source provenance acquisition and scientific gate readiness",
)
REQUIRED_SCIENTIFIC_ARTIFACTS = (
    "scientific-validation-external-source-evidence",
    "frozen-reference-evidence-alerce_reference_frozen_20200609",
    "scientific-validation-provenance",
)


def validate_scientific_validation_run(
    run: dict[str, Any],
    jobs: list[dict[str, Any]],
    artifacts: list[dict[str, Any]],
    expected_commit: str,
) -> dict[str, Any]:
    """Validate the exact source-backed Scientific Validation run for a release."""
    expected = {
        "name": "Scientific Validation",
        "path": ".github/workflows/scientific-validation.yml",
        "head_sha": expected_commit,
        "head_branch": "main",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
    }
    mismatches = {
        key: (run.get(key), value)
        for key, value in expected.items()
        if run.get(key) != value
    }
    if mismatches:
        raise ValueError(
            "Scientific Validation run does not match the exact release commit "
            f"and required main-branch dispatch: {mismatches}"
        )
    if not isinstance(run.get("id"), int):
        raise TypeError("Scientific Validation run ID must be numeric")

    jobs_by_name = {job.get("name", ""): job for job in jobs}
    verified_jobs = []
    for required_name in REQUIRED_SCIENTIFIC_JOBS:
        matched = next(
            (
                job
                for name, job in jobs_by_name.items()
                if name == required_name or name.startswith(required_name + " (")
            ),
            None,
        )
        if matched is None:
            raise ValueError(f"required source-backed job is missing: {required_name}")
        if (
            matched.get("status") != "completed"
            or matched.get("conclusion") != "success"
        ):
            raise ValueError(
                f"source-backed job {matched.get('name')!r} did not PASS "
                f"(status={matched.get('status')!r}, "
                f"conclusion={matched.get('conclusion')!r})"
            )
        verified_jobs.append(
            {
                "id": matched.get("id"),
                "name": matched.get("name"),
                "status": matched.get("status"),
                "conclusion": matched.get("conclusion"),
            }
        )

    artifacts_by_name = {artifact.get("name"): artifact for artifact in artifacts}
    verified_artifacts = []
    for required_name in REQUIRED_SCIENTIFIC_ARTIFACTS:
        artifact = artifacts_by_name.get(required_name)
        if artifact is None:
            raise ValueError(
                f"required source evidence artifact is missing: {required_name}"
            )
        digest = artifact.get("digest")
        if (
            not isinstance(artifact.get("id"), int)
            or artifact.get("expired") is not False
            or not isinstance(artifact.get("size_in_bytes"), int)
            or artifact["size_in_bytes"] <= 0
            or not isinstance(digest, str)
            or len(digest) != 71
            or not digest.startswith("sha256:")
            or any(character not in "0123456789abcdef" for character in digest[7:])
        ):
            raise ValueError(
                f"required source evidence artifact is expired, empty, or unhashed: "
                f"{required_name}"
            )
        verified_artifacts.append(
            {
                "id": artifact.get("id"),
                "name": required_name,
                "size_in_bytes": artifact["size_in_bytes"],
                "digest": digest,
                "expired": False,
            }
        )

    return {
        "run_id": run["id"],
        "name": run["name"],
        "workflow_path": run["path"],
        "html_url": run.get("html_url"),
        "head_sha": run["head_sha"],
        "head_branch": run["head_branch"],
        "event": run["event"],
        "status": run["status"],
        "conclusion": run["conclusion"],
        "run_metadata_sha256": sha256_json(run),
        "jobs": verified_jobs,
        "artifacts": verified_artifacts,
    }


def _collect_scientific_validation_evidence(
    repository: str,
    validation_run_id: str,
    expected_commit: str,
) -> dict[str, Any]:
    if not validation_run_id.isdigit():
        raise ValueError("scientific_validation_run_id must be numeric")
    run = _gh_api(f"repos/{repository}/actions/runs/{validation_run_id}")
    jobs_payload = _gh_api(
        f"repos/{repository}/actions/runs/{validation_run_id}/jobs?per_page=100"
    )
    artifacts_payload = _gh_api(
        f"repos/{repository}/actions/runs/{validation_run_id}/artifacts?per_page=100"
    )
    return validate_scientific_validation_run(
        run,
        jobs_payload.get("jobs", []),
        artifacts_payload.get("artifacts", []),
        expected_commit,
    )


def verify_checksum_file(assets_dir: Path) -> dict[str, str]:
    checksum_path = assets_dir / "SHA256SUMS.txt"
    if not checksum_path.is_file():
        raise FileNotFoundError("SHA256SUMS.txt is missing from release assets")
    verified: dict[str, str] = {}
    for line_number, line in enumerate(
        checksum_path.read_text(encoding="ascii").splitlines(), start=1
    ):
        if not line.strip():
            continue
        parts = line.split(maxsplit=1)
        if len(parts) != 2:
            raise ValueError(f"invalid SHA256SUMS.txt line {line_number}")
        expected, filename = parts
        filename = filename.lstrip("*").strip()
        if len(expected) != 64 or any(
            character not in "0123456789abcdef" for character in expected
        ):
            raise ValueError(f"invalid SHA-256 on line {line_number}")
        target = assets_dir / filename
        if not target.is_file():
            raise FileNotFoundError(f"checksum target is missing: {filename}")
        actual = sha256_file(target)
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {filename}")
        verified[filename] = actual
    return verified


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise TypeError(f"{path.name} must contain a JSON object")
    return value


def _walk_values(value: Any, key: str) -> list[Any]:
    found: list[Any] = []
    if isinstance(value, dict):
        for current_key, child in value.items():
            if current_key == key:
                found.append(child)
            found.extend(_walk_values(child, key))
    elif isinstance(value, list):
        for child in value:
            found.extend(_walk_values(child, key))
    return found


def _gh_api(endpoint: str) -> Any:
    completed = subprocess.run(
        ["gh", "api", endpoint],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def _workflow_record(
    run: dict[str, Any],
    jobs: list[dict[str, Any]],
    artifacts: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "run_id": run["id"],
        "name": run["name"],
        "html_url": run.get("html_url"),
        "head_sha": run["head_sha"],
        "head_branch": run.get("head_branch"),
        "event": run.get("event"),
        "status": run.get("status"),
        "conclusion": run.get("conclusion"),
        "run_metadata_sha256": sha256_json(run),
        "jobs": jobs,
        "artifacts": [
            {
                "id": artifact.get("id"),
                "name": artifact.get("name"),
                "size_in_bytes": artifact.get("size_in_bytes"),
                "digest": artifact.get("digest"),
                "expired": artifact.get("expired"),
            }
            for artifact in artifacts
        ],
    }


def validate_runtime_claims(
    scope_claims: dict[str, Any],
    runtime_claims: dict[str, Any],
    expected_commit: str,
) -> None:
    """Fail closed unless every in-scope worksheet claim has accepted evidence."""
    for claim_id, scope_claim in scope_claims.items():
        if scope_claim.get("status") != "IN_SCOPE":
            raise ValueError(
                f"{claim_id} is not IN_SCOPE in the committed scope manifest"
            )
        if claim_id not in runtime_claims:
            raise ValueError(
                f"{claim_id} is in scope but has no runtime evidence adapter"
            )

    unexpected_claims = sorted(set(runtime_claims) - set(scope_claims))
    if unexpected_claims:
        raise ValueError(
            "runtime evidence contains claims outside the committed scope: "
            + ", ".join(unexpected_claims)
        )

    for claim_id, claim in runtime_claims.items():
        if claim.get("status") != "PASS":
            raise ValueError(
                f"{claim_id} runtime evidence status is "
                f"{claim.get('status')!r}; PASS is required"
            )
        evidence = claim.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"{claim_id} has no accepted runtime evidence records")
        for index, record in enumerate(evidence):
            if not isinstance(record, dict):
                raise TypeError(f"{claim_id}.evidence[{index}] must be an object")
            reference = record.get("reference")
            digest = record.get("sha256")
            source_revision = record.get("source_revision")
            if not isinstance(reference, str) or not reference.strip():
                raise ValueError(
                    f"{claim_id}.evidence[{index}].reference must be non-empty"
                )
            if (
                not isinstance(digest, str)
                or len(digest) != 64
                or any(character not in "0123456789abcdef" for character in digest)
            ):
                raise ValueError(
                    f"{claim_id}.evidence[{index}].sha256 must be a lowercase SHA-256"
                )
            if source_revision != expected_commit:
                raise ValueError(
                    f"{claim_id}.evidence[{index}] is not bound to the release commit"
                )


def build_runtime_evidence_manifest(
    *,
    scope_manifest: dict[str, Any],
    release_commit: str,
    current_run: dict[str, Any],
    workflow_runs: dict[str, dict[str, Any]],
    release_assets: dict[str, str],
    repository_files: dict[str, str],
    build_manifest: dict[str, Any],
    live_smoke_report: dict[str, Any],
    scientific_validation_run: dict[str, Any],
) -> dict[str, Any]:
    scope = scope_manifest["release_scope"]
    if (
        scientific_validation_run.get("workflow_path")
        != ".github/workflows/scientific-validation.yml"
        or scientific_validation_run.get("head_sha") != release_commit
        or scientific_validation_run.get("head_branch") != "main"
        or scientific_validation_run.get("event") != "workflow_dispatch"
        or scientific_validation_run.get("status") != "completed"
        or scientific_validation_run.get("conclusion") != "success"
        or not scientific_validation_run.get("run_id")
        or any(
            job.get("status") != "completed" or job.get("conclusion") != "success"
            for job in scientific_validation_run.get("jobs", [])
        )
        or any(
            not any(
                job.get("name") == required_name
                or job.get("name", "").startswith(required_name + " (")
                for job in scientific_validation_run.get("jobs", [])
            )
            for required_name in REQUIRED_SCIENTIFIC_JOBS
        )
        or {
            artifact.get("name")
            for artifact in scientific_validation_run.get("artifacts", [])
        }
        != set(REQUIRED_SCIENTIFIC_ARTIFACTS)
        or any(
            not isinstance(artifact.get("id"), int)
            or artifact.get("expired") is not False
            or not isinstance(artifact.get("size_in_bytes"), int)
            or artifact.get("size_in_bytes") <= 0
            or not isinstance(artifact.get("digest"), str)
            or len(artifact["digest"]) != 71
            or not artifact["digest"].startswith("sha256:")
            or any(
                character not in "0123456789abcdef"
                for character in artifact["digest"][7:]
            )
            for artifact in scientific_validation_run.get("artifacts", [])
        )
    ):
        raise ValueError(
            "source-backed Scientific Validation evidence is not bound to "
            "the exact release commit"
        )
    if scope.get("profile") != RELEASE_PROFILE:
        raise ValueError("unexpected Preview 6 release profile")
    if build_manifest.get("source_commit") != release_commit:
        raise ValueError("Windows build manifest commit does not match release commit")
    if build_manifest.get("release_scope_profile") != RELEASE_PROFILE:
        raise ValueError("Windows build manifest has the wrong release profile")
    if build_manifest.get("signature_status") != "UNSIGNED_CHECKSUMMED":
        raise ValueError("unexpected Windows installer signature status")
    if build_manifest.get("dr24_live_smoke_status") != "PASS":
        raise ValueError("Windows build did not complete the live DR24 smoke")
    if live_smoke_report.get("status") != "PASS":
        raise ValueError("live DR24 smoke report did not PASS")
    if live_smoke_report.get("code_revision") != release_commit:
        raise ValueError("live DR24 smoke report commit does not match release commit")

    build_hash_fields = {
        "installer_sha256": ASSET_FILES["installer"],
        "user_manual_sha256": ASSET_FILES["user_manual"],
        "quick_start_sha256": ASSET_FILES["quick_start"],
        "park_demonstrator_brief_sha256": ASSET_FILES["park_brief"],
        "desktop_self_test_sha256": ASSET_FILES["self_test"],
        "gui_smoke_test_build_sha256": ASSET_FILES["gui_smoke_build"],
        "gui_smoke_test_installed_sha256": ASSET_FILES["gui_smoke_installed"],
        "dependency_manifest_sha256": ASSET_FILES["dependencies"],
        "dr24_live_smoke_report_sha256": ASSET_FILES["live_smoke"],
    }
    for field_name, filename in build_hash_fields.items():
        if build_manifest.get(field_name) != release_assets.get(filename):
            raise ValueError(f"build manifest hash mismatch for {filename}")

    classification_statuses = _walk_values(live_smoke_report, "classification_status")
    if not classification_statuses or any(
        status != "NOT_EVALUATED" for status in classification_statuses
    ):
        raise ValueError("Preview 6 live smoke must explicitly report NOT_EVALUATED")

    required_workflows = set(REQUIRED_WORKFLOWS)
    if set(workflow_runs) != required_workflows:
        raise ValueError("runtime evidence is missing one or more required workflows")

    for workflow_name, record in workflow_runs.items():
        run = record["run"]
        if (
            run.get("head_sha") != release_commit
            or run.get("head_branch") != "main"
            or run.get("event") != "push"
            or run.get("status") != "completed"
            or run.get("conclusion") != "success"
        ):
            raise ValueError(
                f"{workflow_name} does not have a successful exact-commit main run"
            )

    required_assets = set(ASSET_FILES.values()) - {ASSET_FILES["checksums"]}
    if not required_assets.issubset(release_assets):
        missing = sorted(required_assets - set(release_assets))
        raise ValueError(f"release assets are missing: {', '.join(missing)}")

    if any(
        "star_embed" in name.lower() or name.lower().endswith(".parquet")
        for name in release_assets
    ):
        raise ValueError("StarEmbed or Parquet data must not be included in Preview 6")

    def asset_record(filename: str) -> dict[str, str]:
        return {
            "reference": f"release-assets/{filename}",
            "sha256": release_assets[filename],
            "source_revision": release_commit,
        }

    def repo_record(key: str) -> dict[str, str]:
        return {
            "reference": REPOSITORY_FILES[key],
            "sha256": repository_files[key],
            "source_revision": release_commit,
        }

    def workflow_record(name: str) -> dict[str, Any]:
        return {
            "reference": workflow_runs[name]["run"]["html_url"],
            "sha256": workflow_runs[name]["record"]["run_metadata_sha256"],
            "source_revision": release_commit,
            "run_id": workflow_runs[name]["run"]["id"],
        }

    ui_artifacts = workflow_runs["DR24 Batch Workbench UI Contract"]["record"][
        "artifacts"
    ]
    ui_artifact = next(
        (
            artifact
            for artifact in ui_artifacts
            if not artifact.get("expired") and artifact.get("digest")
        ),
        None,
    )
    if ui_artifact is None:
        raise ValueError("DR24 UI Contract run has no hashed evidence artifact")

    def ui_artifact_record() -> dict[str, Any]:
        return {
            "reference": ui_artifact["name"],
            "sha256": ui_artifact["digest"].removeprefix("sha256:"),
            "source_revision": release_commit,
            "run_id": workflow_runs["DR24 Batch Workbench UI Contract"]["run"]["id"],
            "artifact_id": ui_artifact["id"],
        }

    claims = {
        "WKS-01": {
            "status": "PARTIAL",
            "evidence": [
                asset_record(ASSET_FILES["live_smoke"]),
                asset_record(ASSET_FILES["build_manifest"]),
            ],
        },
        "WKS-03": {
            "status": "PARTIAL",
            "evidence": [
                asset_record(ASSET_FILES["live_smoke"]),
                asset_record(ASSET_FILES["self_test"]),
            ],
        },
        "WKS-04": {
            "status": "PARTIAL",
            "evidence": [
                asset_record(ASSET_FILES["live_smoke"]),
            ],
            "feature_output_sha256": _walk_values(
                live_smoke_report, "feature_output_sha256"
            ),
            "feature_order_sha256": _walk_values(
                live_smoke_report, "feature_order_sha256"
            ),
        },
        "WKS-11": {
            "status": "PARTIAL",
            "evidence": [
                asset_record(ASSET_FILES["installer"]),
                asset_record(ASSET_FILES["build_manifest"]),
                asset_record(ASSET_FILES["self_test"]),
                asset_record(ASSET_FILES["gui_smoke_installed"]),
            ],
        },
        "WKS-12": {
            "status": "PARTIAL",
            "evidence": [asset_record(ASSET_FILES["live_smoke"])],
        },
        "WKS-13": {
            "status": "PARTIAL",
            "evidence": [
                workflow_record("DR24 Batch Workbench UI Contract"),
                ui_artifact_record(),
                asset_record(ASSET_FILES["park_brief"]),
            ],
        },
        "WKS-15": {
            "status": "PARTIAL",
            "evidence": [
                asset_record(ASSET_FILES["user_manual"]),
                asset_record(ASSET_FILES["quick_start"]),
                asset_record(ASSET_FILES["park_brief"]),
                repo_record("release_notes"),
            ],
        },
    }

    validate_runtime_claims(
        scope_manifest["claims"],
        claims,
        release_commit,
    )

    return {
        "schema_version": "preview6-runtime-evidence-v1",
        "release_commit": release_commit,
        "source_revision": release_commit,
        "release_profile": RELEASE_PROFILE,
        "created_utc": datetime.now(UTC).isoformat(),
        "current_windows_workflow_run": {
            "run_id": current_run["id"],
            "name": current_run["name"],
            "head_sha": current_run["head_sha"],
            "head_branch": current_run.get("head_branch"),
            "event": current_run.get("event"),
            "run_metadata_sha256": sha256_json(current_run),
        },
        "scope_manifest_sha256": repository_files["scope_manifest"],
        "scope_decision_sha256": repository_files["scope_decision"],
        "release_notes_sha256": repository_files["release_notes"],
        "release_assets": release_assets,
        "workflow_runs": {
            name: record["record"] for name, record in workflow_runs.items()
        },
        "source_backed_scientific_validation": scientific_validation_run,
        "development_plan_wks": scope.get("development_plan_wks", []),
        "claims": claims,
        "scientific_status": {
            "classification_status": "NOT_EVALUATED",
            "model_inference": "NOT_PERFORMED",
            "scientific_model_validation": "NOT_CLAIMED",
            "star_embed_data_included": False,
        },
        "limitations": scope.get("limitations", []),
    }


def _collect_workflow_evidence(
    repository: str,
    release_commit: str,
) -> dict[str, dict[str, Any]]:
    all_runs = _gh_api(
        f"repos/{repository}/actions/runs?head_sha={release_commit}&per_page=100"
    ).get("workflow_runs", [])
    result = {}
    for workflow_name in REQUIRED_WORKFLOWS:
        run = select_successful_run(all_runs, workflow_name, release_commit)
        jobs_payload = _gh_api(
            f"repos/{repository}/actions/runs/{run['id']}/jobs?per_page=100"
        )
        jobs = verify_successful_jobs(jobs_payload.get("jobs", []), workflow_name)
        artifacts_payload = _gh_api(
            f"repos/{repository}/actions/runs/{run['id']}/artifacts?per_page=100"
        )
        artifacts = artifacts_payload.get("artifacts", [])
        result[workflow_name] = {
            "run": run,
            "record": _workflow_record(run, jobs, artifacts),
        }
    ui_artifacts = result["DR24 Batch Workbench UI Contract"]["record"]["artifacts"]
    if not any(not artifact.get("expired") for artifact in ui_artifacts):
        raise ValueError("DR24 UI Contract run has no retained evidence artifact")
    return result


def build_from_environment(
    repo_root: Path,
    assets_dir: Path,
    output_path: Path,
    expected_commit: str,
    run_id: str,
    repository: str,
    scientific_validation_run_id: str,
) -> dict[str, Any]:
    if not expected_commit or len(expected_commit) != 40:
        raise ValueError("GITHUB_SHA must be a full Git commit SHA")
    if not run_id or not repository:
        raise ValueError("GITHUB_RUN_ID and GITHUB_REPOSITORY are required")

    current_run = _gh_api(f"repos/{repository}/actions/runs/{run_id}")
    if (
        current_run.get("head_sha") != expected_commit
        or current_run.get("head_branch") != "main"
        or current_run.get("event") != "workflow_dispatch"
    ):
        raise ValueError(
            "current Windows publish workflow is not bound to main release commit"
        )

    scope_path = repo_root / REPOSITORY_FILES["scope_manifest"]
    scope_manifest = _load_json(scope_path)
    release_scope = scope_manifest.get("release_scope", {})
    if release_scope.get("profile") != RELEASE_PROFILE:
        raise ValueError("committed scope manifest has the wrong release profile")

    build_manifest = _load_json(assets_dir / ASSET_FILES["build_manifest"])
    live_smoke = _load_json(assets_dir / ASSET_FILES["live_smoke"])
    self_test = _load_json(assets_dir / ASSET_FILES["self_test"])
    gui_build = _load_json(assets_dir / ASSET_FILES["gui_smoke_build"])
    gui_installed = _load_json(assets_dir / ASSET_FILES["gui_smoke_installed"])
    for name, report in (
        ("desktop self-test", self_test),
        ("build GUI smoke", gui_build),
        ("installed GUI smoke", gui_installed),
    ):
        if report.get("status") != "PASS":
            raise ValueError(f"{name} report did not PASS")

    verified_checksums = verify_checksum_file(assets_dir)
    release_assets = {
        filename: sha256_file(assets_dir / filename)
        for filename in ASSET_FILES.values()
        if filename != "checksums"
    }
    if any(
        verified_checksums.get(filename) != digest
        for filename, digest in release_assets.items()
    ):
        raise ValueError("release asset hashes do not match SHA256SUMS.txt")

    repository_files = {
        key: sha256_file(repo_root / relative_path)
        for key, relative_path in REPOSITORY_FILES.items()
    }
    if (
        build_manifest.get("dependency_lock_sha256")
        != repository_files["dependency_lock"]
    ):
        raise ValueError("dependency lock hash does not match repository source")
    workflow_runs = _collect_workflow_evidence(repository, expected_commit)
    scientific_validation_run = _collect_scientific_validation_evidence(
        repository, scientific_validation_run_id, expected_commit
    )
    manifest = build_runtime_evidence_manifest(
        scope_manifest=scope_manifest,
        release_commit=expected_commit,
        current_run=current_run,
        workflow_runs=workflow_runs,
        release_assets=release_assets,
        repository_files=repository_files,
        build_manifest=build_manifest,
        live_smoke_report=live_smoke,
        scientific_validation_run=scientific_validation_run,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    output_hash = sha256_file(output_path)
    checksum_path = assets_dir / ASSET_FILES["checksums"]
    with checksum_path.open("a", encoding="ascii") as stream:
        stream.write(f"{output_hash}  {output_path.name}\n")
    return manifest


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--assets-dir", type=Path, required=True)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("release-assets/preview6-runtime-evidence-manifest.json"),
    )
    parser.add_argument("--expected-commit", default=os.environ.get("GITHUB_SHA"))
    parser.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID"))
    parser.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY"))
    parser.add_argument("--scientific-validation-run-id", required=True)
    args = parser.parse_args()

    try:
        manifest = build_from_environment(
            args.repo_root,
            args.assets_dir,
            args.output,
            args.expected_commit or "",
            args.run_id or "",
            args.repository or "",
            args.scientific_validation_run_id,
        )
    except (
        OSError,
        ValueError,
        subprocess.CalledProcessError,
        json.JSONDecodeError,
    ) as exc:
        raise SystemExit(f"Preview 6 runtime evidence blocked: {exc}") from exc

    print(
        "Preview 6 runtime evidence: PASS "
        f"({len(manifest['claims'])} release claims; "
        f"{len(manifest['development_plan_wks'])} development-plan items)"
    )
    print(f"Runtime manifest: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
