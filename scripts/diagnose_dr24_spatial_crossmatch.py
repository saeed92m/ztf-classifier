"""Cross-match a spatially stratified DR24 sample against ALeRCE ZTF TAP.

The probe includes a positive-control query against a known row from ztf.object.
It reports positional candidates only and never promotes them to an ID crosswalk.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
from hashlib import sha256
import json
from pathlib import Path
import sys

# Running this file as `python scripts/<name>.py` puts `scripts/`, not the
# repository root, at sys.path[0]. Add the root so sibling scripts can be
# imported consistently in CI and local execution.
_REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(_REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPOSITORY_ROOT))

import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u

from scripts.diagnose_dr24_alerce_crossmatch import (
    ENDPOINT,
    CrossmatchError,
    fetch_candidates,
    file_hash,
    find_pairs,
)

MAX_CANDIDATES = 100_000
CONE_RADIUS_DEG = 0.02


def build_multi_cone_query(dr24: pd.DataFrame, radius_deg: float = CONE_RADIUS_DEG) -> str:
    required = {"oid", "ra", "dec"}
    if not required.issubset(dr24.columns):
        raise CrossmatchError(f"DR24 input missing columns: {sorted(required - set(dr24.columns))}")
    if dr24.empty or dr24.oid.isna().any():
        raise CrossmatchError("Spatial DR24 sample is empty or has null identifiers")
    coords = SkyCoord(
        ra=pd.to_numeric(dr24.ra, errors="coerce").to_numpy() * u.deg,
        dec=pd.to_numeric(dr24.dec, errors="coerce").to_numpy() * u.deg,
    )
    if (
        not coords.ra.degree.size
        or not pd.Series(coords.ra.degree).map(lambda x: pd.notna(x) and abs(x) != float("inf")).all()
        or not pd.Series(coords.dec.degree).map(lambda x: pd.notna(x) and abs(x) != float("inf")).all()
    ):
        raise CrossmatchError("Spatial DR24 sample contains invalid coordinates")
    if radius_deg <= 0 or radius_deg > 0.1:
        raise CrossmatchError("Cone radius must be positive and no larger than 0.1 degree")
    clauses = [
        "1 = CONTAINS(POINT('ICRS', o.meanra, o.meandec), "
        f"CIRCLE('ICRS', {float(ra):.10f}, {float(dec):.10f}, {radius_deg:.6f}))"
        for ra, dec in zip(coords.ra.degree, coords.dec.degree)
    ]
    return (
        f"SELECT TOP {MAX_CANDIDATES + 1} o.oid, o.meanra, o.meandec "
        "FROM ztf.object AS o WHERE "
        + " OR ".join(f"({clause})" for clause in clauses)
        + " ORDER BY o.oid"
    )


def build_control_query() -> str:
    return "SELECT TOP 5 o.oid, o.meanra, o.meandec FROM ztf.object AS o ORDER BY o.oid"


def build_control_cone_query(ra: float, dec: float) -> str:
    return (
        "SELECT TOP 100 o.oid, o.meanra, o.meandec FROM ztf.object AS o "
        "WHERE 1 = CONTAINS(POINT('ICRS', o.meanra, o.meandec), "
        f"CIRCLE('ICRS', {ra:.10f}, {dec:.10f}, 0.01)) ORDER BY o.oid"
    )


def control_probe_status(control_rows: pd.DataFrame, cone_rows: pd.DataFrame) -> str:
    """Require the exact control object to be returned by its own cone query."""
    required = {"oid"}
    if not required.issubset(control_rows.columns) or not required.issubset(cone_rows.columns):
        return "CONTROL_SCHEMA_INVALID"
    if control_rows.empty:
        return "NO_CONTROL_ROWS"
    if cone_rows.empty:
        return "CONTROL_CONE_EMPTY"
    control_oid = str(control_rows.iloc[0].oid)
    cone_oids = cone_rows.oid.astype("string").dropna().astype(str)
    return "PASS" if control_oid in set(cone_oids) else "CONTROL_OBJECT_NOT_RETURNED"


def run(evidence_root: Path, timeout: float = 120.0, radius_deg: float = CONE_RADIUS_DEG) -> dict:
    dr_path = evidence_root / "ztf_dr24_spatial_sample" / "response.tsv"
    if not dr_path.is_file():
        raise CrossmatchError(f"Spatially stratified DR24 sample not found: {dr_path}")
    dr24 = pd.read_csv(dr_path, sep="\t", dtype={"oid": "string"})
    if dr24.oid.nunique() != len(dr24):
        raise CrossmatchError("Spatial DR24 sample contains duplicate OIDs")

    out = evidence_root / "alerce_spatial_crossmatch"
    out.mkdir(parents=True, exist_ok=True)

    control_query = build_control_query()
    control_rows = fetch_candidates(control_query, out / "control_top5.vot", timeout)
    control_cone_rows = pd.DataFrame(columns=["oid", "meanra", "meandec"])
    control_cone_query = None
    if not control_rows.empty:
        first = control_rows.iloc[0]
        control_cone_query = build_control_cone_query(float(first.meanra), float(first.meandec))
        control_cone_rows = fetch_candidates(
            control_cone_query, out / "control_cone.vot", timeout
        )

    query = build_multi_cone_query(dr24, radius_deg)
    candidates = fetch_candidates(query, out / "spatial_candidates.vot", timeout)
    pairs, counts = find_pairs(dr24, candidates)
    pairs_path = out / "candidate_pairs.tsv"
    pairs.to_csv(pairs_path, sep="\t", index=False, lineterminator="\n")
    query_path = out / "spatial_query.txt"
    query_path.write_text(query + "\n", encoding="utf-8")

    partition_manifest_path = evidence_root / "ztf_dr24_spatial_sample" / "spatial_partition_manifest.json"
    partition_manifest = json.loads(partition_manifest_path.read_text(encoding="utf-8"))
    summary = {
        "schema_version": "dr24-alerce-spatial-crossmatch-v1",
        "created_at": datetime.now(UTC).isoformat(),
        "dr24_input_sha256": file_hash(dr_path),
        "dr24_rows": int(len(dr24)),
        "dr24_unique_oids": int(dr24.oid.nunique()),
        "dr24_unique_healpix_partitions": int(partition_manifest["unique_healpix_partition_count"]),
        "dr24_available_partitions": int(partition_manifest["available_partition_count"]),
        "dr24_coordinate_bounds_deg": partition_manifest["coordinate_bounds_deg"],
        "alerce_endpoint": ENDPOINT,
        "alerce_table": "ztf.object",
        "control_probe": {
            "query_sha256": sha256(control_query.encode()).hexdigest(),
            "top5_rows": int(len(control_rows)),
            "first_control_oid": str(control_rows.iloc[0].oid) if not control_rows.empty else None,
            "cone_query_sha256": sha256(control_cone_query.encode()).hexdigest() if control_cone_query else None,
            "cone_rows": int(len(control_cone_rows)),
            "cone_contains_control_oid": (
                bool(not control_rows.empty and not control_cone_rows.empty
                     and str(control_rows.iloc[0].oid) in set(control_cone_rows.oid.astype("string").dropna().astype(str)))
            ),
            "status": control_probe_status(control_rows, control_cone_rows),
        },
        "spatial_query_sha256": sha256(query.encode()).hexdigest(),
        "alerce_candidate_rows": int(len(candidates)),
        "alerce_candidate_unique_oids": int(candidates.oid.nunique()),
        "candidate_pairs_sha256": file_hash(pairs_path),
        "candidate_pairs_file": pairs_path.name,
        "cone_radius_deg": radius_deg,
        "radius_results": counts,
        "identity_mapping_status": "NOT_ESTABLISHED",
        "interpretation": (
            "Spatially stratified diagnostic with an independent positive-control probe. "
            "Positional candidates are not a permanent source-ID crosswalk."
        ),
    }
    summary_path = out / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {
        "schema_version": "scientific-evidence-manifest-v1",
        "benchmark_id": "dr24_alerce_spatial_crossmatch",
        "source_id": "ALeRCE TAP ztf.object",
        "source_version": "live service; exact response pinned by SHA-256",
        "created_at": summary["created_at"],
        "artifacts": {
            "dr24_input": {"path": str(dr_path), "sha256": file_hash(dr_path)},
            "spatial_query": {"path": query_path.name, "sha256": file_hash(query_path)},
            "control_top5": {"path": "control_top5.vot", "sha256": file_hash(out / "control_top5.vot")},
            "control_cone": {
                "path": "control_cone.vot",
                "sha256": file_hash(out / "control_cone.vot") if (out / "control_cone.vot").exists() else None,
            },
            "spatial_candidates": {"path": "spatial_candidates.vot", "sha256": file_hash(out / "spatial_candidates.vot")},
            "candidate_pairs": {"path": pairs_path.name, "sha256": file_hash(pairs_path)},
            "summary": {"path": summary_path.name, "sha256": file_hash(summary_path)},
        },
        "identity_mapping_status": "NOT_ESTABLISHED",
    }
    (out / "evidence_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--cone-radius-deg", type=float, default=CONE_RADIUS_DEG)
    args = parser.parse_args()
    print(json.dumps(run(args.evidence_root, args.timeout, args.cone_radius_deg), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
