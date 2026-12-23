"""Conservative positional cross-match diagnostic for DR24 and ALeRCE.

This records candidate associations. It does not establish a permanent ID crosswalk.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from xml.etree import ElementTree

import astropy.units as u
from astropy.coordinates import SkyCoord, search_around_sky
from astropy.io import votable
import numpy as np
import pandas as pd
import requests

ENDPOINT = "https://tap.alerce.online/tap"
MAX_CANDIDATES = 100_000
RADII_ARCSEC = (1.0, 2.0, 3.0)


class CrossmatchError(RuntimeError):
    """Raised when source data cannot support a reproducible diagnostic."""


def file_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def build_query(dr24: pd.DataFrame) -> str:
    required = {"oid", "ra", "dec"}
    if not required.issubset(dr24.columns):
        raise CrossmatchError(f"DR24 input missing columns: {sorted(required - set(dr24.columns))}")
    ra = pd.to_numeric(dr24.ra, errors="coerce").to_numpy(dtype=float)
    dec = pd.to_numeric(dr24.dec, errors="coerce").to_numpy(dtype=float)
    if len(dr24) == 0 or not np.isfinite(ra).all() or not np.isfinite(dec).all():
        raise CrossmatchError("DR24 input is empty or has invalid coordinates")
    dec_margin = 0.02
    ra_margin = dec_margin / max(float(np.cos(np.deg2rad(np.mean(dec)))), 0.1)
    r0, r1 = max(0.0, float(ra.min()) - ra_margin), min(360.0, float(ra.max()) + ra_margin)
    d0, d1 = max(-90.0, float(dec.min()) - dec_margin), min(90.0, float(dec.max()) + dec_margin)
    return (
        f"SELECT TOP {MAX_CANDIDATES + 1} o.oid, o.meanra, o.meandec "
        "FROM ztf.object AS o "
        f"WHERE o.meanra BETWEEN {r0:.10f} AND {r1:.10f} "
        f"AND o.meandec BETWEEN {d0:.10f} AND {d1:.10f} ORDER BY o.oid"
    )


def fetch_candidates(query: str, raw_path: Path, timeout: float) -> pd.DataFrame:
    response = requests.post(
        ENDPOINT + "/sync",
        data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "votable", "QUERY": query},
        timeout=timeout,
        headers={"User-Agent": "ztf-classifier-positional-crossmatch/0.1"},
    )
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_bytes(response.content)
    response.raise_for_status()
    try:
        xml_root = ElementTree.fromstring(response.content)
    except ElementTree.ParseError:
        xml_root = None
    if xml_root is not None:
        for element in xml_root.iter():
            local_name = element.tag.rsplit("}", 1)[-1].upper()
            if local_name == "INFO" and element.attrib.get("name", "").upper() == "QUERY_STATUS":
                status = element.attrib.get("value", "").strip().upper()
                if status != "OK":
                    detail = " ".join((element.text or "").split())
                    raise CrossmatchError(
                        f"ALeRCE TAP QUERY_STATUS={status or 'MISSING'}: {detail[:1000]}"
                    )
    try:
        table = votable.parse(BytesIO(response.content)).get_first_table().to_table(use_names_over_ids=True)
        frame = table.to_pandas()
    except Exception as exc:
        raise CrossmatchError(f"ALeRCE TAP response could not be parsed: {exc}") from exc
    frame.columns = [str(c).lower() for c in frame.columns]
    expected = {"oid", "meanra", "meandec"}
    if expected - set(frame.columns):
        raise CrossmatchError(f"ALeRCE response missing columns: {sorted(expected - set(frame.columns))}")
    if len(frame) > MAX_CANDIDATES:
        raise CrossmatchError(f"ALeRCE candidate row count is truncated: {len(frame)}")
    if frame[list(expected)].isna().any().any():
        raise CrossmatchError("ALeRCE identifiers or coordinates contain null values")
    if frame.duplicated(["oid"]).any():
        raise CrossmatchError("ALeRCE ZTF response contains duplicate object identifiers")
    frame["meanra"] = pd.to_numeric(frame.meanra, errors="coerce")
    frame["meandec"] = pd.to_numeric(frame.meandec, errors="coerce")
    if not np.isfinite(frame[["meanra", "meandec"]].to_numpy(dtype=float)).all():
        raise CrossmatchError("ALeRCE coordinates contain non-finite values")
    frame["oid"] = frame.oid.astype("string")
    return frame.sort_values(["oid"], kind="mergesort").reset_index(drop=True)


def find_pairs(dr24: pd.DataFrame, alerce: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    if len(alerce) == 0:
        pairs = pd.DataFrame(columns=["dr24_oid", "alerce_oid", "separation_arcsec"])
        zero = {
            "candidate_pairs": 0,
            "dr24_objects_with_candidate": 0,
            "alerce_objects_with_candidate": 0,
            "unambiguous_one_to_one_pairs": 0,
            "dr24_objects_with_multiple_candidates": 0,
            "alerce_objects_with_multiple_candidates": 0,
        }
        return pairs, {f"{radius:.1f}_arcsec": dict(zero) for radius in RADII_ARCSEC}
    dc = SkyCoord(ra=dr24.ra.to_numpy(dtype=float) * u.deg, dec=dr24.dec.to_numpy(dtype=float) * u.deg)
    ac = SkyCoord(ra=alerce.meanra.to_numpy(dtype=float) * u.deg, dec=alerce.meandec.to_numpy(dtype=float) * u.deg)
    # Module function returns indices into the first (DR24) and second (ALeRCE) arrays.
    di, ai, sep, _ = search_around_sky(dc, ac, 3.0 * u.arcsec)
    pairs = pd.DataFrame({
        "dr24_oid": dr24.iloc[di].oid.astype(str).to_numpy(),
        "alerce_oid": alerce.iloc[ai].oid.astype(str).to_numpy(),
        "separation_arcsec": sep.to_value(u.arcsec),
    })
    results = {}
    for radius in RADII_ARCSEC:
        within = pairs[pairs.separation_arcsec <= radius]
        nd = within.groupby("dr24_oid").alerce_oid.nunique()
        na = within.groupby("alerce_oid").dr24_oid.nunique()
        unique = within[
            within.dr24_oid.map(nd).eq(1) & within.alerce_oid.map(na).eq(1)
        ]
        results[f"{radius:.1f}_arcsec"] = {
            "candidate_pairs": int(len(within)),
            "dr24_objects_with_candidate": int(within.dr24_oid.nunique()),
            "alerce_objects_with_candidate": int(within.alerce_oid.nunique()),
            "unambiguous_one_to_one_pairs": int(len(unique)),
            "dr24_objects_with_multiple_candidates": int((nd > 1).sum()),
            "alerce_objects_with_multiple_candidates": int((na > 1).sum()),
        }
    if not pairs.empty:
        pairs = pairs.sort_values(["dr24_oid", "separation_arcsec", "alerce_oid"], kind="mergesort")
    return pairs.reset_index(drop=True), results


def run(root: Path, timeout: float = 120.0) -> dict:
    dr_path = root / "ztf_dr24_source_subset" / "response.tsv"
    if not dr_path.is_file():
        raise CrossmatchError(f"DR24 evidence not found: {dr_path}")
    dr24 = pd.read_csv(dr_path, sep="\t", dtype={"oid": "string"})
    query = build_query(dr24)
    out = root / "alerce_positional_crossmatch"
    out.mkdir(parents=True, exist_ok=True)
    raw_path = out / "response.vot"
    candidates = fetch_candidates(query, raw_path, timeout)
    pairs, counts = find_pairs(dr24, candidates)
    pairs_path = out / "candidate_pairs_within_3arcsec.tsv"
    pairs.to_csv(pairs_path, sep="\t", index=False, lineterminator="\n")
    query_path = out / "query.txt"
    query_path.write_text(query + "\n", encoding="utf-8")
    summary = {
        "schema_version": "dr24-alerce-positional-crossmatch-v1",
        "created_at": datetime.now(UTC).isoformat(),
        "dr24_input_sha256": file_hash(dr_path),
        "dr24_rows": int(len(dr24)),
        "dr24_unique_oids": int(dr24.oid.nunique()),
        "alerce_endpoint": ENDPOINT,
        "alerce_table": "ztf.object",
        "alerce_candidate_rows": int(len(candidates)),
        "alerce_candidate_unique_oids": int(candidates.oid.nunique()),
        "query_sha256": sha256(query.encode()).hexdigest(),
        "raw_votable_sha256": file_hash(raw_path),
        "candidate_pairs_sha256": file_hash(pairs_path),
        "candidate_pairs_file": pairs_path.name,
        "method": "spherical positional search; mutual one-to-one requirement",
        "radii_arcsec": list(RADII_ARCSEC),
        "radius_results": counts,
        "identity_mapping_status": "NOT_ESTABLISHED",
        "interpretation": "Positional candidates only; radius choice and astrometric systematics require scientific review.",
    }
    summary_path = out / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest = {
        "schema_version": "scientific-evidence-manifest-v1",
        "benchmark_id": "dr24_alerce_positional_crossmatch",
        "source_id": "ALeRCE TAP ztf.object",
        "source_version": "live service; exact response pinned by SHA-256",
        "code_version": os.environ.get("GITHUB_SHA", "local-unpinned"),
        "created_at": summary["created_at"],
        "artifacts": {
            "dr24_input": {"path": str(dr_path), "sha256": file_hash(dr_path)},
            "query": {"path": query_path.name, "sha256": file_hash(query_path)},
            "raw_votable": {"path": raw_path.name, "sha256": file_hash(raw_path)},
            "candidate_pairs": {"path": pairs_path.name, "sha256": file_hash(pairs_path)},
            "summary": {"path": summary_path.name, "sha256": file_hash(summary_path)},
        },
        "identity_mapping_status": "NOT_ESTABLISHED",
    }
    (out / "evidence_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    summary["summary_sha256"] = file_hash(summary_path)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=120.0)
    args = parser.parse_args()
    print(json.dumps(run(args.evidence_root, args.timeout), indent=2, sort_keys=True))
