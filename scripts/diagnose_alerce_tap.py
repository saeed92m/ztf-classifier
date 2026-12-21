"""Run bounded, read-only ALeRCE TAP diagnostics without touching DR24 or models.

The report compares five small CSV probes with the production VOTable query.
It records HTTP status, response hashes, TAP QUERY_STATUS, parsed row counts,
column names, and a small set of public OIDs for reproducibility.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
import sys
from xml.etree import ElementTree

import pandas as pd
import requests
from astropy.io import votable

ENDPOINT = "https://tap.alerce.online/tap"
TIMEOUT_SECONDS = 45
PROBES = {
    "unfiltered": "SELECT TOP 5 oid, classifier_name FROM ztf.probability ORDER BY oid ASC",
    "classifier": (
        "SELECT TOP 5 oid, classifier_name FROM ztf.probability "
        "WHERE classifier_name = 'lc_classifier' ORDER BY oid ASC"
    ),
    "ranking": (
        "SELECT TOP 5 oid, classifier_name FROM ztf.probability "
        "WHERE ranking = 1 ORDER BY oid ASC"
    ),
    "oid_prefix": (
        "SELECT TOP 5 oid, classifier_name FROM ztf.probability "
        "WHERE oid LIKE 'ZTF%' ORDER BY oid ASC"
    ),
    "ztf_object": "SELECT TOP 5 oid FROM ztf.object ORDER BY oid ASC",
    "alerce_tap_probability": (
        "SELECT TOP 5 oid, classifier_name FROM alerce_tap.probability ORDER BY oid ASC"
    ),
    "alerce_tap_object": "SELECT TOP 5 oid FROM alerce_tap.object ORDER BY oid ASC",
    "tap_schema_probability_tables": (
        "SELECT TOP 20 schema_name, table_name FROM tap_schema.tables "
        "WHERE table_name = 'probability' ORDER BY schema_name"
    ),
    "alerce_tap_probability_all": "SELECT TOP 5 * FROM alerce_tap.probability",
    "alerce_tap_classifier_all": "SELECT TOP 5 * FROM alerce_tap.classifier",
    "alerce_tap_taxonomy_all": "SELECT TOP 5 * FROM alerce_tap.taxonomy",
    "alerce_tap_sid_lut_all": "SELECT TOP 5 * FROM alerce_tap.sid_lut",
    "alerce_tap_ztf_object_all": "SELECT TOP 5 * FROM alerce_tap.ztf_object",
    "alerce_tap_object_all": "SELECT TOP 5 * FROM alerce_tap.object",
    "alerce_tap_classifier_catalog": (
        "SELECT TOP 100 * FROM alerce_tap.classifier ORDER BY classifier_id"
    ),
    "alerce_tap_xmatch_all": "SELECT TOP 20 * FROM alerce_tap.xmatch",
    "alerce_tap_catalog_id_lut_all": "SELECT TOP 20 * FROM alerce_tap.catalog_id_lut",
    "alerce_tap_ztf_detection_all": "SELECT TOP 10 * FROM alerce_tap.ztf_detection",
    "alerce_tap_probability_join": (
        "SELECT TOP 20 p.oid, p.sid, p.classifier_id, c.classifier_name, "
        "c.classifier_version, p.classifier_version, p.class_id, t.class_name, "
        "p.probability, p.ranking, p.lastmjd "
        "FROM alerce_tap.probability AS p "
        "JOIN alerce_tap.classifier AS c ON p.classifier_id = c.classifier_id "
        "JOIN alerce_tap.taxonomy AS t ON p.classifier_id = t.classifier_id "
        "AND p.class_id = t.class_id WHERE p.sid = 0 AND p.ranking = 1 "
        "ORDER BY p.oid ASC"
    ),
    "alerce_tap_lc_classifier_primary_1000": (
        "SELECT TOP 1000 p.oid, t.class_name, p.probability, c.classifier_name, "
        "c.classifier_version, p.sid, p.classifier_id, "
        "p.classifier_version AS classifier_version_id, p.class_id, p.lastmjd "
        "FROM alerce_tap.probability AS p "
        "JOIN alerce_tap.classifier AS c ON p.classifier_id = c.classifier_id "
        "JOIN alerce_tap.taxonomy AS t ON p.classifier_id = t.classifier_id "
        "AND p.class_id = t.class_id WHERE p.sid = 0 AND p.classifier_id = 5 "
        "AND p.ranking = 1 ORDER BY p.oid ASC, p.classifier_version DESC"
    ),
    "alerce_tap_classifier5_taxonomy": (
        "SELECT * FROM alerce_tap.taxonomy WHERE classifier_id = 5 "
        "ORDER BY taxonomy_order"
    ),
    "production_filter": (
        "SELECT TOP 5 oid, class_name, probability, classifier_name, classifier_version "
        "FROM ztf.probability WHERE classifier_name = 'lc_classifier' "
        "AND ranking = 1 AND oid LIKE 'ZTF%' "
        "ORDER BY oid ASC, classifier_version DESC"
    ),
}


def request_tap(query: str, output: Path, fmt: str) -> dict:
    response = requests.post(
        ENDPOINT.rstrip("/") + "/sync",
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": query},
        timeout=TIMEOUT_SECONDS,
        headers={"User-Agent": "ztf-classifier-alerce-tap-diagnostic/1.0"},
    )
    payload = response.content
    suffix = "vot" if fmt == "votable" else "csv"
    output.write_bytes(payload)
    result = {
        "format": fmt,
        "http_status": response.status_code,
        "content_type": response.headers.get("Content-Type"),
        "response_bytes": len(payload),
        "response_sha256": hashlib.sha256(payload).hexdigest(),
        "response_file": output.name,
        "query": query,
    }
    if response.status_code >= 400:
        result["error"] = "HTTP error: " + " ".join(response.text.split())[:1000]
        return result

    if fmt == "csv":
        frame = pd.read_csv(BytesIO(payload))
        frame.columns = [str(column).lower() for column in frame.columns]
        result.update(
            row_count=len(frame),
            columns=list(frame.columns),
            sample_oids=frame["oid"].astype(str).head(5).tolist()
            if "oid" in frame.columns
            else [],
        )
        return result

    root = ElementTree.fromstring(payload)
    query_status = [
        {
            "value": item.attrib.get("value"),
            "text": " ".join((item.text or "").split()),
        }
        for item in root.iter()
        if item.tag.rsplit("}", 1)[-1].upper() == "INFO"
        and item.attrib.get("name", "").upper() == "QUERY_STATUS"
    ]
    resource = votable.parse(BytesIO(payload))
    table = resource.get_first_table()
    array = table.array
    frame = table.to_table(use_names_over_ids=True).to_pandas()
    frame.columns = [str(column).lower() for column in frame.columns]
    result.update(
        query_status=query_status,
        row_count=len(frame),
        table_array_rows=0 if array is None else len(array),
        columns=list(frame.columns),
        sample_oids=frame["oid"].astype(str).head(5).tolist()
        if "oid" in frame.columns
        else [],
    )
    return result


def main() -> int:
    output = Path(sys.argv[1] if len(sys.argv) > 1 else "alerce-tap-diagnostic")
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for name, query in PROBES.items():
        results.append(
            {
                "probe": name,
                "result": request_tap(query, output / f"{name}.csv", "csv"),
            }
        )

    production_query = PROBES["production_filter"]
    results.append(
        {
            "probe": "production_filter_votable",
            "result": request_tap(
                production_query, output / "production_filter.vot", "votable"
            ),
        }
    )
    report = {
        "schema_version": "alerce-tap-diagnostic-v1",
        "retrieved_at": datetime.now(UTC).isoformat(),
        "endpoint": ENDPOINT,
        "timeout_seconds": TIMEOUT_SECONDS,
        "read_only": True,
        "max_rows_per_probe": 5,
        "results": results,
    }
    report_path = output / "report.json"
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
