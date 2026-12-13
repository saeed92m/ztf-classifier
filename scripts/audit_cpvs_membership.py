"""ARCHIVED legacy external catalogue research script.

The Project Owner discontinued this research line on 2026-12-13. Do not execute
this script or use its outputs for active project work, Preview 6 acceptance,
product validation, CI, or release decisions. Retained for audit traceability.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def read_selected(path: Path) -> set[int]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip().lower() != "sourceid":
        raise ValueError("selected file must start with SourceID header")
    return {int(line.strip()) for line in lines[1:] if line.strip()}


def read_vizier(path: Path) -> set[int]:
    """Read VizieR TSV/fixed-width membership IDs robustly."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    ids: set[int] = set()
    header_index: int | None = None
    id_index: int | None = None

    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        candidate = stripped[1:].strip() if stripped.startswith("#") else stripped
        columns = [item.strip().lower() for item in candidate.split("\t")]
        if "id" in columns and ("ztf" in columns or "ztf identifier" in columns):
            header_index = index
            id_index = columns.index("id")
            break

    if header_index is not None and id_index is not None:
        for line in lines[header_index + 1:]:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            columns = [item.strip() for item in line.split("\t")]
            if id_index < len(columns):
                raw = columns[id_index]
                if raw.isdigit():
                    ids.add(int(raw))
        return ids

    # CDS fixed-width table4.dat fallback: ID occupies bytes 24-29.
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        raw = line[23:29].strip()
        if raw.isdigit():
            ids.add(int(raw))
    return ids


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--published", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    candidate = read_selected(args.candidate)
    published = read_vizier(args.published)
    report = {
        "candidate_count": len(candidate),
        "published_count": len(published),
        "intersection_count": len(candidate & published),
        "candidate_only_count": len(candidate - published),
        "published_only_count": len(published - candidate),
        "candidate_only_sample": sorted(candidate - published)[:25],
        "published_only_sample": sorted(published - candidate)[:25],
        "exact_membership_match": candidate == published,
        "published_source": "VizieR J/ApJ/932/118 table4.dat",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["exact_membership_match"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
