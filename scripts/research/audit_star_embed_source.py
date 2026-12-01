"""Audit the pinned StarEmbed source package without retaining raw data in Git."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ztf_classifier.validation.star_embed_audit import audit_star_embed_dataset


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    report = audit_star_embed_dataset(args.data_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": report["status"],
        "source_snapshot_status": report["source_snapshot_status"],
        "candidate_cohort_status": report["curated_candidate"]["status"],
        "minimum_total_valid_observations": report["curated_candidate"]["minimum_total_valid_observations"],
        "paper_source_presence_matches_table_1": report["data_audit"][
            "paper_count_comparison"
        ]["source_presence_matches_paper_totals"],
        "paper_candidate_delta_by_split": report["data_audit"][
            "paper_count_comparison"
        ]["group_safe_candidate_delta_from_paper_by_split"],
        "time_semantics_compatibility": report["data_audit"]["time_semantics"][
            "compatibility"
        ],
        "source_time_column": report["data_audit"]["time_semantics"][
            "source_time_column"
        ],
        "dr24_time_column": report["data_audit"]["time_semantics"][
            "dr24_time_column"
        ],
        "model_transfer_to_dr24": report["data_audit"]["time_semantics"][
            "model_transfer_to_dr24"
        ],
        "dataset_revision": report["evidence"]["dataset_revision"],
        "total_rows": report["data_audit"]["total_rows"],
        "unique_source_ids": report["data_audit"]["unique_source_ids"],
        "errors": report["errors"],
        "report": str(args.output),
    }, indent=2, sort_keys=True))
    return 0 if report["status"] in {"PASS", "CANDIDATE_WITH_EXCLUSIONS"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
