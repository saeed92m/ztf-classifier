#!/usr/bin/env python3
"""Audit positional clusters among ZTF DR24 OIDs matched to ASAS-SN sources.

This creates candidate identity groups. It does not claim that a positional
cluster proves physical identity. Photometric consistency and a larger,
pre-registered sample are still required before training use.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

THRESHOLDS = (0.10, 0.20, 0.25, 0.50)


def angular_separation_arcsec(ra1, dec1, ra2, dec2) -> float:
    """Small-angle separation, accurate at sub-arcsecond scales."""
    mean_dec = np.deg2rad((dec1 + dec2) / 2.0)
    dra = np.deg2rad(ra1 - ra2) * np.cos(mean_dec)
    ddec = np.deg2rad(dec1 - dec2)
    return float(np.hypot(dra, ddec) * 206264.80624709636)


def connected_components(group: pd.DataFrame, threshold_arcsec: float) -> list[list[int]]:
    """Connected components for OID positions within one external source."""
    n = len(group)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    rows = list(group.itertuples(index=False))
    for i in range(n):
        for j in range(i + 1, n):
            distance = angular_separation_arcsec(
                rows[i].dr24_ra_deg,
                rows[i].dr24_dec_deg,
                rows[j].dr24_ra_deg,
                rows[j].dr24_dec_deg,
            )
            if distance <= threshold_arcsec:
                union(i, j)

    components: dict[int, list[int]] = defaultdict(list)
    for i in range(n):
        components[find(i)].append(i)
    return list(components.values())


def analyze_sample(
    sample_path: Path,
    candidates_path: Path,
    sample_name: str,
    threshold_arcsec: float,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    sample = pd.read_csv(sample_path, dtype={"source_id": str})
    candidates = pd.read_csv(candidates_path, dtype={"source_id": str, "dr24_oid": str})
    required_sample = {"source_id", "label_class"}
    required_candidates = {
        "source_id", "dr24_oid", "dr24_ra_deg", "dr24_dec_deg",
        "filtercode", "separation_arcsec", "within_1_arcsec",
        "shared_oid_candidate",
    }
    if not required_sample.issubset(sample.columns):
        raise ValueError(f"{sample_name}: missing sample columns {sorted(required_sample - set(sample.columns))}")
    if not required_candidates.issubset(candidates.columns):
        raise ValueError(f"{sample_name}: missing candidate columns {sorted(required_candidates - set(candidates.columns))}")
    if sample["source_id"].duplicated().any():
        raise ValueError(f"{sample_name}: duplicate source IDs in sample")

    candidates["within_1_arcsec"] = candidates["within_1_arcsec"].astype(str).str.lower().isin({"true", "1"})
    candidates["shared_oid_candidate"] = candidates["shared_oid_candidate"].astype(str).str.lower().isin({"true", "1"})
    candidates["dr24_oid"] = candidates["dr24_oid"].astype(str)
    oid_source_counts = candidates.groupby("dr24_oid")["source_id"].nunique().to_dict()

    source_rows = []
    oid_rows = []
    threshold_sensitivity = Counter()
    for row in sample.itertuples(index=False):
        source_id = str(row.source_id)
        label_class = str(row.label_class)
        group = candidates[candidates["source_id"] == source_id].copy()
        within = group[group["within_1_arcsec"]].reset_index(drop=True)
        outside = group[~group["within_1_arcsec"]].copy()
        n1, n10 = len(within), len(group)
        shared = bool(group["shared_oid_candidate"].any()) or any(
            oid_source_counts.get(oid, 0) > 1 for oid in group["dr24_oid"].tolist()
        )

        sensitivity = {}
        for threshold in THRESHOLDS:
            comps = connected_components(within, threshold) if n1 else []
            sensitivity[str(threshold)] = len(comps)
            threshold_sensitivity[(sample_name, threshold, len(comps))] += 1

        components = connected_components(within, threshold_arcsec) if n1 else []
        if n1 == 0:
            status = "ONLY_1_TO_10_ARCSEC" if n10 else "NO_MATCH_WITHIN_10_ARCSEC"
            selected_component = []
        elif shared:
            status = "SHARED_OID_CROSS_SOURCE_CONFLICT"
            selected_component = []
        elif len(components) > 1:
            status = "AMBIGUOUS_MULTIPLE_POSITION_CLUSTERS"
            selected_component = []
        else:
            selected_component = components[0]
            if n1 == 1 and n10 == 1:
                status = "UNIQUE_OID_WITHIN_1_ARCSEC"
            elif n1 == 1 and n10 > 1:
                status = "ONE_WITHIN_1_PLUS_SECONDARIES_OUTSIDE_1"
            else:
                status = "MULTIPLE_OIDS_ONE_POSITION_CLUSTER"

        cluster_oids = [str(within.iloc[i]["dr24_oid"]) for i in selected_component]
        cluster_hash = hashlib.sha256(
            (source_id + "\0" + "\0".join(sorted(cluster_oids))).encode("utf-8")
        ).hexdigest() if cluster_oids else ""
        source_rows.append({
            "sample": sample_name,
            "source_id": source_id,
            "label_class": label_class,
            "candidate_count_within_10_arcsec": n10,
            "candidate_count_within_1_arcsec": n1,
            "position_cluster_count": len(components),
            "selected_cluster_oid_count": len(cluster_oids),
            "shared_oid_conflict": shared,
            "identity_candidate_status": status,
            "position_cluster_sha256": cluster_hash,
            "threshold_component_counts": json.dumps(sensitivity, sort_keys=True),
        })

        for idx, candidate in group.iterrows():
            in_within = bool(candidate["within_1_arcsec"])
            component_id = ""
            if in_within and selected_component:
                local_index = list(within.index).index(idx) if idx in within.index else None
                if local_index is not None and local_index in selected_component:
                    component_id = cluster_hash
            oid_rows.append({
                "sample": sample_name,
                "source_id": source_id,
                "label_class": label_class,
                "dr24_oid": str(candidate["dr24_oid"]),
                "filtercode": str(candidate["filtercode"]),
                "separation_arcsec": float(candidate["separation_arcsec"]),
                "within_1_arcsec": in_within,
                "shared_oid_candidate": bool(candidate["shared_oid_candidate"]),
                "position_cluster_sha256": component_id,
                "identity_candidate_status": status,
            })

    summary = pd.DataFrame(source_rows)
    oid_map = pd.DataFrame(oid_rows)
    return summary, oid_map, {
        "sample_size": len(sample),
        "sources_with_candidates_within_1_arcsec": int((summary["candidate_count_within_1_arcsec"] > 0).sum()),
        "sources_with_one_position_cluster": int(summary["identity_candidate_status"].isin({
            "UNIQUE_OID_WITHIN_1_ARCSEC",
            "ONE_WITHIN_1_PLUS_SECONDARIES_OUTSIDE_1",
            "MULTIPLE_OIDS_ONE_POSITION_CLUSTER",
        }).sum()),
        "status_counts": dict(sorted(Counter(summary["identity_candidate_status"]).items())),
        "class_status_counts": {
            cls: dict(sorted(Counter(group["identity_candidate_status"]).items()))
            for cls, group in summary.groupby("label_class")
        },
        "shared_oid_source_conflicts": int(summary["shared_oid_conflict"].sum()),
    }


def analyze_same_filter_probe(path: Path, threshold_arcsec: float) -> dict:
    probe = pd.read_csv(path, dtype={"source_id": str, "dr24_oid": str})
    pair_rows = []
    for source_id, group in probe.groupby("source_id"):
        if len(group) != 2:
            continue
        a, b = list(group.itertuples(index=False))
        sep = angular_separation_arcsec(a.objra, a.objdec, b.objra, b.objdec)
        pair_rows.append({
            "source_id": source_id,
            "oid_a": str(a.dr24_oid),
            "oid_b": str(b.dr24_oid),
            "filter_a": str(a.filtercode),
            "filter_b": str(b.filtercode),
            "same_filter": str(a.filtercode) == str(b.filtercode),
            "pair_separation_arcsec": sep,
            "distinct_fields": int(a.fieldid) != int(b.fieldid),
            "distinct_rcids": int(a.rcid) != int(b.rcid),
            "good_epochs_a": int(a.good_epoch_count),
            "good_epochs_b": int(b.good_epoch_count),
            "within_cluster_threshold": sep <= threshold_arcsec,
        })
    if not pair_rows:
        raise ValueError("Same-filter probe contains no two-OID source pairs")
    return {
        "pair_count": len(pair_rows),
        "oid_count": len(probe),
        "all_pairs_same_filter": all(x["same_filter"] for x in pair_rows),
        "all_pairs_within_threshold": all(x["within_cluster_threshold"] for x in pair_rows),
        "max_pair_separation_arcsec": max(x["pair_separation_arcsec"] for x in pair_rows),
        "pairs": pair_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--cluster-threshold-arcsec", type=float, default=0.20)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    input_dir = args.input_dir
    samples = [
        ("100_object", input_dir / "wks02_leaves_asassn_sample.csv", input_dir / "wks02_leaves_dr24_oid_candidates.csv"),
        ("90_class_stratified", input_dir / "stratified/wks02_leaves_asassn_sample.csv", input_dir / "stratified/wks02_leaves_dr24_oid_candidates.csv"),
    ]
    summaries = []
    oid_maps = []
    sample_metrics = {}
    for name, sample_path, candidate_path in samples:
        summary, oid_map, metrics = analyze_sample(
            sample_path, candidate_path, name, args.cluster_threshold_arcsec
        )
        summaries.append(summary)
        oid_maps.append(oid_map)
        sample_metrics[name] = metrics

    summary_all = pd.concat(summaries, ignore_index=True)
    oid_map_all = pd.concat(oid_maps, ignore_index=True)
    summary_path = args.output_dir / "wks02_leaves_dr24_position_cluster_summary.csv"
    oid_map_path = args.output_dir / "wks02_leaves_dr24_position_cluster_oid_map.csv"
    summary_all.to_csv(summary_path, index=False)
    oid_map_all.to_csv(oid_map_path, index=False)

    same_filter = analyze_same_filter_probe(
        input_dir / "wks02_leaves_dr24_same_filter_probe.csv",
        args.cluster_threshold_arcsec,
    )
    manifest = {
        "schema_version": "wks02-leaves-dr24-position-cluster-v1",
        "status": "CANDIDATE_IDENTITY_GROUPING_REQUIRES_PHOTOMETRIC_VALIDATION",
        "source_artifact": {
            "workflow_run_id": 50692877461,
            "artifact_id": 17393229073,
            "name": "wks02-leaves-dr24-lightcurve-evidence",
        },
        "method": {
            "candidate_search_radius_arcsec": 10.0,
            "primary_match_radius_arcsec": 1.0,
            "position_cluster_threshold_arcsec": args.cluster_threshold_arcsec,
            "sensitivity_thresholds_arcsec": list(THRESHOLDS),
            "algorithm": "connected components using pairwise angular separation of DR24 OID coordinates",
            "shared_oid_cross_source_conflict": "fail closed",
            "physical_identity_claim": False,
        },
        "sample_results": sample_metrics,
        "same_filter_lightcurve_probe": same_filter,
        "artifacts": {
            summary_path.name: {"sha256": hashlib.sha256(summary_path.read_bytes()).hexdigest(), "rows": len(summary_all)},
            oid_map_path.name: {"sha256": hashlib.sha256(oid_map_path.read_bytes()).hexdigest(), "rows": len(oid_map_all)},
        },
        "limitations": [
            "The 100-object and 90-object samples are diagnostics, not a population-wide validation.",
            "A single positional cluster is a candidate identity association, not proof of physical identity.",
            "The same-filter probe contains only five two-OID pairs and stores summary counts, not full photometric time series.",
            "No model training is authorized by this artifact.",
            "A larger sample and paired light-curve consistency checks are required before scaling to 100,000 light curves.",
        ],
        "next_action": "Retrieve full photometry for every OID in the 46 high-confidence 100-object sample clusters; compare same-filter pairs and cross-band groups before expanding the sample.",
    }
    manifest_path = args.output_dir / "wks02_leaves_dr24_position_cluster_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
