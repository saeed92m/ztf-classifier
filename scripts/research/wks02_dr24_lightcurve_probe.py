"""Bounded, research-only DR24 Lightcurves probe for WKS-02 candidates."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DR24_LIGHTCURVES_HATS = "s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats"
LIGHTCURVE_COLUMNS = [
    "objectid",
    "objra",
    "objdec",
    "filterid",
    "fieldid",
    "rcid",
    "nepochs",
    "lightcurve",
]
NESTED_COLUMNS = ["hmjd", "mag", "magerr", "clrcoeff", "catflags"]
FILTER_NAMES = {1: "g", 2: "r", 3: "i"}
MAX_PROBE_OIDS = 10


def angular_separation_arcsec(
    ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float
) -> float:
    """Return great-circle angular separation in arcseconds."""
    ra1, dec1, ra2, dec2 = map(math.radians, (ra1_deg, dec1_deg, ra2_deg, dec2_deg))
    delta_ra = ra2 - ra1
    delta_dec = dec2 - dec1
    value = (
        math.sin(delta_dec / 2) ** 2
        + math.cos(dec1) * math.cos(dec2) * math.sin(delta_ra / 2) ** 2
    )
    return math.degrees(2 * math.asin(math.sqrt(min(1.0, value)))) * 3600


def select_probe_candidates(
    candidates: pd.DataFrame,
    per_source: list[dict[str, Any]],
    *,
    max_oids: int = MAX_PROBE_OIDS,
    selection_mode: str = "diverse_sources",
) -> list[dict[str, Any]]:
    """Select a deterministic OID sample for source diversity or same-filter grouping."""
    if max_oids < 1 or max_oids > MAX_PROBE_OIDS:
        raise ValueError(f"max_oids must be between 1 and {MAX_PROBE_OIDS}.")

    required = {
        "source_id",
        "source_class",
        "source_bands",
        "source_ra_j2000_deg",
        "source_dec_j2000_deg",
        "dr24_oid",
        "dr24_ra_deg",
        "dr24_dec_deg",
        "ngoodobsrel",
        "filtercode",
        "separation_arcsec",
        "within_1_arcsec",
    }
    missing = required - set(candidates.columns)
    if missing:
        raise ValueError(
            "Candidate CSV is missing columns: " + ", ".join(sorted(missing))
        )

    eligible = candidates.loc[
        candidates["within_1_arcsec"].astype(bool)
        & pd.to_numeric(candidates["ngoodobsrel"], errors="coerce").gt(0)
        & candidates["filtercode"].astype("string").str.lower().isin({"zg", "zr"})
    ].copy()
    if eligible.empty:
        return []

    eligible["dr24_oid"] = pd.to_numeric(eligible["dr24_oid"], errors="raise").astype(
        "int64"
    )
    eligible = eligible.sort_values(
        ["source_id", "separation_arcsec", "dr24_oid"],
        kind="stable",
    )

    statuses = {item["source_id"]: item["candidate_status"] for item in per_source}
    priority = {
        "SINGLE_CANDIDATE_WITHIN_1_ARCSEC": 0,
        "ONE_WITHIN_1_PLUS_OTHERS_WITHIN_10_ARCSEC": 1,
        "MULTIPLE_CANDIDATES_WITHIN_1_ARCSEC": 2,
    }
    source_ids = sorted(
        eligible["source_id"].unique(),
        key=lambda source_id: (
            priority.get(statuses.get(source_id, ""), 3),
            source_id,
        ),
    )

    selected: list[dict[str, Any]] = []
    selected_oids: set[int] = set()
    grouped = {
        source_id: group.to_dict(orient="records")
        for source_id, group in eligible.groupby("source_id", sort=False)
    }

    if selection_mode == "same_filter_pairs":
        selected_pairs: list[dict[str, Any]] = []
        for source_id in sorted(grouped):
            by_filter: dict[str, list[dict[str, Any]]] = {}
            for item in grouped[source_id]:
                by_filter.setdefault(str(item["filtercode"]).lower(), []).append(item)
            pair = next(
                (
                    by_filter[filtercode][:2]
                    for filtercode in sorted(by_filter)
                    if len(by_filter[filtercode]) >= 2
                ),
                None,
            )
            if pair is None:
                continue
            selected_pairs.extend(pair)
            if len(selected_pairs) >= max_oids:
                return selected_pairs[:max_oids]
        return selected_pairs[:max_oids]

    if selection_mode != "diverse_sources":
        raise ValueError(f"Unsupported selection mode: {selection_mode}")

    # First pass: one close OID per source, prioritizing distinct match states.
    for source_id in source_ids:
        for item in grouped[source_id]:
            oid = int(item["dr24_oid"])
            if oid not in selected_oids:
                selected.append(item)
                selected_oids.add(oid)
                break
        if len(selected) >= max_oids:
            return selected[:max_oids]

    # Second pass: add a second OID for ambiguous sources where capacity remains.
    for source_id in source_ids:
        for item in grouped[source_id][1:]:
            oid = int(item["dr24_oid"])
            if oid not in selected_oids:
                selected.append(item)
                selected_oids.add(oid)
                break
        if len(selected) >= max_oids:
            break

    return selected[:max_oids]


def canonical_lightcurve_sha256(lightcurve: pd.DataFrame) -> str:
    """Hash a stable, sorted CSV representation of one raw DR24 light curve."""
    missing = set(NESTED_COLUMNS) - set(lightcurve.columns)
    if missing:
        raise ValueError(
            "DR24 lightcurve is missing columns: " + ", ".join(sorted(missing))
        )
    canonical = lightcurve[NESTED_COLUMNS].copy()
    canonical = canonical.sort_values(NESTED_COLUMNS, kind="stable")
    payload = canonical.to_csv(
        index=False,
        float_format="%.17g",
        lineterminator="\n",
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def summarize_lightcurve(
    lightcurve: pd.DataFrame,
    *,
    nepochs: int,
) -> dict[str, Any]:
    """Summarize raw epoch quality without modifying or filtering source rows."""
    missing = set(NESTED_COLUMNS) - set(lightcurve.columns)
    if missing:
        raise ValueError(
            "DR24 lightcurve is missing columns: " + ", ".join(sorted(missing))
        )

    frame = lightcurve[NESTED_COLUMNS].copy()
    for column in NESTED_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    hmjd = frame["hmjd"]
    mag = frame["mag"]
    magerr = frame["magerr"]
    catflags = frame["catflags"]
    valid_flags = (
        catflags.notna()
        & np.isfinite(catflags)
        & catflags.ge(0)
        & catflags.mod(1).eq(0)
    )
    good = (
        np.isfinite(hmjd)
        & np.isfinite(mag)
        & np.isfinite(magerr)
        & magerr.gt(0)
        & valid_flags
        & catflags.eq(0)
    )

    finite_hmjd = hmjd[np.isfinite(hmjd)]
    finite_magerr = magerr[np.isfinite(magerr) & magerr.gt(0)]
    row_count = len(frame)

    return {
        "retrieved_epoch_count": row_count,
        "nepochs_metadata": nepochs,
        "nepoch_count_matches_metadata": row_count == int(nepochs),
        "finite_hmjd_count": int(np.isfinite(hmjd).sum()),
        "finite_mag_count": int(np.isfinite(mag).sum()),
        "positive_finite_magerr_count": int((np.isfinite(magerr) & magerr.gt(0)).sum()),
        "valid_catflags_count": int(valid_flags.sum()),
        "catflags_zero_count": int((valid_flags & catflags.eq(0)).sum()),
        "catflags_nonzero_count": int((valid_flags & catflags.ne(0)).sum()),
        "good_epoch_count": int(good.sum()),
        "hmjd_min": float(finite_hmjd.min()) if not finite_hmjd.empty else None,
        "hmjd_max": float(finite_hmjd.max()) if not finite_hmjd.empty else None,
        "median_positive_magerr": (
            float(finite_magerr.median()) if not finite_magerr.empty else None
        ),
        "raw_lightcurve_sha256": canonical_lightcurve_sha256(frame),
    }


def run_probe(
    candidate_csv: Path,
    audit_json: Path,
    output_dir: Path,
    *,
    max_oids: int = MAX_PROBE_OIDS,
    selection_mode: str = "diverse_sources",
    output_prefix: str = "wks02_leaves_dr24_lightcurve_probe",
) -> dict[str, Any]:
    """Retrieve a small OID sample by the official DR24 Lightcurves index."""
    candidates = pd.read_csv(candidate_csv)
    audit = json.loads(audit_json.read_text(encoding="utf-8"))
    match = audit.get("dr24_match", {})
    if match.get("status") != "CANDIDATE_SEARCH_COMPLETED":
        raise RuntimeError("The DR24 Objects Table candidate search is not complete.")
    if match.get("query_error_count") != 0:
        raise RuntimeError("The DR24 Objects Table candidate search has query errors.")

    quality_candidate_mask = candidates["within_1_arcsec"].astype(bool) & pd.to_numeric(
        candidates["ngoodobsrel"], errors="coerce"
    ).gt(0)
    filtercode = candidates["filtercode"].astype("string").str.lower()
    eligible_g_r_candidate_count = int(
        (quality_candidate_mask & filtercode.isin({"zg", "zr"})).sum()
    )
    excluded_i_band_candidate_count = int(
        (quality_candidate_mask & filtercode.eq("zi")).sum()
    )
    if not output_prefix or any(
        character not in "abcdefghijklmnopqrstuvwxyz0123456789_"
        for character in output_prefix
    ):
        raise ValueError(
            "output_prefix must contain lowercase letters, digits or underscores."
        )
    selected = select_probe_candidates(
        candidates,
        match.get("per_source", []),
        max_oids=max_oids,
        selection_mode=selection_mode,
    )
    requested_oids = sorted({int(item["dr24_oid"]) for item in selected})
    if not requested_oids:
        raise RuntimeError(
            "No close, positive-quality DR24 OID candidates are available."
        )

    try:
        import lsdb
    except ImportError as exc:
        raise RuntimeError(
            "DR24 Lightcurves retrieval requires lsdb and s3fs."
        ) from exc

    catalog = lsdb.open_catalog(
        DR24_LIGHTCURVES_HATS,
        columns=LIGHTCURVE_COLUMNS,
    )
    collection = catalog.hc_collection
    if collection is None:
        raise RuntimeError(
            "The DR24 Lightcurves HATS collection metadata did not load."
        )
    indexes = collection.all_indexes
    if "objectid" not in indexes:
        raise RuntimeError("The DR24 Lightcurves HATS objectid index is unavailable.")

    result = catalog.id_search(values={"objectid": requested_oids}).compute()
    returned_oids: set[int] = set()
    candidate_by_oid: dict[int, list[dict[str, Any]]] = {}
    for item in selected:
        candidate_by_oid.setdefault(int(item["dr24_oid"]), []).append(item)
    records: list[dict[str, Any]] = []

    for _, row in result.iterrows():
        oid = int(row["objectid"])
        if oid not in candidate_by_oid:
            raise RuntimeError(f"DR24 returned an unrequested OID: {oid}")
        returned_oids.add(oid)
        lightcurve = row["lightcurve"]
        if not isinstance(lightcurve, pd.DataFrame):
            lightcurve = pd.DataFrame(lightcurve)

        summary = summarize_lightcurve(
            lightcurve,
            nepochs=int(row["nepochs"]),
        )
        objra = float(row["objra"])
        objdec = float(row["objdec"])
        for candidate in candidate_by_oid[oid]:
            source_separation = angular_separation_arcsec(
                float(candidate["source_ra_j2000_deg"]),
                float(candidate["source_dec_j2000_deg"]),
                objra,
                objdec,
            )
            records.append(
                {
                    "source_id": candidate["source_id"],
                    "source_class": candidate["source_class"],
                    "source_bands": candidate["source_bands"],
                    "source_ra_j2000_deg": float(candidate["source_ra_j2000_deg"]),
                    "source_dec_j2000_deg": float(candidate["source_dec_j2000_deg"]),
                    "dr24_oid": oid,
                    "filterid": int(row["filterid"]),
                    "filter": FILTER_NAMES.get(int(row["filterid"]), "unknown"),
                    "fieldid": int(row["fieldid"]),
                    "rcid": int(row["rcid"]),
                    "objra": objra,
                    "objdec": objdec,
                    "objects_table_separation_arcsec": float(
                        candidate["separation_arcsec"]
                    ),
                    "lightcurve_position_separation_arcsec": source_separation,
                    "objects_table_ngoodobsrel": int(candidate["ngoodobsrel"]),
                    "objects_table_filtercode": str(candidate["filtercode"]).lower(),
                    "identity_confirmed": False,
                    **summary,
                }
            )

    returned_oids_ordered = sorted(returned_oids)
    missing_oids = sorted(set(requested_oids) - returned_oids)
    records.sort(key=lambda item: (item["source_id"], item["dr24_oid"]))

    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / f"{output_prefix}.csv"
    pd.DataFrame(records).to_csv(csv_path, index=False)

    manifest = {
        "schema_version": "wks02-dr24-lightcurve-probe-v1",
        "status": (
            "LIGHTCURVES_RETRIEVED" if not missing_oids else "PARTIAL_MISSING_OIDS"
        ),
        "source": "IRSA ZTF DR24 Lightcurves HATS",
        "catalog_path": DR24_LIGHTCURVES_HATS,
        "lookup_index": "objectid",
        "selection_mode": selection_mode,
        "selection_policy": (
            "Within 1 arcsec and ngoodobsrel > 0, with filtercode in {zg, zr}; "
            "select two OIDs from the same filter for each eligible source."
            if selection_mode == "same_filter_pairs"
            else (
                "Within 1 arcsec, ngoodobsrel > 0, and Objects Table filtercode "
                "in {zg, zr}; one OID per source before a second OID per "
                "ambiguous source; deterministic status priority."
            )
        ),
        "eligible_g_r_candidate_count": eligible_g_r_candidate_count,
        "excluded_i_band_candidate_count": excluded_i_band_candidate_count,
        "selected_filtercode_counts": {
            str(key): int(value)
            for key, value in (
                pd.Series([str(item["filtercode"]).lower() for item in selected])
                .value_counts()
                .items()
            )
        },
        "requested_oid_count": len(requested_oids),
        "returned_oid_count": len(returned_oids),
        "missing_oid_count": len(missing_oids),
        "query_error_count": 0,
        "requested_oids": requested_oids,
        "returned_oids": returned_oids_ordered,
        "missing_oids": missing_oids,
        "identity_confirmed": False,
        "records": records,
        "csv_file": csv_path.name,
        "limitations": [
            "This is a bounded diagnostic retrieval, not a representative sample.",
            "ZTF OIDs are per filter, field and quadrant; multiple OIDs may belong to one astrophysical source.",
            "J2000 source-designation coordinates were not propagated for proper motion.",
            "A positional candidate and a retrieved light curve do not independently confirm physical identity.",
            "Raw lightcurve rows are summarized and hashed but are not included in the artifact.",
            "No model training, calibration, anomaly detection or production ingestion is performed.",
        ],
    }
    json_path = output_dir / f"{output_prefix}.json"
    json_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-csv", type=Path, required=True)
    parser.add_argument("--audit-json", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-oids", type=int, default=MAX_PROBE_OIDS)
    parser.add_argument(
        "--selection-mode",
        choices=("diverse_sources", "same_filter_pairs"),
        default="diverse_sources",
    )
    parser.add_argument(
        "--output-prefix",
        default="wks02_leaves_dr24_lightcurve_probe",
    )
    args = parser.parse_args()
    if args.max_oids < 1 or args.max_oids > MAX_PROBE_OIDS:
        parser.error(f"--max-oids must be between 1 and {MAX_PROBE_OIDS}")
    run_probe(
        args.candidate_csv,
        args.audit_json,
        args.output_dir,
        max_oids=args.max_oids,
        selection_mode=args.selection_mode,
        output_prefix=args.output_prefix,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
