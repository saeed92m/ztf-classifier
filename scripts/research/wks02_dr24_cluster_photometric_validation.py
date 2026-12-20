#!/usr/bin/env python3
"""Photometric consistency audit for candidate DR24 OID clusters.

The input clusters are positional candidates only. This script retrieves a
bounded set of DR24 light curves, computes reproducible summaries and pairwise
diagnostics, and does not declare physical identity or training approval.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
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
MAX_OIDS = 500


def angular_separation_arcsec(
    ra1: float, dec1: float, ra2: float, dec2: float
) -> float:
    ra1, dec1, ra2, dec2 = map(math.radians, (ra1, dec1, ra2, dec2))
    dra = ra2 - ra1
    ddec = dec2 - dec1
    value = (
        math.sin(ddec / 2) ** 2
        + math.cos(dec1) * math.cos(dec2) * math.sin(dra / 2) ** 2
    )
    return math.degrees(2 * math.asin(math.sqrt(min(1.0, value)))) * 3600.0


def canonical_lightcurve_sha256(frame: pd.DataFrame) -> str:
    missing = set(NESTED_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Light curve lacks columns: {sorted(missing)}")
    canonical = frame[NESTED_COLUMNS].copy().sort_values(NESTED_COLUMNS, kind="stable")
    payload = canonical.to_csv(
        index=False, float_format="%.17g", lineterminator="\n"
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def summarize_lightcurve(frame: pd.DataFrame, nepochs: int) -> dict[str, Any]:
    missing = set(NESTED_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Light curve lacks columns: {sorted(missing)}")
    data = frame[NESTED_COLUMNS].copy()
    for col in NESTED_COLUMNS:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    flags = data["catflags"]
    valid_flags = flags.notna() & np.isfinite(flags) & flags.ge(0) & flags.mod(1).eq(0)
    good = (
        np.isfinite(data["hmjd"])
        & np.isfinite(data["mag"])
        & np.isfinite(data["magerr"])
        & data["magerr"].gt(0)
        & valid_flags
        & flags.eq(0)
    )
    good_data = data.loc[good]
    mags = good_data["mag"].to_numpy(dtype=float)
    if len(mags):
        median_mag = float(np.median(mags))
        mad_mag = float(np.median(np.abs(mags - median_mag)))
        p95_p05 = float(np.percentile(mags, 95) - np.percentile(mags, 5))
        std_mag = float(np.std(mags, ddof=1)) if len(mags) > 1 else 0.0
    else:
        median_mag = mad_mag = p95_p05 = std_mag = None
    good_hmjd = good_data["hmjd"]
    good_err = good_data["magerr"]
    finite_hmjd = data["hmjd"][np.isfinite(data["hmjd"])]
    return {
        "retrieved_epoch_count": int(len(data)),
        "nepochs_metadata": int(nepochs),
        "nepoch_count_matches_metadata": len(data) == int(nepochs),
        "good_epoch_count": int(good.sum()),
        "catflags_zero_count": int((valid_flags & flags.eq(0)).sum()),
        "median_mag_good": median_mag,
        "mad_mag_good": mad_mag,
        "p95_p05_mag_good": p95_p05,
        "std_mag_good": std_mag,
        "median_magerr_good": float(good_err.median()) if len(good_err) else None,
        "hmjd_min_good": float(good_hmjd.min()) if len(good_hmjd) else None,
        "hmjd_max_good": float(good_hmjd.max()) if len(good_hmjd) else None,
        "hmjd_min_all": float(finite_hmjd.min()) if len(finite_hmjd) else None,
        "hmjd_max_all": float(finite_hmjd.max()) if len(finite_hmjd) else None,
        "raw_lightcurve_sha256": canonical_lightcurve_sha256(data),
    }


def _read_candidates(source_dir: Path, cluster_dir: Path) -> pd.DataFrame:
    cluster_map = pd.read_csv(
        cluster_dir / "wks02_leaves_dr24_position_cluster_oid_map.csv",
        dtype={"source_id": str, "dr24_oid": str},
    )
    candidate_frames = []
    inputs = [
        ("100_object", source_dir / "wks02_leaves_dr24_oid_candidates.csv"),
        (
            "90_class_stratified",
            source_dir / "stratified/wks02_leaves_dr24_oid_candidates.csv",
        ),
    ]
    for sample, path in inputs:
        frame = pd.read_csv(path, dtype={"source_id": str, "dr24_oid": str})
        frame["sample"] = sample
        candidate_frames.append(frame)
    candidates = pd.concat(candidate_frames, ignore_index=True)
    selected_map = cluster_map[
        cluster_map["canonical_position_cluster_sha256"].fillna("").astype(str).ne("")
    ].copy()
    merged = selected_map.merge(
        candidates,
        on=["sample", "source_id", "dr24_oid"],
        how="left",
        suffixes=("_cluster", ""),
        validate="one_to_one",
    )
    required = [
        "source_class",
        "source_bands",
        "source_ra_j2000_deg",
        "source_dec_j2000_deg",
        "dr24_ra_deg",
        "dr24_dec_deg",
        "ngoodobsrel",
        "filtercode",
        "separation_arcsec",
    ]
    if merged[required].isna().any().any():
        raise ValueError(
            "Position-cluster OID map did not fully join to candidate metadata."
        )
    if merged["shared_oid_candidate"].astype(str).str.lower().isin({"true", "1"}).any():
        raise ValueError("A shared OID entered a canonical position cluster.")
    oid_sources = merged.groupby("dr24_oid")["source_id"].nunique()
    if (oid_sources > 1).any():
        raise ValueError("One DR24 OID maps to multiple external source IDs.")
    if merged["dr24_oid"].duplicated().any():
        raise ValueError("Duplicate DR24 OIDs remain after candidate-cluster join.")
    return merged.sort_values(
        ["sample", "source_id", "filtercode", "dr24_oid"], kind="stable"
    )


def pairwise_same_filter(records: list[dict]) -> list[dict]:
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for record in records:
        grouped[(record["canonical_position_cluster_sha256"], record["filter"])].append(
            record
        )
    pairs = []
    for (cluster_id, filter_name), group in sorted(grouped.items()):
        group = sorted(group, key=lambda x: x["dr24_oid"])
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                if a["median_mag_good"] is None or b["median_mag_good"] is None:
                    median_diff = None
                else:
                    median_diff = abs(a["median_mag_good"] - b["median_mag_good"])
                if a["p95_p05_mag_good"] is None or b["p95_p05_mag_good"] is None:
                    amplitude_diff = None
                else:
                    amplitude_diff = abs(a["p95_p05_mag_good"] - b["p95_p05_mag_good"])
                if a["hmjd_min_good"] is None or b["hmjd_min_good"] is None:
                    overlap = None
                else:
                    overlap = max(
                        0.0,
                        min(a["hmjd_max_good"], b["hmjd_max_good"])
                        - max(a["hmjd_min_good"], b["hmjd_min_good"]),
                    )
                pairs.append(
                    {
                        "canonical_position_cluster_sha256": cluster_id,
                        "filter": filter_name,
                        "source_id": a["source_id"],
                        "oid_a": a["dr24_oid"],
                        "oid_b": b["dr24_oid"],
                        "position_separation_arcsec": angular_separation_arcsec(
                            a["objra"], a["objdec"], b["objra"], b["objdec"]
                        ),
                        "absolute_median_mag_difference": median_diff,
                        "absolute_p95_p05_amplitude_difference": amplitude_diff,
                        "good_epoch_count_a": a["good_epoch_count"],
                        "good_epoch_count_b": b["good_epoch_count"],
                        "good_epoch_time_overlap_days": overlap,
                        "distinct_fields": a["fieldid"] != b["fieldid"],
                        "distinct_rcids": a["rcid"] != b["rcid"],
                    }
                )
    return pairs


def cross_filter_summary(records: list[dict]) -> list[dict]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        grouped[record["canonical_position_cluster_sha256"]].append(record)
    summaries = []
    for cluster_id, group in sorted(grouped.items()):
        medians = {}
        for filt in ("g", "r", "i"):
            values = [
                x["median_mag_good"]
                for x in group
                if x["filter"] == filt and x["median_mag_good"] is not None
            ]
            medians[filt] = float(np.median(values)) if values else None
        summaries.append(
            {
                "canonical_position_cluster_sha256": cluster_id,
                "source_id": group[0]["source_id"],
                "label_class": group[0]["source_class"],
                "oid_count": len(group),
                "filter_counts": json.dumps(
                    {f: sum(x["filter"] == f for x in group) for f in ("g", "r", "i")},
                    sort_keys=True,
                ),
                "median_g_minus_r": medians["g"] - medians["r"]
                if medians["g"] is not None and medians["r"] is not None
                else None,
                "median_g_minus_i": medians["g"] - medians["i"]
                if medians["g"] is not None and medians["i"] is not None
                else None,
                "median_r_minus_i": medians["r"] - medians["i"]
                if medians["r"] is not None and medians["i"] is not None
                else None,
                "color_time_alignment": "NOT_ESTABLISHED_NON_SIMULTANEOUS_MEDIAN_ONLY",
            }
        )
    return summaries


def run_validation(
    source_dir: Path, cluster_dir: Path, output_dir: Path, max_oids: int = MAX_OIDS
) -> dict:
    candidates = _read_candidates(source_dir, cluster_dir)
    requested_oids = sorted({int(x) for x in candidates["dr24_oid"].tolist()})
    if not requested_oids or len(requested_oids) > max_oids:
        raise ValueError(
            f"Selected OID count {len(requested_oids)} must be between 1 and {max_oids}."
        )
    try:
        import lsdb
    except ImportError as exc:
        raise RuntimeError(
            "DR24 photometric validation requires lsdb and s3fs."
        ) from exc

    catalog = lsdb.open_catalog(DR24_LIGHTCURVES_HATS, columns=LIGHTCURVE_COLUMNS)
    collection = catalog.hc_collection
    if collection is None or "objectid" not in collection.all_indexes:
        raise RuntimeError("The DR24 Lightcurves HATS objectid index is unavailable.")
    result = catalog.id_search(values={"objectid": requested_oids}).compute()
    returned = set()
    records = []
    candidates_by_oid = {
        int(row.dr24_oid): row._asdict() for row in candidates.itertuples(index=False)
    }
    for _, row in result.iterrows():
        oid = int(row["objectid"])
        if oid not in candidates_by_oid:
            raise RuntimeError(f"DR24 returned an unrequested OID: {oid}")
        returned.add(oid)
        frame = row["lightcurve"]
        if not isinstance(frame, pd.DataFrame):
            frame = pd.DataFrame(frame)
        summary = summarize_lightcurve(frame, int(row["nepochs"]))
        candidate = candidates_by_oid[oid]
        filter_name = FILTER_NAMES.get(int(row["filterid"]), "unknown")
        if filter_name != str(candidate["filtercode"]).lower().replace("z", ""):
            raise RuntimeError(
                f"Filter mismatch for OID {oid}: Objects Table vs Lightcurves"
            )
        records.append(
            {
                "sample": candidate["sample"],
                "source_id": str(candidate["source_id"]),
                "source_class": str(candidate["source_class"]),
                "source_bands": str(candidate["source_bands"]),
                "canonical_position_cluster_sha256": str(
                    candidate["canonical_position_cluster_sha256"]
                ),
                "dr24_oid": str(oid),
                "filter": filter_name,
                "filtercode": str(candidate["filtercode"]),
                "fieldid": int(row["fieldid"]),
                "rcid": int(row["rcid"]),
                "objra": float(row["objra"]),
                "objdec": float(row["objdec"]),
                "objects_table_separation_arcsec": float(
                    candidate["separation_arcsec"]
                ),
                "lightcurve_position_separation_arcsec": angular_separation_arcsec(
                    float(candidate["source_ra_j2000_deg"]),
                    float(candidate["source_dec_j2000_deg"]),
                    float(row["objra"]),
                    float(row["objdec"]),
                ),
                "ngoodobsrel": int(candidate["ngoodobsrel"]),
                **summary,
            }
        )

    missing = sorted(set(requested_oids) - returned)
    records.sort(
        key=lambda x: (
            x["canonical_position_cluster_sha256"],
            x["filter"],
            x["dr24_oid"],
        )
    )
    same_pairs = pairwise_same_filter(records)
    cross_summary = cross_filter_summary(records)
    output_dir.mkdir(parents=True, exist_ok=True)

    def write_frame(name: str, rows: list[dict]) -> dict:
        path = output_dir / name
        pd.DataFrame(rows).to_csv(path, index=False)
        return {
            "file": name,
            "rows": len(rows),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }

    record_artifact = write_frame(
        "wks02_leaves_dr24_cluster_lightcurve_records.csv", records
    )
    pair_artifact = write_frame(
        "wks02_leaves_dr24_cluster_same_filter_pairs.csv", same_pairs
    )
    cross_artifact = write_frame(
        "wks02_leaves_dr24_cluster_cross_filter_summary.csv", cross_summary
    )

    median_diffs = [
        x["absolute_median_mag_difference"]
        for x in same_pairs
        if x["absolute_median_mag_difference"] is not None
    ]
    amplitude_diffs = [
        x["absolute_p95_p05_amplitude_difference"]
        for x in same_pairs
        if x["absolute_p95_p05_amplitude_difference"] is not None
    ]
    position_diffs = [x["position_separation_arcsec"] for x in same_pairs]
    manifest = {
        "schema_version": "wks02-leaves-dr24-photometric-consistency-v1",
        "status": "PHOTOMETRIC_DIAGNOSTICS_COMPLETE_IDENTITY_NOT_CONFIRMED"
        if not missing
        else "PARTIAL_MISSING_LIGHTCURVES",
        "source_artifacts": {
            "match_evidence_run_id": 50692877461,
            "match_evidence_artifact_id": 17393229073,
            "position_cluster_run_id": 50695430802,
            "position_cluster_artifact_id": 17394237075,
        },
        "method": {
            "max_oids": max_oids,
            "selection": "all OIDs in one positional cluster at 0.20 arcsec; shared OIDs and ambiguous clusters excluded",
            "photometric_quality_mask": "finite HMJD, MAG, MAGERR; MAGERR > 0; CATFLAGS == 0",
            "raw_lightcurves_uploaded": False,
            "physical_identity_claim": False,
            "training_approval": "NOT_GRANTED",
        },
        "counts": {
            "selected_position_clusters": int(
                candidates["canonical_position_cluster_sha256"].nunique()
            ),
            "requested_unique_oids": len(requested_oids),
            "returned_unique_oids": len(returned),
            "missing_oids": missing,
            "same_filter_pairs": len(same_pairs),
            "cross_filter_clusters": sum(
                1
                for row in cross_summary
                if any(
                    row.get(k) is not None
                    for k in (
                        "median_g_minus_r",
                        "median_g_minus_i",
                        "median_r_minus_i",
                    )
                )
            ),
            "total_good_epochs": int(sum(x["good_epoch_count"] for x in records)),
            "filter_counts": {
                f: sum(x["filter"] == f for x in records) for f in ("g", "r", "i")
            },
        },
        "pairwise_diagnostics": {
            "median_abs_median_mag_difference": float(np.median(median_diffs))
            if median_diffs
            else None,
            "p95_abs_median_mag_difference": float(np.percentile(median_diffs, 95))
            if median_diffs
            else None,
            "median_abs_amplitude_difference": float(np.median(amplitude_diffs))
            if amplitude_diffs
            else None,
            "p95_abs_amplitude_difference": float(np.percentile(amplitude_diffs, 95))
            if amplitude_diffs
            else None,
            "max_pair_position_separation_arcsec": float(max(position_diffs))
            if position_diffs
            else None,
            "pairs_with_time_overlap": sum(
                x["good_epoch_time_overlap_days"] is not None
                and x["good_epoch_time_overlap_days"] > 0
                for x in same_pairs
            ),
        },
        "artifacts": [record_artifact, pair_artifact, cross_artifact],
        "limitations": [
            "The 190 sources are bounded diagnostic samples, not a population-wide validation.",
            "A positional cluster plus similar photometric summaries is necessary evidence, not proof of astrophysical identity.",
            "Median magnitudes are not simultaneous colors; cross-filter summaries are descriptive only.",
            "The analysis does not propagate proper motions or resolve crowded-field blends.",
            "No raw lightcurve rows are included; only summary statistics and hashes are retained.",
            "The ASAS-SN labels remain catalogue-derived weak labels, not independent truth.",
        ],
        "next_action": "Review pairwise photometric distributions and class-wise retrieval coverage; only then run a preregistered 1,000-source validation before any 100,000-lightcurve expansion.",
    }
    manifest_path = (
        output_dir / "wks02_leaves_dr24_photometric_consistency_manifest.json"
    )
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-evidence-dir", required=True, type=Path)
    parser.add_argument("--cluster-evidence-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--max-oids", type=int, default=MAX_OIDS)
    args = parser.parse_args()
    if args.max_oids < 1 or args.max_oids > MAX_OIDS:
        parser.error(f"--max-oids must be between 1 and {MAX_OIDS}")
    run_validation(
        args.source_evidence_dir,
        args.cluster_evidence_dir,
        args.output_dir,
        args.max_oids,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
