"""Build exact-commit runtime evidence for the Preview 6 release."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .preview6_acceptance_manifest import EXPECTED_CLAIMS, validate_manifest

# The committed scope includes WKS-01..WKS-15. Runtime evidence adapters for all
# claims are not implemented yet; require_full_worksheet_claims blocks publication
# until every worksheet claim has a real, exact-commit evidence adapter.
RELEASE_PROFILE = "FULL_WORKSHEET_DEMONSTRATOR"
REQUIRED_WORKFLOWS = (
    "CI",
    "CodeQL",
    "Product Scope Audit",
    "Scientific Validation",
)
CURRENT_WINDOWS_REQUIRED_JOBS = (
    "Windows runtime, installer and install/uninstall smoke",
)
REQUIRED_JOBS = {
    "CI": (
        "Format Check",
        "Lint",
        "Cumulative Lifecycle Gate",
        "Test Suite",
        "Runtime Smoke Tests",
        "Build & Verify Package",
        "Dependency Audit",
        "CI Gate",
    ),
    "CodeQL": ("CodeQL Python",),
    "Product Scope Audit": ("P1-P6 Product Scope Audit",),
    "Scientific Validation": (
        "Validate benchmark and cumulative lifecycle contracts",
        "Source provenance acquisition and scientific gate readiness",
        "Execute DR24 and ALeRCE source-backed evidence",
        "Verify immutable historical ALeRCE reference",
    ),
}
ASSET_FILES = {
    "installer": "ZTFClassifier-0.1.0-preview.6-Setup.exe",
    "user_manual": "User_Manual.pdf",
    "quick_start": "Quick_Start.pdf",
    "park_brief": "Park_Demonstrator_Brief.md",
    "end_to_end_acceptance_script": "Park_End_to_End_Acceptance_Script.md",
    "target_windows_acceptance_report": "target-windows-clean-install-report.json",
    "gui_demo_recording": "park-demo-recording.mp4",
    "live_smoke": "dr24-live-smoke.json",
    "build_manifest": "desktop-build-manifest.json",
    "self_test": "desktop-self-test.json",
    "gui_smoke_build": "desktop-gui-smoke-test-build.json",
    "gui_smoke_installed": "desktop-gui-smoke-test-installed.json",
    "dependencies": "desktop-windows-dependencies.txt",
    "dataset_manifest": "training-dataset-manifest.json",
    "dataset_audit": "training-dataset-audit-report.json",
    "identity_association": "dr24-identity-association-report.json",
    "wks02_evidence_validation": "wks02-evidence-validation-report.json",
    "api_contract_test": "api-contract-test-report.json",
    "batch_parity_test": "batch-gui-parity-report.json",
    "api_batch_log": "api-batch-provenance-log.json",
    "report_export_examples": "report-export-examples.zip",
    "model_bundle": "preview6-model-bundle.zip",
    "model_card": "Model_Card.md",
    "data_card": "Data_Card.md",
    "api_developer_guide": "API_Developer_Guide.md",
    "developer_guide": "Developer_Guide.md",
    "rights_licensing_record": "Rights_Licensing_Record.md",
    "commercialization_checklist": "Commercialization_Readiness_Checklist.md",
    "support_upgrade_instructions": "Support_Upgrade_Instructions.md",
    "model_comparison": "model-comparison-report.json",
    "calibration_report": "calibration-report.json",
    "abstention_report": "abstention-report.json",
    "anomaly_report": "anomaly-detection-report.json",
    "shap_report": "shap-explainability-report.json",
    "independent_evaluation": "independent-evaluation-report.json",
    "scientific_provenance": "scientific-provenance-manifest.json",
    "phase_schedule": "PREVIEW6_PHASE_SCHEDULE.md",
    "checksums": "SHA256SUMS.txt",
}
REPOSITORY_FILES = {
    "scope_manifest": "docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json",
    "scope_decision": "docs/acceptance/PREVIEW6_RELEASE_SCOPE_DECISION_2026-12-02.md",
    "acceptance_matrix": "docs/acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md",
    "release_notes": ".github/release-notes/desktop-v0.1.0-preview.6.md",
    "readme": "README.md",
    "feature_ui": "src/ztf_classifier/web/static/app.js",
    "api": "src/ztf_classifier/api/app.py",
    "live_smoke_test": "tests/integration/test_dr24_api_live_smoke.py",
    "ui_contract_test": "tests/integration/test_dr24_batch_workbench_ui.py",
    "user_manual_source": "docs/desktop/User_Manual.md",
    "quick_start_source": "docs/desktop/Quick_Start.md",
    "park_brief_source": "docs/acceptance/PREVIEW6_PARK_DEMONSTRATOR_BRIEF.md",
    "end_to_end_acceptance_script_source": "docs/acceptance/PREVIEW6_END_TO_END_ACCEPTANCE_SCRIPT.md",
    "phase_schedule_source": "docs/acceptance/PREVIEW6_SIX_MONTH_PHASE_SCHEDULE_2026-12-03.md",
    "api_developer_guide_source": "docs/developer/API_DEVELOPER_GUIDE.md",
    "developer_guide_source": "docs/developer/DEVELOPER_GUIDE.md",
    "model_card_source": "docs/models/MODEL_CARD.md",
    "data_card_source": "docs/data/DATA_CARD.md",
    "rights_licensing_record_source": "docs/acceptance/PREVIEW6_RIGHTS_LICENSING_RECORD.md",
    "commercialization_checklist_source": "docs/acceptance/PREVIEW6_COMMERCIALIZATION_CHECKLIST.md",
    "support_upgrade_source": "docs/acceptance/PREVIEW6_SUPPORT_UPGRADE_INSTRUCTIONS.md",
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


def validate_wks14_schedule(schedule_text: str) -> None:
    """Require an approved, dated and fully assigned six-month worksheet schedule."""
    required_sections = (
        "## 1. Schedule",
        "## 2. Month-by-month work",
        "## 3. Current evidence-based status",
        "## 4. Schedule controls and deviations",
        "## 6. Delivery responsibilities",
        "## 7. WKS-14 acceptance checklist",
        "## 8. Approval record",
    )
    errors = [
        f"missing section: {section}"
        for section in required_sections
        if section not in schedule_text
    ]

    phase_section = schedule_text.split("## 1. Schedule", 1)[-1].split(
        "## 2. Month-by-month work", 1
    )[0]
    if "2 months" not in phase_section or "1 month" not in phase_section:
        errors.append("phase durations do not match the six-month worksheet plan")

    month_section = schedule_text.split("## 2. Month-by-month work", 1)[-1].split(
        "## 3. Current evidence-based status", 1
    )[0]
    for month in range(1, 7):
        if f"| {month} |" not in month_section:
            errors.append(f"month {month} is missing from the delivery schedule")

    def field_value(label: str) -> str | None:
        prefix = f"- {label}:"
        for line in schedule_text.splitlines():
            if line.startswith(prefix):
                return line.split(":", 1)[1].strip().strip("*").strip()
        return None

    if field_value("Project owner approval") != "APPROVED":
        errors.append("project owner approval is not APPROVED")

    start_date = field_value("Calendar start date")
    try:
        if start_date is None:
            raise ValueError
        datetime.strptime(start_date, "%Y-%m-%d")
    except ValueError:
        errors.append("calendar start date must be a valid YYYY-MM-DD date")

    for label in ("Named delivery owners", "Actual milestone register"):
        value = field_value(label)
        if not value or value.upper() in {"PENDING", "TBD", "NOT RECORDED"}:
            errors.append(f"{label.lower()} is not recorded")

    for placeholder in ("Named person not recorded", "Appointment not evidenced"):
        if placeholder in schedule_text:
            errors.append(f"unassigned responsibility remains: {placeholder}")

    checklist_marker = "## 7. WKS-14 acceptance checklist"
    approval_marker = "## 8. Approval record"
    if checklist_marker in schedule_text and approval_marker in schedule_text:
        checklist = schedule_text.split(checklist_marker, 1)[1].split(
            approval_marker, 1
        )[0]
        if "- [ ]" in checklist:
            errors.append("WKS-14 acceptance checklist has unchecked items")

    if errors:
        raise ValueError("WKS-14 schedule is not accepted: " + "; ".join(errors))


def require_full_worksheet_claims(
    claims: dict[str, Any],
    *,
    release_commit: str | None = None,
) -> None:
    """Fail closed unless every worksheet claim has PASS, hashed exact-commit evidence."""
    expected = set(EXPECTED_CLAIMS)
    actual = set(claims)
    missing = sorted(expected - actual)
    unexpected = sorted(actual - expected)
    invalid = []
    for claim_id in sorted(expected & actual):
        record = claims[claim_id]
        evidence = record.get("evidence") if isinstance(record, dict) else None
        if (
            not isinstance(record, dict)
            or record.get("status") != "PASS"
            or not isinstance(evidence, list)
            or not evidence
            or any(
                not isinstance(item, dict)
                or not isinstance(item.get("reference"), str)
                or not item["reference"].strip()
                or not isinstance(item.get("sha256"), str)
                or len(item["sha256"]) != 64
                or any(
                    character not in "0123456789abcdef"
                    for character in item["sha256"].lower()
                )
                or not isinstance(item.get("source_revision"), str)
                or not item["source_revision"].strip()
                or (
                    release_commit is not None
                    and item.get("source_revision") != release_commit
                )
                for item in evidence
            )
        ):
            invalid.append(claim_id)
    if missing or unexpected or invalid:
        details = []
        if missing:
            details.append("missing evidence adapters: " + ", ".join(missing))
        if unexpected:
            details.append("unexpected claims: " + ", ".join(unexpected))
        if invalid:
            details.append("claims without PASS evidence: " + ", ".join(invalid))
        raise ValueError(
            "full worksheet runtime evidence is incomplete; " + "; ".join(details)
        )


def select_successful_run(
    runs: list[dict[str, Any]],
    workflow_name: str,
    expected_commit: str,
) -> dict[str, Any]:
    """Select a successful exact-commit main run, including explicit heavy dispatches."""
    candidates = [
        run
        for run in runs
        if run.get("name") == workflow_name
        and run.get("head_sha") == expected_commit
        and run.get("head_branch") == "main"
        and run.get("event") in {"push", "workflow_dispatch"}
        and run.get("status") == "completed"
        and run.get("conclusion") == "success"
    ]
    if not candidates:
        raise ValueError(
            f"no successful exact-commit main push/dispatch run exists for {workflow_name!r} at {expected_commit}"
        )
    return max(candidates, key=lambda item: item.get("created_at", ""))


def verify_successful_jobs(
    jobs: list[dict[str, Any]],
    workflow_name: str,
    required_job_names: tuple[str, ...],
) -> list[dict[str, Any]]:
    if not jobs:
        raise ValueError(f"{workflow_name} has no recorded jobs")
    by_name = {job.get("name"): job for job in jobs}
    missing = sorted(set(required_job_names) - set(by_name))
    if missing:
        raise ValueError(
            f"{workflow_name} is missing required jobs: {', '.join(missing)}"
        )
    summaries = []
    for job_name in required_job_names:
        job = by_name[job_name]
        summary = {
            "id": job.get("id"),
            "name": job.get("name"),
            "status": job.get("status"),
            "conclusion": job.get("conclusion"),
        }
        summaries.append(summary)
        if job.get("status") != "completed" or job.get("conclusion") != "success":
            raise ValueError(
                f"{workflow_name} job {job_name!r} is not PASS "
                f"(status={job.get('status')!r}, "
                f"conclusion={job.get('conclusion')!r})"
            )
    return summaries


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


def build_runtime_evidence_manifest(
    *,
    scope_manifest: dict[str, Any],
    release_commit: str,
    current_run: dict[str, Any],
    current_windows_jobs: list[dict[str, Any]],
    workflow_runs: dict[str, dict[str, Any]],
    release_assets: dict[str, str],
    repository_files: dict[str, str],
    phase_schedule_text: str,
    build_manifest: dict[str, Any],
    live_smoke_report: dict[str, Any],
) -> dict[str, Any]:
    scope = scope_manifest["release_scope"]
    validate_wks14_schedule(phase_schedule_text)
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
        "end_to_end_acceptance_script_sha256": ASSET_FILES[
            "end_to_end_acceptance_script"
        ],
        "target_windows_acceptance_report_sha256": ASSET_FILES[
            "target_windows_acceptance_report"
        ],
        "gui_demo_recording_sha256": ASSET_FILES["gui_demo_recording"],
        "desktop_self_test_sha256": ASSET_FILES["self_test"],
        "gui_smoke_test_build_sha256": ASSET_FILES["gui_smoke_build"],
        "gui_smoke_test_installed_sha256": ASSET_FILES["gui_smoke_installed"],
        "dependency_manifest_sha256": ASSET_FILES["dependencies"],
        "dr24_live_smoke_report_sha256": ASSET_FILES["live_smoke"],
        "training_dataset_manifest_sha256": ASSET_FILES["dataset_manifest"],
        "training_dataset_audit_report_sha256": ASSET_FILES["dataset_audit"],
        "dr24_identity_association_report_sha256": ASSET_FILES["identity_association"],
        "wks02_evidence_validation_report_sha256": ASSET_FILES[
            "wks02_evidence_validation"
        ],
        "api_contract_test_report_sha256": ASSET_FILES["api_contract_test"],
        "batch_gui_parity_report_sha256": ASSET_FILES["batch_parity_test"],
        "api_batch_provenance_log_sha256": ASSET_FILES["api_batch_log"],
        "report_export_examples_sha256": ASSET_FILES["report_export_examples"],
        "model_bundle_sha256": ASSET_FILES["model_bundle"],
        "model_card_sha256": ASSET_FILES["model_card"],
        "data_card_sha256": ASSET_FILES["data_card"],
        "api_developer_guide_sha256": ASSET_FILES["api_developer_guide"],
        "developer_guide_sha256": ASSET_FILES["developer_guide"],
        "rights_licensing_record_sha256": ASSET_FILES["rights_licensing_record"],
        "commercialization_checklist_sha256": ASSET_FILES[
            "commercialization_checklist"
        ],
        "support_upgrade_instructions_sha256": ASSET_FILES[
            "support_upgrade_instructions"
        ],
        "model_comparison_report_sha256": ASSET_FILES["model_comparison"],
        "calibration_report_sha256": ASSET_FILES["calibration_report"],
        "abstention_report_sha256": ASSET_FILES["abstention_report"],
        "anomaly_detection_report_sha256": ASSET_FILES["anomaly_report"],
        "shap_explainability_report_sha256": ASSET_FILES["shap_report"],
        "independent_evaluation_report_sha256": ASSET_FILES["independent_evaluation"],
        "scientific_provenance_manifest_sha256": ASSET_FILES["scientific_provenance"],
        "phase_schedule_sha256": ASSET_FILES["phase_schedule"],
    }
    for field_name, filename in build_hash_fields.items():
        if build_manifest.get(field_name) != release_assets.get(filename):
            raise ValueError(f"build manifest hash mismatch for {filename}")

    classification_statuses = _walk_values(live_smoke_report, "classification_status")
    if not classification_statuses or any(
        status != "PASS" for status in classification_statuses
    ):
        raise ValueError(
            "full Preview 6 live smoke requires classification_status PASS"
        )
    if live_smoke_report.get("model_inference_status") != "PASS":
        raise ValueError(
            "full Preview 6 live smoke requires model_inference_status PASS"
        )
    if live_smoke_report.get("scientific_model_validation_status") != "PASS":
        raise ValueError(
            "full Preview 6 live smoke requires scientific_model_validation_status PASS"
        )

    required_workflows = set(REQUIRED_WORKFLOWS)
    if set(workflow_runs) != required_workflows:
        raise ValueError("runtime evidence is missing one or more required workflows")

    for workflow_name, record in workflow_runs.items():
        run = record["run"]
        if (
            run.get("head_sha") != release_commit
            or run.get("head_branch") != "main"
            or run.get("event") not in {"push", "workflow_dispatch"}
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

    ui_artifacts = workflow_runs["CI"]["record"]["artifacts"]
    ui_artifact = next(
        (
            artifact
            for artifact in ui_artifacts
            if not artifact.get("expired")
            and artifact.get("name", "").startswith("ci-test-reports-")
            and artifact.get("digest")
        ),
        None,
    )
    if ui_artifact is None:
        raise ValueError("CI Test Suite run has no hashed test-report artifact")

    def ui_artifact_record() -> dict[str, Any]:
        return {
            "reference": ui_artifact["name"],
            "sha256": ui_artifact["digest"].removeprefix("sha256:"),
            "source_revision": release_commit,
            "run_id": workflow_runs["CI"]["run"]["id"],
            "artifact_id": ui_artifact["id"],
            "job_name": "Test Suite",
        }

    claims = {
        "WKS-01": {
            "status": "PASS",
            "evidence": [
                asset_record(ASSET_FILES["live_smoke"]),
                asset_record(ASSET_FILES["build_manifest"]),
            ],
        },
        "WKS-03": {
            "status": "PASS",
            "evidence": [
                asset_record(ASSET_FILES["live_smoke"]),
                asset_record(ASSET_FILES["self_test"]),
            ],
        },
        "WKS-04": {
            "status": "PASS",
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
            "status": "PASS",
            "evidence": [
                asset_record(ASSET_FILES["installer"]),
                asset_record(ASSET_FILES["build_manifest"]),
                asset_record(ASSET_FILES["self_test"]),
                asset_record(ASSET_FILES["gui_smoke_installed"]),
            ],
        },
        "WKS-12": {
            "status": "PASS",
            "evidence": [asset_record(ASSET_FILES["live_smoke"])],
        },
        "WKS-13": {
            "status": "PASS",
            "evidence": [
                workflow_record("CI"),
                ui_artifact_record(),
                asset_record(ASSET_FILES["park_brief"]),
            ],
        },
        "WKS-14": {
            "status": "PASS",
            "evidence": [
                repo_record("phase_schedule_source"),
                asset_record(ASSET_FILES["phase_schedule"]),
            ],
        },
        "WKS-15": {
            "status": "PASS",
            "evidence": [
                asset_record(ASSET_FILES["user_manual"]),
                asset_record(ASSET_FILES["quick_start"]),
                asset_record(ASSET_FILES["park_brief"]),
                repo_record("release_notes"),
            ],
        },
    }

    require_full_worksheet_claims(claims, release_commit=release_commit)
    development_plan: dict[str, Any] = {}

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
            "jobs": current_windows_jobs,
        },
        "scope_manifest_sha256": repository_files["scope_manifest"],
        "scope_decision_sha256": repository_files["scope_decision"],
        "release_notes_sha256": repository_files["release_notes"],
        "release_assets": release_assets,
        "workflow_runs": {
            name: record["record"] for name, record in workflow_runs.items()
        },
        "claims": claims,
        "development_plan": development_plan,
        "scientific_status": {
            "classification_status": "PASS",
            "model_inference": "PERFORMED",
            "scientific_model_validation": "PASS",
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
        jobs = verify_successful_jobs(
            jobs_payload.get("jobs", []),
            workflow_name,
            REQUIRED_JOBS[workflow_name],
        )
        artifacts_payload = _gh_api(
            f"repos/{repository}/actions/runs/{run['id']}/artifacts?per_page=100"
        )
        artifacts = artifacts_payload.get("artifacts", [])
        result[workflow_name] = {
            "run": run,
            "record": _workflow_record(run, jobs, artifacts),
        }
    ci_artifacts = result["CI"]["record"]["artifacts"]
    if not any(
        not artifact.get("expired")
        and artifact.get("name", "").startswith("ci-test-reports-")
        and artifact.get("digest")
        for artifact in ci_artifacts
    ):
        raise ValueError("CI run has no retained, hashed test-report artifact")
    return result


def build_from_environment(
    repo_root: Path,
    assets_dir: Path,
    output_path: Path,
    expected_commit: str,
    run_id: str,
    repository: str,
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

    current_jobs_payload = _gh_api(
        f"repos/{repository}/actions/runs/{run_id}/jobs?per_page=100"
    )
    current_windows_jobs = verify_successful_jobs(
        current_jobs_payload.get("jobs", []),
        "Windows Desktop Preview Build",
        CURRENT_WINDOWS_REQUIRED_JOBS,
    )

    scope_path = repo_root / REPOSITORY_FILES["scope_manifest"]
    scope_manifest = _load_json(scope_path)
    scope_errors = validate_manifest(scope_manifest, expected_commit, repo_root)
    if scope_errors:
        raise ValueError(
            "committed Preview 6 scope manifest is invalid: " + "; ".join(scope_errors)
        )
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
    manifest = build_runtime_evidence_manifest(
        scope_manifest=scope_manifest,
        release_commit=expected_commit,
        current_run=current_run,
        current_windows_jobs=current_windows_jobs,
        workflow_runs=workflow_runs,
        release_assets=release_assets,
        repository_files=repository_files,
        phase_schedule_text=(
            repo_root / REPOSITORY_FILES["phase_schedule_source"]
        ).read_text(encoding="utf-8"),
        build_manifest=build_manifest,
        live_smoke_report=live_smoke,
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
    args = parser.parse_args()

    try:
        manifest = build_from_environment(
            args.repo_root,
            args.assets_dir,
            args.output,
            args.expected_commit or "",
            args.run_id or "",
            args.repository or "",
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
        f"{len(manifest['development_plan'])} development-plan items)"
    )
    print(f"Runtime manifest: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
