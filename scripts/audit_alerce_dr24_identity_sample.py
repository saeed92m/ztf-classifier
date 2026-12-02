#!/usr/bin/env python3
"""Crossmatch a fixed ALeRCE label sample against the ZTF DR24 Objects HATS catalogue.

Every match is a positional candidate only. This script does not confirm
astrophysical source identity and does not approve a training cohort.
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path

import pandas as pd

DR24_COLUMNS = ["oid", "ra", "dec", "ngoodobsrel"]
PRIMARY_RADIUS_ARCSEC = 1.0
SENSITIVITY_RADIUS_ARCSEC = 10.0


class CrossmatchAuditError(RuntimeError):
    """Raised when the DR24 positional crossmatch cannot be validated."""


def _sha256_json(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _sample_from_audit(payload: dict) -> tuple[pd.DataFrame, str]:
    labelled = payload.get("labelled_set")
    if not isinstance(labelled, dict):
        raise CrossmatchAuditError("Audit report has no labelled_set object.")
    sample = labelled.get("identity_sample")
    if not isinstance(sample, dict) or sample.get("status") != "READY":
        raise CrossmatchAuditError("A READY identity_sample is required.")
    objects = sample.get("objects")
    if not isinstance(objects, list) or len(objects) != 100:
        raise CrossmatchAuditError("The fixed identity sample must contain exactly 100 rows.")
    sample_hash = _sha256_json(objects)
    if sample_hash != sample.get("sample_sha256"):
        raise CrossmatchAuditError("Identity sample SHA-256 does not match its contents.")
    frame = pd.DataFrame(objects)
    required = {"oid", "classALeRCE", "ra", "dec", "source", "id_source"}
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise CrossmatchAuditError("Identity sample is missing fields: " + ", ".join(missing))
    if frame["oid"].astype(str).duplicated().any():
        raise CrossmatchAuditError("Identity sample contains duplicate ALeRCE OIDs.")
    return frame, sample_hash


def _classify_candidate_distances(distances: list[float]) -> str:
    within_primary = sum(distance <= PRIMARY_RADIUS_ARCSEC for distance in distances)
    within_sensitivity = sum(distance <= SENSITIVITY_RADIUS_ARCSEC for distance in distances)
    if within_primary == 1:
        return "SINGLE_WITHIN_1ARCSEC"
    if within_primary > 1:
        return "AMBIGUOUS_WITHIN_1ARCSEC"
    if within_sensitivity == 1:
        return "SINGLE_WITHIN_10ARCSEC_ONLY"
    if within_sensitivity > 1:
        return "AMBIGUOUS_WITHIN_10ARCSEC"
    return "UNMATCHED_WITHIN_10ARCSEC"


def _normalise_oid(value: object) -> str | None:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def run_crossmatch(
    audit_path: Path,
    output_path: Path,
    *,
    code_version: str,
) -> dict:
    payload = json.loads(audit_path.read_text(encoding="utf-8"))
    sample, sample_hash = _sample_from_audit(payload)

    registry_path = Path("configs/benchmarks/ztf_dr24_source_subset.json")
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    query = registry["input_contract"]["query"]
    catalog_path = f"s3://{query['bucket']}/{query['objects_prefix']}"

    try:
        import lsdb
    except ImportError as exc:
        raise CrossmatchAuditError("LSDB is required for the DR24 HATS crossmatch.") from exc

    try:
        lsdb_version = version("lsdb")
    except PackageNotFoundError:
        lsdb_version = "unknown"

    catalog = lsdb.open_catalog(
        catalog_path,
        columns=DR24_COLUMNS,
        storage_options={
            "anon": True,
            "client_kwargs": {"region_name": "us-east-1"},
        },
    )
    matched = lsdb.crossmatch(
        sample,
        catalog,
        ra_column="ra",
        dec_column="dec",
        n_neighbors=None,
        radius_arcsec=SENSITIVITY_RADIUS_ARCSEC,
        how="left",
        suffixes=("_alerce", "_dr24"),
        suffix_method="overlapping_columns",
        log_changes=False,
    )
    frame = matched.compute(progress_bar=True)
    required_columns = {
        "oid_alerce",
        "classALeRCE",
        "ra_alerce",
        "dec_alerce",
        "source",
        "id_source",
        "oid_dr24",
        "ra_dr24",
        "dec_dr24",
        "ngoodobsrel",
        "_dist_arcsec",
    }
    missing = sorted(required_columns.difference(frame.columns))
    if missing:
        raise CrossmatchAuditError(
            "DR24 crossmatch response is missing columns: " + ", ".join(missing)
        )

    frame = frame.copy()
    frame["oid_alerce"] = frame["oid_alerce"].astype(str)
    frame["_dist_arcsec"] = pd.to_numeric(frame["_dist_arcsec"], errors="coerce")
    candidate_mask = frame["oid_dr24"].notna()
    candidates = frame.loc[candidate_mask].copy()
    if candidates["_dist_arcsec"].isna().any():
        raise CrossmatchAuditError("Matched DR24 rows contain invalid angular separations.")
    if (candidates["_dist_arcsec"] < 0.0).any() or (
        candidates["_dist_arcsec"] > SENSITIVITY_RADIUS_ARCSEC
    ).any():
        raise CrossmatchAuditError("Crossmatch returned a candidate outside the 10 arcsec radius.")

    per_object: list[dict] = []
    candidate_rows: list[dict] = []
    for row in sample.itertuples(index=False):
        alerce_oid = str(row.oid)
        group = candidates.loc[candidates["oid_alerce"] == alerce_oid].copy()
        distances = group["_dist_arcsec"].astype(float).tolist()
        within_primary = sum(value <= PRIMARY_RADIUS_ARCSEC for value in distances)
        within_sensitivity = sum(value <= SENSITIVITY_RADIUS_ARCSEC for value in distances)
        ordered = group.sort_values(
            ["_dist_arcsec", "oid_dr24"],
            kind="mergesort",
        )
        nearest = ordered.iloc[0] if not ordered.empty else None
        per_object.append(
            {
                "alerce_oid": alerce_oid,
                "classALeRCE": str(row.classALeRCE),
                "ra": float(row.ra),
                "dec": float(row.dec),
                "source": str(row.source),
                "id_source": str(row.id_source),
                "candidate_count_within_1arcsec": within_primary,
                "candidate_count_within_10arcsec": within_sensitivity,
                "nearest_dr24_oid": _normalise_oid(nearest["oid_dr24"]) if nearest is not None else None,
                "nearest_separation_arcsec": float(nearest["_dist_arcsec"]) if nearest is not None else None,
                "association_status": _classify_candidate_distances(distances),
                "identity_interpretation": "POSITIONAL_CANDIDATE_ONLY",
            }
        )
        for _, candidate in ordered.iterrows():
            candidate_rows.append(
                {
                    "alerce_oid": alerce_oid,
                    "classALeRCE": str(row.classALeRCE),
                    "source": str(row.source),
                    "id_source": str(row.id_source),
                    "dr24_oid": _normalise_oid(candidate["oid_dr24"]),
                    "separation_arcsec": float(candidate["_dist_arcsec"]),
                    "dr24_ra": float(candidate["ra_dr24"]),
                    "dr24_dec": float(candidate["dec_dr24"]),
                    "ngoodobsrel": (
                        int(candidate["ngoodobsrel"])
                        if pd.notna(candidate["ngoodobsrel"])
                        else None
                    ),
                }
            )

    if len(per_object) != len(sample):
        raise CrossmatchAuditError("Crossmatch did not produce one summary per sample object.")

    status_counts = {
        str(name): int(count)
        for name, count in sorted(
            pd.Series([item["association_status"] for item in per_object])
            .value_counts()
            .to_dict()
            .items()
        )
    }
    result = {
        "schema_version": "1.0",
        "status": "REVIEW_REQUIRED",
        "source": "IRSA ZTF DR24 Objects Table HATS",
        "release": query["release"],
        "release_date": query["release_date"],
        "catalog_path": catalog_path,
        "catalog_columns": DR24_COLUMNS,
        "sample_source": "Zenodo 4279623 ALeRCE labelled set",
        "sample_size": len(sample),
        "sample_sha256": sample_hash,
        "code_version": code_version,
        "lsdb_version": lsdb_version,
        "query_timestamp": datetime.now(UTC).isoformat(),
        "matching": {
            "primary_review_radius_arcsec": PRIMARY_RADIUS_ARCSEC,
            "sensitivity_radius_arcsec": SENSITIVITY_RADIUS_ARCSEC,
            "neighbor_policy": "retain_all_candidates_within_10_arcsec",
            "unmatched_policy": "retain_each_unmatched_sample_object",
            "identity_policy": "positional candidates only; no physical identity confirmation",
        },
        "summary": {
            "sample_objects": len(per_object),
            "objects_with_candidate_within_1arcsec": sum(
                item["candidate_count_within_1arcsec"] > 0 for item in per_object
            ),
            "objects_with_candidate_within_10arcsec": sum(
                item["candidate_count_within_10arcsec"] > 0 for item in per_object
            ),
            "candidate_rows_within_10arcsec": len(candidate_rows),
            "association_status_counts": status_counts,
        },
        "per_object": per_object,
        "candidate_rows": candidate_rows,
        "training_approval": "NOT_GRANTED",
    }
    result["result_sha256"] = _sha256_json(result)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "status": result["status"],
                "sample_objects": result["summary"]["sample_objects"],
                "objects_with_candidate_within_1arcsec": result["summary"][
                    "objects_with_candidate_within_1arcsec"
                ],
                "objects_with_candidate_within_10arcsec": result["summary"][
                    "objects_with_candidate_within_10arcsec"
                ],
                "candidate_rows_within_10arcsec": result["summary"][
                    "candidate_rows_within_10arcsec"
                ],
                "output": str(output_path),
            },
            indent=2,
        )
    )
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--code-version", default="working-tree")
    args = parser.parse_args()
    run_crossmatch(args.audit, args.output, code_version=args.code_version)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
