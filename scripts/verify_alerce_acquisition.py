"""Verify the production ALeRCE acquisition path without running DR24."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from acquire_external_source_evidence import _acquire_alerce


def main() -> int:
    output_root = ROOT / "reports" / "alerce_tap_diagnostic" / "production_acquisition"
    result_root = _acquire_alerce(
        ROOT / "configs" / "benchmarks",
        output_root,
        "alerce-tap-fix-e2e",
        45.0,
    )
    table_path = result_root / "response.tsv"
    query_path = result_root / "query.json"
    attempt_path = result_root / "query_attempt.json"
    evidence_path = result_root / "response.tsv.evidence.json"
    raw_path = result_root / "response.vot"

    frame = pd.read_csv(table_path, sep="\t", dtype={"oid": "string"})
    query = json.loads(query_path.read_text(encoding="utf-8"))
    attempt = json.loads(attempt_path.read_text(encoding="utf-8"))
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))

    assert len(frame) == 150, f"Expected 150 rows; received {len(frame)}"
    assert frame["oid"].nunique() == 150, "Expected 150 unique internal ALeRCE OIDs"
    assert frame["oid"].isna().sum() == 0, "Null OID found"
    assert frame["class_name"].notna().all(), "Null class name found"
    assert frame["probability"].between(0.0, 1.0).all(), "Invalid probability found"
    assert set(frame["classifier_name"]) == {"lc_classifier_BHRF_forced_phot"}
    assert set(frame["classifier_version"]) == {"2.2.0"}
    assert set(frame["sid"].astype(int)) == {0}
    assert set(frame["classifier_id"].astype(int)) == {5}
    assert attempt["status"] == "VALIDATED"
    assert attempt["row_count"] == 150
    assert attempt["unique_object_ids"] == 150
    assert raw_path.is_file() and raw_path.stat().st_size > 0
    assert query["source_id_namespace"].startswith("ALeRCE multi-survey internal")
    assert query["identity_mapping_to_dr24"].startswith("NOT_ESTABLISHED")
    assert evidence["row_count"] == 150

    report = {
        "status": "PASS",
        "acquisition_path": "production _acquire_alerce",
        "rows": len(frame),
        "unique_internal_oids": int(frame["oid"].nunique()),
        "classifier": sorted(frame["classifier_name"].unique().tolist()),
        "classifier_version": sorted(frame["classifier_version"].unique().tolist()),
        "survey_ids": sorted(frame["sid"].astype(int).unique().tolist()),
        "classifier_ids": sorted(frame["classifier_id"].astype(int).unique().tolist()),
        "response_sha256": query["response_sha256"],
        "raw_votable_bytes": raw_path.stat().st_size,
        "attempt_status": attempt["status"],
        "identity_mapping_to_dr24": query["identity_mapping_to_dr24"],
        "evidence_manifest": str(evidence_path.relative_to(ROOT)),
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
