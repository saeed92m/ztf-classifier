#!/usr/bin/env python3
"""Audit a fixed ALeRCE sample against the ZTF DR24 Objects HATS catalogue.

Every result is a positional candidate only. This script does not confirm
astrophysical source identity and does not approve a training cohort.
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
import math
from pathlib import Path

import pandas as pd

DR24_COLUMNS = [
    "oid",
    "ra",
    "dec",
    "filtercode",
    "fid",
    "field",
    "ccdid",
    "ngoodobsrel",
]
PRIMARY_RADIUS_ARCSEC = 1.0
SENSITIVITY_RADIUS_ARCSEC = 10.0
ARCSEC_PER_RADIAN = 206264.80624709636


class CrossmatchAuditError(RuntimeError):
    """Raised when the DR24 positional audit cannot be validated."""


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
        return "SINGLE_DR24_OID_WITHIN_1ARCSEC"
    if within_primary > 1:
        return "MULTIPLE_DR24_OIDS_WITHIN_1ARCSEC"
    if within_sensitivity == 1:
        return "SINGLE_DR24_OID_WITHIN_10ARCSEC_ONLY"
    if within_sensitivity > 1:
        return "MULTIPLE_DR24_OIDS_WITHIN_10ARCSEC_ONLY"
    return "NO_DR24_OID_WITHIN_10ARCSEC"


def _normalise_oid(value: object) -> str | None:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def _angular_separation_arcsec(
    ra1_deg: float,
    dec1_deg: float,
    ra2_deg: float,
    dec2_deg: float,
) -> float:
    """Stable haversine angular separation in arcseconds."""
    ra1 = math.radians(ra1_deg)
    dec1 = math.radians(dec1_deg)
    ra2 = math.radians(ra2_deg)
    dec2 = math.radians(dec2_deg)
    delta_ra = ra2 - ra1
    delta_dec = dec2 - dec1
    haversine = (
        math.sin(delta_dec / 2.0) ** 2
        + math.cos(dec1) * math.cos(dec2) * math.sin(delta_ra / 2.0) ** 2
    )
    haversine = min(1.0, max(0.0, haversine))
    return 2.0 * math.asin(math.sqrt(haversine)) * ARCSEC_PER_RADIAN


def _candidate_record(sample_row, dr24_row) -> dict | None:
    dr24_oid = _normalise_oid(dr24_row.get("oid"))
    if dr24_oid is None:
        return None
    try:
        dr24_ra = float(dr24_row["ra"])
        dr24_dec = float(dr24_row["dec"])
    except (TypeError, ValueError, KeyError):
        raise CrossmatchAuditError("DR24 candidate has invalid RA/Dec values.")
    if (
        not math.isfinite(dr24_ra)
        or not math.isfinite(dr24_dec)
        or not 0.0 <= dr24_ra < 360.0
        or not -90.0 <= dr24_dec <= 90.0
    ):
        raise CrossmatchAuditError("DR24 candidate has out-of-range RA/Dec values.")

    separation = _angular_separation_arcsec(
        float(sample_row.ra),
        float(sample_row.dec),
        dr24_ra,
        dr24_dec,
    )
    if separation > SENSITIVITY_RADIUS_ARCSEC + 1e-8:
        return None
    ngoodobsrel = dr24_row.get("ngoodobsrel")
    fid = dr24_row.get("fid")
    field = dr24_row.get("field")
    ccdid = dr24_row.get("ccdid")
    filtercode = dr24_row.get("filtercode")
    return {
        "oid": str(sample_row.oid),
        "classALeRCE": str(sample_row.classALeRCE),
        "source": str(sample_row.source),
        "id_source": str(sample_row.id_source),
        "dr24_oid": dr24_oid,
        "separation_arcsec": separation,
        "dr24_ra": dr24_ra,
        "dr24_dec": dr24_dec,
        "filtercode": str(filtercode) if pd.notna(filtercode) else None,
        "fid": int(fid) if pd.notna(fid) else None,
        "field": int(field) if pd.notna(field) else None,
        "ccdid": int(ccdid) if pd.notna(ccdid) else None,
        "ngoodobsrel": int(ngoodobsrel) if pd.notna(ngoodobsrel) else None,
    }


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
        raise CrossmatchAuditError("LSDB is required for the DR24 HATS positional audit.") from exc

    try:
        lsdb_version = version("lsdb")
    except PackageNotFoundError:
        lsdb_version = "unknown"

    # HATS 0.11.1 passes the UPath filesystem to the parquet reader.
    # Keep storage_options out of pyarrow reader kwargs.
    catalog = lsdb.open_catalog(
        catalog_path,
        columns=DR24_COLUMNS,
        storage_options={
            "anon": True,
            "client_kwargs": {"region_name": "us-east-1"},
        },
    )
    candidate_rows: list[dict] = []
    per_object: list[dict] = []
    for sample_row in sample.itertuples(index=False):
        cone = catalog.cone_search(
            float(sample_row.ra),
            float(sample_row.dec),
            radius_arcsec=SENSITIVITY_RADIUS_ARCSEC,
            fine=True,
        )
        dr24_rows = cone.compute(progress_bar=False)
        missing = sorted(set(DR24_COLUMNS).difference(dr24_rows.columns))
        if missing:
            raise CrossmatchAuditError(
                "DR24 cone-search response is missing columns: " + ", ".join(missing)
            )

        candidates = []
        for _, dr24_row in dr24_rows.iterrows():
            record = _candidate_record(sample_row, dr24_row)
            if record is not None:
                candidates.append(record)
        candidates.sort(
            key=lambda item: (item["separation_arcsec"], item["dr24_oid"])
        )
        distinct_oids = {item["dr24_oid"] for item in candidates}
        within_primary = {
            item["dr24_oid"]
            for item in candidates
            if item["separation_arcsec"] <= PRIMARY_RADIUS_ARCSEC
        }
        within_sensitivity = {item["dr24_oid"] for item in candidates}
        near_primary = [
            item for item in candidates
            if item["separation_arcsec"] <= PRIMARY_RADIUS_ARCSEC
        ]
        near_sensitivity = [
            item for item in candidates
            if item["separation_arcsec"] <= SENSITIVITY_RADIUS_ARCSEC
        ]
        primary_filter_oids: dict[str, set[str]] = {}
        sensitivity_filter_oids: dict[str, set[str]] = {}
        for item in near_primary:
            if item["filtercode"] is not None:
                primary_filter_oids.setdefault(item["filtercode"], set()).add(
                    item["dr24_oid"]
                )
        for item in near_sensitivity:
            if item["filtercode"] is not None:
                sensitivity_filter_oids.setdefault(item["filtercode"], set()).add(
                    item["dr24_oid"]
                )
        primary_filter_counts = {
            filtercode: len(oids)
            for filtercode, oids in sorted(primary_filter_oids.items())
        }
        sensitivity_filter_counts = {
            filtercode: len(oids)
            for filtercode, oids in sorted(sensitivity_filter_oids.items())
        }
        primary_field_ccd_pairs = sorted({
            (item["field"], item["ccdid"])
            for item in near_primary
            if item["field"] is not None and item["ccdid"] is not None
        })
        sensitivity_field_ccd_pairs = sorted({
            (item["field"], item["ccdid"])
            for item in near_sensitivity
            if item["field"] is not None and item["ccdid"] is not None
        })
        distances_by_oid: dict[str, float] = {}
        for item in candidates:
            previous = distances_by_oid.get(item["dr24_oid"])
            if previous is None or item["separation_arcsec"] < previous:
                distances_by_oid[item["dr24_oid"]] = item["separation_arcsec"]

        per_object.append(
            {
                "oid": str(sample_row.oid),
                "classALeRCE": str(sample_row.classALeRCE),
                "ra": float(sample_row.ra),
                "dec": float(sample_row.dec),
                "source": str(sample_row.source),
                "id_source": str(sample_row.id_source),
                "dr24_oid_count_within_1arcsec": len(within_primary),
                "dr24_oid_count_within_10arcsec": len(within_sensitivity),
                "nearest_dr24_oid": candidates[0]["dr24_oid"] if candidates else None,
                "nearest_separation_arcsec": (
                    candidates[0]["separation_arcsec"] if candidates else None
                ),
                "status": _classify_candidate_distances(
                    list(distances_by_oid.values())
                ),
                "candidate_oid_count_by_filter_within_1arcsec": primary_filter_counts,
                "candidate_oid_count_by_filter_within_10arcsec": sensitivity_filter_counts,
                "unique_filter_codes_within_1arcsec": sorted(primary_filter_counts),
                "unique_filter_codes_within_10arcsec": sorted(sensitivity_filter_counts),
                "field_ccd_pairs_within_1arcsec": [
                    {"field": field, "ccdid": ccdid}
                    for field, ccdid in primary_field_ccd_pairs
                ],
                "field_ccd_pairs_within_10arcsec": [
                    {"field": field, "ccdid": ccdid}
                    for field, ccdid in sensitivity_field_ccd_pairs
                ],
                "source_level_identity_status": "NOT_ESTABLISHED",
                "identity_interpretation": (
                    "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY"
                ),
                "duplicate_candidate_rows": len(candidates) - len(distinct_oids),
            }
        )
        candidate_rows.extend(candidates)

    if len(per_object) != len(sample):
        raise CrossmatchAuditError("Crossmatch did not produce one summary per sample object.")

    status_counts = {
        str(name): int(count)
        for name, count in sorted(
            pd.Series([item["status"] for item in per_object])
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
            "method": "one HATS cone_search per labelled sample object",
            "primary_review_radius_arcsec": PRIMARY_RADIUS_ARCSEC,
            "sensitivity_radius_arcsec": SENSITIVITY_RADIUS_ARCSEC,
            "neighbor_policy": "retain all candidates within 10 arcsec",
            "unmatched_policy": "retain each unmatched sample object",
            "coordinate_unit": "degrees",
            "coordinate_frame": "NOT_DECLARED_IN_LABELLED_CSV",
            "coordinate_epoch": "NOT_DECLARED_IN_LABELLED_CSV",
            "epoch_propagation": "not applied; source-catalogue epoch and proper motion are not established",
            "identity_interpretation": (
                "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY"
            ),
            "epoch_propagation_applied": False,
            "dr24_object_granularity": (
                "One ZTF DR24 object OID is defined per filter, field, and quadrant; "
                "one astrophysical source can therefore have multiple OIDs across "
                "filters or field/quadrant boundaries."
            ),
            "source_level_grouping_status": (
                "NOT_ESTABLISHED; OID counts are not astrophysical-source counts."
            ),
            "identity_policy": "positional candidates only; no physical identity confirmation",
        },
        "summary": {
            "sample_objects": len(per_object),
            "objects_with_dr24_oids_within_1arcsec": sum(
                item["dr24_oid_count_within_1arcsec"] > 0 for item in per_object
            ),
            "objects_with_dr24_oids_within_10arcsec": sum(
                item["dr24_oid_count_within_10arcsec"] > 0 for item in per_object
            ),
            "objects_without_dr24_oids_within_10arcsec": sum(
                item["dr24_oid_count_within_10arcsec"] == 0 for item in per_object
            ),
            "candidate_rows_within_10arcsec": len(candidate_rows),
            "objects_with_multiple_dr24_oids_within_1arcsec": sum(
                item["dr24_oid_count_within_1arcsec"] > 1 for item in per_object
            ),
            "objects_with_multiple_filtercodes_within_1arcsec": sum(
                len(item["unique_filter_codes_within_1arcsec"]) > 1
                for item in per_object
            ),
            "source_level_identity_status": "NOT_ESTABLISHED",
            "duplicate_candidate_rows": sum(
                item["duplicate_candidate_rows"] for item in per_object
            ),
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
                "objects_with_dr24_oids_within_1arcsec": result["summary"][
                    "objects_with_dr24_oids_within_1arcsec"
                ],
                "objects_with_dr24_oids_within_10arcsec": result["summary"][
                    "objects_with_dr24_oids_within_10arcsec"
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
