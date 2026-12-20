#!/usr/bin/env python3
"""Audit positional clusters among ZTF DR24 OIDs matched to ASAS-SN sources.

This creates candidate identity groups. It does not claim that a positional
cluster proves physical identity. Photometric consistency and a larger,
pre-registered sample are still required before training use.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

THRESHOLDS = (0.10, 0.20, 0.25, 0.50)


def as_bool(value: object) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes"}


def as_float(value: object) -> float:
    return float(value)


def angular_separation_arcsec(
    ra1: float, dec1: float, ra2: float, dec2: float
) -> float:
    """Small-angle separation, accurate at sub-arcsecond scales."""
    mean_dec = math.radians((dec1 + dec2) / 2.0)
    dra = math.radians(ra1 - ra2) * math.cos(mean_dec)
    ddec = math.radians(dec1 - dec2)
    return math.hypot(dra, ddec) * 206264.80624709636


def connected_components(rows: list[dict], threshold_arcsec: float) -> list[list[dict]]:
    """Connected components for OID positions within one external source."""
    n = len(rows)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(n):
        for j in range(i + 1, n):
            distance = angular_separation_arcsec(
                as_float(rows[i]["dr24_ra_deg"]),
                as_float(rows[i]["dr24_dec_deg"]),
                as_float(rows[j]["dr24_ra_deg"]),
                as_float(rows[j]["dr24_dec_deg"]),
            )
            if distance <= threshold_arcsec:
                left, right = find(i), find(j)
                if left != right:
                    parent[right] = left

    components: dict[int, list[dict]] = defaultdict(list)
    for i, row in enumerate(rows):
        components[find(i)].append(row)
    return list(components.values())


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def analyze_sample(
    sample_path: Path,
    candidates_path: Path,
    sample_name: str,
    threshold_arcsec: float,
) -> tuple[list[dict], list[dict], dict]:
    sample = read_csv(sample_path)
    candidates = read_csv(candidates_path)
    if not sample or "source_id" not in sample[0] or "label_class" not in sample[0]:
        raise ValueError(
            f"{sample_name}: sample file is empty or lacks required columns"
        )
    required = {
        "source_id",
        "dr24_oid",
        "dr24_ra_deg",
        "dr24_dec_deg",
        "filtercode",
        "separation_arcsec",
        "within_1_arcsec",
        "shared_oid_candidate",
    }
    if candidates and not required.issubset(candidates[0]):
        raise ValueError(
            f"{sample_name}: candidate file lacks {sorted(required - set(candidates[0]))}"
        )

    group_by_source: dict[str, list[dict]] = defaultdict(list)
    oid_to_sources: dict[str, set[str]] = defaultdict(set)
    for candidate in candidates:
        source_id = str(candidate["source_id"])
        oid = str(candidate["dr24_oid"])
        group_by_source[source_id].append(candidate)
        oid_to_sources[oid].add(source_id)

    source_rows: list[dict] = []
    oid_rows: list[dict] = []
    for sample_row in sample:
        source_id = str(sample_row["source_id"])
        label_class = str(sample_row["label_class"])
        group = group_by_source.get(source_id, [])
        within = [row for row in group if as_bool(row["within_1_arcsec"])]
        outside = [row for row in group if not as_bool(row["within_1_arcsec"])]
        shared = any(
            as_bool(row["shared_oid_candidate"])
            or len(oid_to_sources[str(row["dr24_oid"])]) > 1
            for row in group
        )
        sensitivity = {
            str(threshold): len(connected_components(within, threshold))
            if within
            else 0
            for threshold in THRESHOLDS
        }
        components = connected_components(within, threshold_arcsec) if within else []

        if not within:
            status = "ONLY_1_TO_10_ARCSEC" if outside else "NO_MATCH_WITHIN_10_ARCSEC"
        elif shared:
            status = "SHARED_OID_CROSS_SOURCE_CONFLICT"
        elif len(components) > 1:
            status = "AMBIGUOUS_MULTIPLE_POSITION_CLUSTERS"
        elif len(within) == 1 and not outside:
            status = "UNIQUE_OID_WITHIN_1_ARCSEC"
        elif len(within) == 1 and outside:
            status = "ONE_WITHIN_1_PLUS_SECONDARIES_OUTSIDE_1"
        else:
            status = "MULTIPLE_OIDS_ONE_POSITION_CLUSTER"

        selected_oids = (
            sorted(str(row["dr24_oid"]) for row in components[0])
            if len(components) == 1 and not shared
            else []
        )
        canonical_hash = (
            hashlib.sha256(
                (source_id + "\0" + "\0".join(selected_oids)).encode("utf-8")
            ).hexdigest()
            if selected_oids
            else ""
        )

        source_rows.append(
            {
                "sample": sample_name,
                "source_id": source_id,
                "label_class": label_class,
                "candidate_count_within_10_arcsec": len(group),
                "candidate_count_within_1_arcsec": len(within),
                "candidate_count_outside_1_within_10_arcsec": len(outside),
                "position_cluster_count": len(components),
                "selected_cluster_oid_count": len(selected_oids),
                "shared_oid_conflict": shared,
                "identity_candidate_status": status,
                "canonical_position_cluster_sha256": canonical_hash,
                "threshold_component_counts": json.dumps(sensitivity, sort_keys=True),
            }
        )

        component_hashes: dict[str, str] = {}
        for component in components:
            oids = sorted(str(row["dr24_oid"]) for row in component)
            component_hash = hashlib.sha256(
                (source_id + "\0" + "\0".join(oids)).encode("utf-8")
            ).hexdigest()
            for oid in oids:
                component_hashes[oid] = component_hash
        for candidate in group:
            oid = str(candidate["dr24_oid"])
            oid_rows.append(
                {
                    "sample": sample_name,
                    "source_id": source_id,
                    "label_class": label_class,
                    "dr24_oid": oid,
                    "filtercode": str(candidate["filtercode"]),
                    "separation_arcsec": candidate["separation_arcsec"],
                    "within_1_arcsec": as_bool(candidate["within_1_arcsec"]),
                    "shared_oid_candidate": as_bool(candidate["shared_oid_candidate"]),
                    "position_component_sha256": component_hashes.get(oid, ""),
                    "canonical_position_cluster_sha256": canonical_hash
                    if oid in selected_oids
                    else "",
                    "identity_candidate_status": status,
                }
            )

    status_counts = Counter(row["identity_candidate_status"] for row in source_rows)
    class_status_counts: dict[str, dict[str, int]] = {}
    for class_name in sorted({row["label_class"] for row in source_rows}):
        class_status_counts[class_name] = dict(
            sorted(
                Counter(
                    row["identity_candidate_status"]
                    for row in source_rows
                    if row["label_class"] == class_name
                ).items()
            )
        )
    metrics = {
        "sample_size": len(sample),
        "sources_with_candidates_within_1_arcsec": sum(
            row["candidate_count_within_1_arcsec"] > 0 for row in source_rows
        ),
        "sources_with_one_position_cluster": sum(
            bool(row["canonical_position_cluster_sha256"]) for row in source_rows
        ),
        "status_counts": dict(sorted(status_counts.items())),
        "class_status_counts": class_status_counts,
        "shared_oid_source_conflicts": sum(
            row["shared_oid_conflict"] for row in source_rows
        ),
    }
    return source_rows, oid_rows, metrics


def analyze_same_filter_probe(path: Path, threshold_arcsec: float) -> dict:
    probe = read_csv(path)
    pairs = []
    by_source: dict[str, list[dict]] = defaultdict(list)
    for row in probe:
        by_source[str(row["source_id"])].append(row)
    for source_id, group in sorted(by_source.items()):
        if len(group) != 2:
            continue
        a, b = group
        separation = angular_separation_arcsec(
            as_float(a["objra"]),
            as_float(a["objdec"]),
            as_float(b["objra"]),
            as_float(b["objdec"]),
        )
        pairs.append(
            {
                "source_id": source_id,
                "oid_a": str(a["dr24_oid"]),
                "oid_b": str(b["dr24_oid"]),
                "filter_a": str(a["filter"]),
                "filter_b": str(b["filter"]),
                "same_filter": str(a["filter"]) == str(b["filter"]),
                "pair_separation_arcsec": separation,
                "distinct_fields": str(a["fieldid"]) != str(b["fieldid"]),
                "distinct_rcids": str(a["rcid"]) != str(b["rcid"]),
                "good_epochs_a": int(a["good_epoch_count"]),
                "good_epochs_b": int(b["good_epoch_count"]),
                "within_cluster_threshold": separation <= threshold_arcsec,
            }
        )
    if not pairs:
        raise ValueError("Same-filter probe contains no two-OID source pairs")
    return {
        "pair_count": len(pairs),
        "oid_count": len(probe),
        "all_pairs_same_filter": all(pair["same_filter"] for pair in pairs),
        "all_pairs_within_threshold": all(
            pair["within_cluster_threshold"] for pair in pairs
        ),
        "max_pair_separation_arcsec": max(
            pair["pair_separation_arcsec"] for pair in pairs
        ),
        "pairs": pairs,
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
        (
            "100_object",
            input_dir / "wks02_leaves_asassn_sample.csv",
            input_dir / "wks02_leaves_dr24_oid_candidates.csv",
        ),
        (
            "90_class_stratified",
            input_dir / "stratified/wks02_leaves_asassn_sample.csv",
            input_dir / "stratified/wks02_leaves_dr24_oid_candidates.csv",
        ),
    ]
    all_sources: list[dict] = []
    all_oids: list[dict] = []
    sample_metrics = {}
    for sample_name, sample_path, candidate_path in samples:
        source_rows, oid_rows, metrics = analyze_sample(
            sample_path, candidate_path, sample_name, args.cluster_threshold_arcsec
        )
        all_sources.extend(source_rows)
        all_oids.extend(oid_rows)
        sample_metrics[sample_name] = metrics

    source_fields = list(all_sources[0])
    oid_fields = list(all_oids[0])
    source_path = args.output_dir / "wks02_leaves_dr24_position_cluster_summary.csv"
    oid_path = args.output_dir / "wks02_leaves_dr24_position_cluster_oid_map.csv"
    write_csv(source_path, all_sources, source_fields)
    write_csv(oid_path, all_oids, oid_fields)

    same_filter = analyze_same_filter_probe(
        input_dir / "wks02_leaves_dr24_same_filter_probe.csv",
        args.cluster_threshold_arcsec,
    )
    lightcurve_probe = read_csv(input_dir / "wks02_leaves_dr24_lightcurve_probe.csv")
    lightcurve_metrics = {
        "oid_rows": len(lightcurve_probe),
        "oids_with_good_epochs": sum(
            int(row.get("good_epoch_count", 0) or 0) > 0 for row in lightcurve_probe
        ),
        "total_good_epochs": sum(
            int(row.get("good_epoch_count", 0) or 0) for row in lightcurve_probe
        ),
    }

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
        "lightcurve_retrieval_probe": lightcurve_metrics,
        "artifacts": {
            source_path.name: {
                "sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
                "rows": len(all_sources),
            },
            oid_path.name: {
                "sha256": hashlib.sha256(oid_path.read_bytes()).hexdigest(),
                "rows": len(all_oids),
            },
        },
        "limitations": [
            "The 100-object and 90-object samples are diagnostics, not population-wide validation.",
            "A single positional cluster is a candidate identity association, not proof of physical identity.",
            "The same-filter probe contains only five two-OID pairs and stores summary counts, not full photometric time series.",
            "No model training is authorized by this artifact.",
            "A larger sample and paired light-curve consistency checks are required before scaling to 100,000 light curves.",
        ],
        "next_action": "Retrieve full photometry for every OID in the 46 high-confidence 100-object sample clusters; compare same-filter pairs and cross-band groups before expanding the sample.",
    }
    manifest_path = args.output_dir / "wks02_leaves_dr24_position_cluster_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
