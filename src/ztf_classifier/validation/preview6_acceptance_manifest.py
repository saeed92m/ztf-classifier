"""Fail-closed validation for the Preview 6 worksheet evidence manifest."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

WORKSHEET_ID = "AP-02-140503"
EXPECTED_CLAIMS = tuple(f"WKS-{number:02d}" for number in range(1, 16))
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


def validate_manifest(payload: Any, expected_commit: str) -> list[str]:
    """Return validation errors; an empty list means the manifest is structurally acceptable."""
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ["manifest root must be a JSON object"]
    if payload.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'")
    if payload.get("worksheet_id") != WORKSHEET_ID:
        errors.append(f"worksheet_id must be {WORKSHEET_ID!r}")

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
        if claim.get("status") != "PASS":
            errors.append(f"{claim_id} is not PASS (status={claim.get('status')!r})")
            continue
        evidence = claim.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{claim_id} has no hashed evidence records")
            continue
        valid_records = 0
        for index, record in enumerate(evidence):
            prefix = f"{claim_id}.evidence[{index}]"
            if not isinstance(record, dict):
                errors.append(f"{prefix} must be a JSON object")
                continue
            reference = record.get("reference")
            digest = record.get("sha256")
            revision = record.get("source_revision")
            if not isinstance(reference, str) or not reference.strip():
                errors.append(f"{prefix}.reference must be a non-empty string")
            if not isinstance(digest, str) or not SHA256_PATTERN.fullmatch(digest):
                errors.append(
                    f"{prefix}.sha256 must be a lowercase 64-character SHA-256"
                )
            if revision != expected_commit:
                errors.append(
                    f"{prefix}.source_revision must match release commit {expected_commit}"
                )
            if (
                isinstance(reference, str)
                and reference.strip()
                and isinstance(digest, str)
                and SHA256_PATTERN.fullmatch(digest)
                and revision == expected_commit
            ):
                valid_records += 1
        if valid_records == 0:
            errors.append(
                f"{claim_id} has no valid evidence record for the release commit"
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--expected-commit", required=True)
    args = parser.parse_args()

    try:
        payload = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"cannot read acceptance manifest: {exc}") from exc

    errors = validate_manifest(payload, args.expected_commit)
    if errors:
        print("Preview 6 worksheet evidence: BLOCKED")
        for error in errors:
            print(f"- {error}")
        return 2

    print(f"Preview 6 worksheet evidence: PASS ({len(EXPECTED_CLAIMS)} claims)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
