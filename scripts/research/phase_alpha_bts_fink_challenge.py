from __future__ import annotations

import hashlib
import json
import math
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import requests
from astropy import units as u
from astropy.coordinates import SkyCoord
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_URL = "https://api.ztf.fink-portal.org/api/v1/objects"
COLUMNS = "i:objectId,i:jd,i:magpsf,i:sigmapsf,i:fid,i:ra,i:dec,d:tag"


def native(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): native(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [native(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return None if not np.isfinite(value) else float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def read_manifest(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("status") != "RESEARCH_DIAGNOSTIC_ONLY":
        raise ValueError("BTS challenge manifest is not marked research-only.")
    objects = data.get("objects")
    if not isinstance(objects, list) or len(objects) != 20:
        raise ValueError("Expected the pinned 20-object BTS challenge sample.")
    ids = [item["ztf_id"] for item in objects]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate ZTF IDs in the BTS challenge manifest.")
    return data


def api_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=1.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["POST"]),
        respect_retry_after_header=True,
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=2, pool_maxsize=2)
    session.mount("https://", adapter)
    session.headers.update(
        {
            "User-Agent": "ZTF-Classifier-PhaseAlpha-Research/1.0",
            "Accept": "application/json",
        }
    )
    return session


def sexagesimal_position(ra: str, dec: str) -> SkyCoord:
    return SkyCoord(ra, dec, unit=(u.hourangle, u.deg), frame="icrs")


def object_summary(item: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    ztf_id = item["ztf_id"]
    peak_jd = 2458000.0 + float(item["peak_time_jd_minus_2458000"])
    valid = []
    tags = Counter()
    filters = Counter()
    for row in rows:
        tag = str(row.get("d:tag") or "missing")
        tags[tag] += 1
        fid = row.get("i:fid")
        filter_name = (
            {1: "g", 2: "r", 3: "i"}.get(int(fid), f"fid_{fid}")
            if fid is not None
            else "unknown"
        )
        filters[filter_name] += 1
        try:
            jd = float(row["i:jd"])
            mag = float(row["i:magpsf"])
            magerr = float(row["i:sigmapsf"])
            ra = float(row["i:ra"])
            dec = float(row["i:dec"])
        except (KeyError, TypeError, ValueError):
            continue
        if (
            tag == "valid"
            and all(math.isfinite(x) for x in (jd, mag, magerr, ra, dec))
            and magerr > 0
        ):
            valid.append(
                {
                    "jd": jd,
                    "mag": mag,
                    "magerr": magerr,
                    "filter": filter_name,
                    "ra": ra,
                    "dec": dec,
                }
            )

    if not rows:
        return {
            "ztf_id": ztf_id,
            "tns_name": item["tns_name"],
            "bts_type": item["bts_type"],
            "group": item["group"],
            "status": "NOT_RETURNED_BY_FINK",
            "alert_rows": 0,
            "valid_detections": 0,
            "quality_tag_counts": {},
            "filter_counts": {},
        }

    valid_jd = np.asarray([row["jd"] for row in valid], dtype=float)
    nearest = None
    within_30 = []
    pre_peak = []
    post_peak = []
    if len(valid):
        distance = np.abs(valid_jd - peak_jd)
        nearest_index = int(np.argmin(distance))
        nearest = {
            "days_from_bts_peak": float(distance[nearest_index]),
            "filter": valid[nearest_index]["filter"],
        }
        within_30 = [row for row in valid if abs(row["jd"] - peak_jd) <= 30]
        pre_peak = [
            row["mag"] for row in valid if peak_jd - 90 <= row["jd"] <= peak_jd - 30
        ]
        post_peak = [
            row["mag"] for row in valid if peak_jd + 30 <= row["jd"] <= peak_jd + 90
        ]

    coordinate_separation = None
    try:
        reference = sexagesimal_position(item["ra"], item["dec"])
        alert_position = SkyCoord(
            ra=float(np.median([row["ra"] for row in valid])) * u.deg,
            dec=float(np.median([row["dec"] for row in valid])) * u.deg,
            frame="icrs",
        )
        coordinate_separation = float(reference.separation(alert_position).arcsec)
    except Exception:
        pass

    status = "ID_MATCH"
    if coordinate_separation is not None and coordinate_separation > 1.0:
        status = "ID_MATCH_COORDINATE_DISAGREEMENT"
    elif nearest is not None and nearest["days_from_bts_peak"] <= 30:
        status = "ID_COORDINATE_TIME_CONSISTENT"
    elif nearest is not None:
        status = "ID_MATCH_PEAK_COVERAGE_NOT_ESTABLISHED"
    else:
        status = "ID_MATCH_NO_VALID_DETECTIONS"

    valid_by_filter = Counter(row["filter"] for row in valid)
    return {
        "ztf_id": ztf_id,
        "tns_name": item["tns_name"],
        "bts_type": item["bts_type"],
        "group": item["group"],
        "status": status,
        "alert_rows": len(rows),
        "valid_detections": len(valid),
        "quality_tag_counts": dict(tags),
        "filter_counts_all_tags": dict(filters),
        "valid_detections_by_filter": dict(valid_by_filter),
        "first_valid_jd": float(np.min(valid_jd)) if len(valid_jd) else None,
        "last_valid_jd": float(np.max(valid_jd)) if len(valid_jd) else None,
        "bts_peak_jd": peak_jd,
        "nearest_valid_detection": nearest,
        "valid_detections_within_30_days_of_peak": len(within_30),
        "pre_peak_median_mag_30_to_90_days": float(np.median(pre_peak))
        if pre_peak
        else None,
        "post_peak_median_mag_30_to_90_days": float(np.median(post_peak))
        if post_peak
        else None,
        "coordinate_separation_arcsec": coordinate_separation,
    }


def main() -> None:
    manifest_path = Path("configs/benchmarks/bts_fink_challenge_20261204.json")
    out_dir = Path(
        os.environ.get("BTS_OUTPUT_DIR", "reports/phase_alpha/bts_fink_challenge")
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    source = read_manifest(manifest_path)
    objects = source["objects"]
    object_ids = [item["ztf_id"] for item in objects]
    payload = {
        "objectId": ",".join(object_ids),
        "columns": COLUMNS,
        "output-format": "json",
        "withupperlim": True,
    }
    retrieved_at = datetime.now(UTC).isoformat()
    base_report = {
        "schema_version": "1.0",
        "benchmark_id": source["benchmark_id"],
        "retrieved_at": retrieved_at,
        "bts_sample_design": source["sample_design"],
        "bts_labels_source": source["labels_source"],
        "photometry_source": source["photometry_source"],
        "rights_status": source["rights_status"],
        "api": {"url": API_URL, "method": "POST", "parameters": payload},
    }

    status = "SOURCE_UNAVAILABLE"
    try:
        session = api_session()
        response = session.post(API_URL, json=payload, timeout=(30, 240))
        base_report["api"]["http_status"] = response.status_code
        response.raise_for_status()
        raw_bytes = response.content
        base_report["api"]["response_bytes"] = len(raw_bytes)
        base_report["api"]["response_sha256"] = hashlib.sha256(raw_bytes).hexdigest()
        rows = response.json()
        if isinstance(rows, dict) and "data" in rows:
            rows = rows["data"]
        if not isinstance(rows, list):
            raise TypeError(f"Unexpected Fink API response type: {type(rows).__name__}")

        results = []
        returned_ids = set()
        for item in objects:
            object_rows = [
                row for row in rows if row.get("i:objectId") == item["ztf_id"]
            ]
            if object_rows:
                returned_ids.add(item["ztf_id"])
            results.append(object_summary(item, object_rows))

        missing_ids = sorted(set(object_ids) - returned_ids)
        group_counts = {}
        for group in sorted({item["group"] for item in objects}):
            group_objects = [item for item in results if item["group"] == group]
            group_counts[group] = {
                "objects_requested": len(group_objects),
                "objects_returned": sum(
                    item["alert_rows"] > 0 for item in group_objects
                ),
                "valid_detections": sum(
                    item["valid_detections"] for item in group_objects
                ),
            }

        status = "ACQUIRED" if not missing_ids else "PARTIAL"
        base_report.update(
            {
                "status": status,
                "api": {
                    **base_report["api"],
                    "returned_alert_rows": len(rows),
                    "returned_object_count": len(returned_ids),
                    "requested_object_count": len(object_ids),
                    "missing_object_ids": missing_ids,
                },
                "group_summary": group_counts,
                "objects": results,
                "interpretation": [
                    "This is a manually curated case-study sample, not a representative or statistically powered test set.",
                    "BTS/TNS types are the reference labels. Fink classifier outputs were not requested or used.",
                    "Fink photometry is alert-stream data, not the DR24 Objects Table. Preserve source-native JD and quality tags.",
                    "The API response includes valid detections, upper limits and bad-quality alerts. Only valid detections were used for peak-coverage summaries.",
                    "Direct ZTF object-ID matching plus coordinate and peak-time checks provide identity evidence; they do not prove that every alert epoch is complete.",
                    "This diagnostic does not approve training, production use, or a generic astrophysical-anomaly claim.",
                ],
            }
        )
    except Exception as exc:
        base_report["status"] = "SOURCE_UNAVAILABLE"
        base_report["error"] = f"{type(exc).__name__}: {exc}"
        if "response" in locals():
            base_report["api"]["response_prefix"] = response.text[:500]

    (out_dir / "manifest.json").write_text(
        json.dumps(native(base_report), indent=2, sort_keys=True, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        stream.write(f"source_status={base_report['status']}\n")
    print(
        json.dumps(
            native(
                {
                    "status": base_report["status"],
                    "requested": len(object_ids),
                    "returned": base_report.get("api", {}).get(
                        "returned_object_count", 0
                    ),
                    "missing": base_report.get("api", {}).get("missing_object_ids", []),
                    "rows": base_report.get("api", {}).get("returned_alert_rows", 0),
                    "error": base_report.get("error"),
                    "group_summary": base_report.get("group_summary", {}),
                }
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
