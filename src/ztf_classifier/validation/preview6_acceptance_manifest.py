"""Validate the Preview 6 worksheet scope manifest.

Exact-commit artifact evidence is generated and checked at release time by
preview6_release_evidence.py. The committed scope manifest must not contain a
self-referential source_revision value.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

WORKSHEET_ID = "AP-02-140503"
EXPECTED_CLAIMS = tuple(f"WKS-{number:02d}" for number in range(1, 16))
ALLOWED_DEVELOPMENT_PLAN_CLAIMS = {
    "WKS-02",
    "WKS-05",
    "WKS-06",
    "WKS-07",
    "WKS-08",
    "WKS-09",
    "WKS-10",
    "WKS-14",
}
EXPECTED_RELEASE_CLAIMS = set(EXPECTED_CLAIMS) - ALLOWED_DEVELOPMENT_PLAN_CLAIMS
COMMIT_PATTERN = re.compile(r"^[0-9a-f]{40}$")


def _safe_repo_file(repo_root: Path, relative_path: str) -> bool:
    path = Path(relative_path)
    if path.is_absolute() or ".." in path.parts:
        return False
    candidate = (repo_root / path).resolve()
    root = repo_root.resolve()
    return candidate.is_relative_to(root) and candidate.is_file()


def validate_manifest(
    payload: Any,
    expected_commit: str,
    repo_root: Path | None = None,
) -> list[str]:
    """Return structural scope errors; runtime evidence is validated separately."""
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ["manifest root must be a JSON object"]
    if not COMMIT_PATTERN.fullmatch(expected_commit):
        errors.append("expected_commit must be a full lowercase 40-character Git SHA")
    if payload.get("schema_version") != "2.0":
        errors.append("schema_version must be '2.0'")
    if payload.get("worksheet_id") != WORKSHEET_ID:
        errors.append(f"worksheet_id must be {WORKSHEET_ID!r}")

    release_scope = payload.get("release_scope")
    if not isinstance(release_scope, dict):
        return errors + ["release_scope must be a JSON object"]
    if release_scope.get("profile") != "PHASE_1_FEATURE_ANALYSIS_DEMONSTRATOR":
        errors.append("release_scope.profile must identify the Phase 1 demonstrator")
    basis = release_scope.get("worksheet_basis")
    if not isinstance(basis, dict):
        errors.append("release_scope.worksheet_basis must be a JSON object")
    else:
        if basis.get("section") != "2-10":
            errors.append("release_scope.worksheet_basis.section must be '2-10'")
        if (
            not isinstance(basis.get("rationale"), str)
            or not basis["rationale"].strip()
        ):
            errors.append("release_scope.worksheet_basis.rationale must be non-empty")

    if not isinstance(release_scope.get("commit_binding"), str) or "runtime" not in (
        release_scope.get("commit_binding", "").lower()
    ):
        errors.append(
            "release_scope.commit_binding must describe runtime exact-commit binding"
        )

    claimed = release_scope.get("claimed_wks")
    development_plan = release_scope.get("development_plan_wks")
    for field_name, values in (
        ("claimed_wks", claimed),
        ("development_plan_wks", development_plan),
    ):
        if not isinstance(values, list) or not all(
            isinstance(value, str) for value in values
        ):
            errors.append(f"release_scope.{field_name} must be a list of WKS strings")
    if not isinstance(claimed, list) or not isinstance(development_plan, list):
        return errors

    if len(claimed) != len(set(claimed)):
        errors.append("release_scope.claimed_wks contains duplicates")
    if len(development_plan) != len(set(development_plan)):
        errors.append("release_scope.development_plan_wks contains duplicates")
    if set(claimed) & set(development_plan):
        errors.append("claimed_wks and development_plan_wks must be disjoint")
    if set(claimed) | set(development_plan) != set(EXPECTED_CLAIMS):
        errors.append(
            "claimed_wks and development_plan_wks must cover WKS-01 through WKS-15"
        )
    if set(development_plan) != ALLOWED_DEVELOPMENT_PLAN_CLAIMS:
        errors.append(
            "development_plan_wks does not match the approved Preview 6 scope"
        )
    if set(claimed) != EXPECTED_RELEASE_CLAIMS:
        errors.append(
            "claimed_wks does not match the approved Preview 6 release claims"
        )

    limitations = release_scope.get("limitations")
    if (
        not isinstance(limitations, list)
        or not limitations
        or not all(isinstance(item, str) and item.strip() for item in limitations)
    ):
        errors.append("release_scope.limitations must be a non-empty list of strings")

    claims = payload.get("claims")
    if not isinstance(claims, dict):
        return errors + ["claims must be a JSON object"]

    actual_ids = set(claims)
    expected_ids = set(EXPECTED_CLAIMS)
    missing = sorted(expected_ids - actual_ids)
    unexpected = sorted(actual_ids - expected_ids)
    if missing:
        errors.append(f"missing worksheet claims: {', '.join(missing)}")
    if unexpected:
        errors.append(f"unexpected worksheet claims: {', '.join(unexpected)}")

    for claim_id in EXPECTED_CLAIMS:
        claim = claims.get(claim_id)
        if not isinstance(claim, dict):
            continue
        if claim_id in EXPECTED_RELEASE_CLAIMS:
            if claim.get("status") != "IN_SCOPE":
                errors.append(
                    f"{claim_id} is a release claim and must be IN_SCOPE "
                    f"(status={claim.get('status')!r})"
                )
            requirements = claim.get("evidence_requirements")
            if (
                not isinstance(requirements, list)
                or not requirements
                or not all(
                    isinstance(item, str) and item.strip() for item in requirements
                )
            ):
                errors.append(
                    f"{claim_id}.evidence_requirements must be a non-empty list"
                )
        else:
            if claim.get("status") != "DEVELOPMENT_PLAN":
                errors.append(
                    f"{claim_id} must remain DEVELOPMENT_PLAN "
                    f"(status={claim.get('status')!r})"
                )
            rationale = claim.get("scope_rationale")
            if not isinstance(rationale, str) or not rationale.strip():
                errors.append(f"{claim_id}.scope_rationale must be non-empty")
            scope_evidence = claim.get("scope_evidence")
            if (
                not isinstance(scope_evidence, list)
                or not scope_evidence
                or not all(
                    isinstance(item, str) and item.strip() for item in scope_evidence
                )
            ):
                errors.append(
                    f"{claim_id}.scope_evidence must be a non-empty path list"
                )
            elif repo_root is not None:
                for relative_path in scope_evidence:
                    if not _safe_repo_file(repo_root, relative_path):
                        errors.append(
                            f"{claim_id}.scope_evidence path is missing or unsafe: "
                            f"{relative_path}"
                        )

        evidence = claim.get("evidence", [])
        if not isinstance(evidence, list):
            errors.append(f"{claim_id}.evidence must be a list")
            continue
        for index, record in enumerate(evidence):
            if isinstance(record, dict) and "source_revision" in record:
                errors.append(
                    f"{claim_id}.evidence[{index}] must not contain source_revision; "
                    "exact commit binding is generated at runtime"
                )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args()

    try:
        payload = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"cannot read Preview 6 scope manifest: {exc}") from exc

    errors = validate_manifest(payload, args.expected_commit, args.repo_root)
    if errors:
        print("Preview 6 scope manifest: BLOCKED")
        for error in errors:
            print(f"- {error}")
        return 2

    scope = payload["release_scope"]
    print(
        "Preview 6 scope manifest: PASS "
        f"({len(scope['claimed_wks'])} claimed; "
        f"{len(scope['development_plan_wks'])} development-plan items)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
