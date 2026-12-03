from __future__ import annotations

import hashlib
import json
import math
import os
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import requests
from astropy import units as u
from astropy.coordinates import SkyCoord
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_BASE = "https://db.ztf.snad.space/api/v3/data/dr24/circle/full/json"
SNAD_SOURCE_COMMIT = "a67532063db057990e71f309275a44435c6b92fd"
SNAD_SOURCE_LINKS = {
    "hmjd_mapping": f"https://github.com/snad-space/snad-ztf-db/blob/{SNAD_SOURCE_COMMIT}/scripts/insert_ztf_dr24.py",
    "strict_clean_filter": f"https://github.com/snad-space/snad-ztf-db/blob/{SNAD_SOURCE_COMMIT}/app/app/v3.py",
}


def read_manifest(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    objects = data.get("objects")
    if (
        data.get("status") != "RESEARCH_DIAGNOSTIC_ONLY"
        or not isinstance(objects, list)
        or len(objects) != 20
    ):
        raise ValueError(
            "Expected the pinned 20-object BTS research challenge manifest."
        )
    return data


def session_with_retries() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=1.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=2, pool_maxsize=2)
    session.mount("https://", adapter)
    session.headers.update(
        {
            "User-Agent": "ZTF-Classifier-PhaseAlpha-DR24-Research/1.0",
            "Accept": "application/json",
        }
    )
    return session


def summarize_oid(
    oid: str, obj: dict[str, Any], bts_position: SkyCoord, peak_hmjd: float
) -> dict[str, Any]:
    meta = obj.get("meta") or {}
    lightcurve = obj.get("lc") or []
    times = []
    for point in lightcurve:
        try:
            value = float(point["mjd"])
            if math.isfinite(value):
                times.append(value)
        except (KeyError, TypeError, ValueError):
            continue

    coord = meta.get("coord") or {}
    separation = None
    try:
        source_position = SkyCoord(
            ra=float(coord["ra"]) * u.deg,
            dec=float(coord["dec"]) * u.deg,
            frame="icrs",
        )
        separation = float(bts_position.separation(source_position).arcsec)
    except (KeyError, TypeError, ValueError):
        pass

    nearest = min((abs(value - peak_hmjd) for value in times), default=None)
    within_30 = sum(abs(value - peak_hmjd) <= 30 for value in times)
    ngood = meta.get("ngoodobs")
    return {
        "oid": str(oid),
        "filter": meta.get("filter"),
        "fieldid": meta.get("fieldid"),
        "rcid": meta.get("rcid"),
        "nobs": meta.get("nobs"),
        "ngoodobs": ngood,
        "returned_lc_points": len(lightcurve),
        "returned_equals_ngoodobs": len(lightcurve) == ngood
        if isinstance(ngood, int)
        else None,
        "first_hmjd": min(times) if times else None,
        "last_hmjd": max(times) if times else None,
        "nearest_observation_days_from_peak": nearest,
        "observations_within_30_days_of_peak": within_30,
        "coordinate_separation_arcsec": separation,
        "strict_clean_policy": "catflags == 0 and magerr > 0",
    }


def summarize_object(
    item: dict[str, Any],
    payload: dict[str, Any],
    response_sha256: str,
    response_bytes: int,
) -> dict[str, Any]:
    peak_hmjd = 57999.5 + float(item["peak_time_jd_minus_2458000"])
    bts_position = SkyCoord(
        item["ra"], item["dec"], unit=(u.hourangle, u.deg), frame="icrs"
    )
    details = [
        summarize_oid(oid, obj, bts_position, peak_hmjd) for oid, obj in payload.items()
    ]
    details.sort(
        key=lambda row: (
            str(row.get("filter")),
            str(row.get("fieldid")),
            str(row.get("rcid")),
            row["oid"],
        )
    )
    matching = [
        row
        for row in details
        if row["coordinate_separation_arcsec"] is not None
        and row["coordinate_separation_arcsec"] <= 1.0
        and row["observations_within_30_days_of_peak"] > 0
    ]
    filters = Counter(str(row.get("filter")) for row in details)
    status = "NO_DR24_OBJECT_MATCH"
    if len(matching) == 1:
        status = "SINGLE_OID_PEAK_MATCH"
    elif len(matching) > 1:
        status = "MULTIPLE_OID_PHYSICAL_GROUP_CANDIDATE_NOT_MERGED"
    elif details:
        status = "COORDINATE_MATCH_PEAK_COVERAGE_NOT_ESTABLISHED"

    return {
        "ztf_id": item["ztf_id"],
        "tns_name": item["tns_name"],
        "bts_type": item["bts_type"],
        "group": item["group"],
        "status": status,
        "bts_peak_hmjd_approx": peak_hmjd,
        "candidate_oid_count": len(details),
        "peak_matching_oid_count": len(matching),
        "filter_counts": dict(filters),
        "total_nobs_meta": sum(int(row.get("nobs") or 0) for row in details),
        "total_ngoodobs_meta": sum(int(row.get("ngoodobs") or 0) for row in details),
        "total_returned_lc_points": sum(row["returned_lc_points"] for row in details),
        "max_coordinate_separation_arcsec": max(
            (
                row["coordinate_separation_arcsec"]
                for row in details
                if row["coordinate_separation_arcsec"] is not None
            ),
            default=None,
        ),
        "all_returned_counts_match_ngoodobs": (
            all(row["returned_equals_ngoodobs"] is True for row in details)
            if details
            else None
        ),
        "response_bytes": response_bytes,
        "response_sha256": response_sha256,
        "oid_details": details,
        "identity_warning": (
            "Multiple OIDs can represent overlapping field/quadrant/filter detections. "
            "Keep them separate until an explicit physical-source grouping audit passes."
        ),
    }


def main() -> None:
    source = read_manifest(Path("configs/benchmarks/bts_fink_challenge_20261204.json"))
    output = Path(
        os.environ.get("DR24_OUTPUT_DIR", "reports/phase_alpha/bts_dr24_challenge")
    )
    output.mkdir(parents=True, exist_ok=True)
    session = session_with_retries()
    retrieved_at = datetime.now(UTC).isoformat()
    objects = []
    request_errors = []

    for index, item in enumerate(source["objects"]):
        position = SkyCoord(
            item["ra"], item["dec"], unit=(u.hourangle, u.deg), frame="icrs"
        )
        params = {
            "ra": f"{position.ra.deg:.8f}",
            "dec": f"{position.dec.deg:.8f}",
            "radius_arcsec": "1",
        }
        url = f"{API_BASE}?{urlencode(params)}"
        try:
            response = session.get(url, timeout=(20, 180))
            response.raise_for_status()
            raw = response.content
            payload = response.json()
            if not isinstance(payload, dict):
                raise TypeError(f"Unexpected cone response: {type(payload).__name__}")
            objects.append(
                summarize_object(
                    item,
                    payload,
                    hashlib.sha256(raw).hexdigest(),
                    len(raw),
                )
            )
        except Exception as exc:
            request_errors.append(
                {
                    "ztf_id": item["ztf_id"],
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
            objects.append(
                {
                    "ztf_id": item["ztf_id"],
                    "tns_name": item["tns_name"],
                    "bts_type": item["bts_type"],
                    "group": item["group"],
                    "status": "API_REQUEST_FAILED",
                    "error": f"{type(exc).__name__}: {exc}",
                }
            )
        if index < len(source["objects"]) - 1:
            time.sleep(0.25)

    matched = sum(row.get("candidate_oid_count", 0) > 0 for row in objects)
    peak_matched = sum(row.get("peak_matching_oid_count", 0) > 0 for row in objects)
    status = "ACQUIRED" if matched == len(objects) and not request_errors else "PARTIAL"
    if matched == 0 and request_errors:
        status = "SOURCE_UNAVAILABLE"

    group_summary = {}
    for group in sorted({item["group"] for item in objects}):
        rows = [item for item in objects if item["group"] == group]
        group_summary[group] = {
            "objects_requested": len(rows),
            "objects_with_oid_candidates": sum(
                row.get("candidate_oid_count", 0) > 0 for row in rows
            ),
            "objects_with_peak_coverage": sum(
                row.get("peak_matching_oid_count", 0) > 0 for row in rows
            ),
            "candidate_oid_count": sum(
                row.get("candidate_oid_count", 0) for row in rows
            ),
        }

    report = {
        "schema_version": "1.0",
        "benchmark_id": "bts_dr24_cone_challenge_20261204",
        "status": status,
        "retrieved_at": retrieved_at,
        "source": "ZTF Public Data Release 24 via SNAD read-only API mirror",
        "api_base": API_BASE,
        "query_radius_arcsec": 1.0,
        "time_mapping": {
            "api_field": "mjd",
            "verified_source_field": "DR24 lightcurve.hmjd",
            "conversion_of_bts_peak": "HMJD approximation = BTS (JD - 2458000) + 57999.5; compare with a tolerance because BTS peak and DR24 HMJD are not identical time conventions.",
            "source_code_commit": SNAD_SOURCE_COMMIT,
            "source_code_links": SNAD_SOURCE_LINKS,
        },
        "quality_policy": {
            "api_filter": "catflags == 0 and magerr > 0",
            "interpretation": "Strict-clean DR24 subset only. The API response does not include rejected epochs or raw catflags.",
        },
        "bts_sample_design": source["sample_design"],
        "bts_labels_source": source["labels_source"],
        "group_summary": group_summary,
        "request_errors": request_errors,
        "objects": objects,
        "limitations": [
            "The BTS sample is manually curated from public search-index results and is not representative.",
            "A one-arcsecond cone can return multiple DR24 OIDs for one transient because field, quadrant and filter partitions are separate.",
            "Do not merge OIDs from positional proximity alone. This report records candidates; it does not approve a physical-source identity rule.",
            "The API returns strict-clean observations only. Use IRSA/HATS raw payloads to study all catflags and QC-policy sensitivity.",
            "This challenge is for ingestion and identity diagnostics. It is not a training cohort or a production validation set.",
        ],
    }
    (output / "manifest.json").write_text(
        json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        stream.write(f"source_status={status}\n")
    print(
        json.dumps(
            {
                "status": status,
                "objects_requested": len(objects),
                "objects_with_oid_candidates": matched,
                "objects_with_peak_coverage": peak_matched,
                "group_summary": group_summary,
                "request_errors": request_errors,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
