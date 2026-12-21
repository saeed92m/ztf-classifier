#!/usr/bin/env python3
"""Build a source-grouped ALeRCE weak-label cohort without mutating v0.2.

The output is a research-only cohort. ALeRCE catalogue labels are not
independent astrophysical ground truth. The 150-object frozen benchmark and
all known source groups that overlap it are excluded from model development.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

EXPECTED_ARCHIVE_SHA256 = (
    "427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878"
)
EXPECTED_ARCHIVE_MD5 = "f0c8c47fb530613718a3cf0c4678a3e4"
LABEL_MEMBER = "labeled_set_lc_classifier_SanchezSaez_2020.csv"
FEATURE_MEMBER = "features_for_lc_classifier_20200609.csv"
NUMERIC_SOURCES = {"GAIADR2VS", "Oh2015"}
SPLIT_SEED = "20261221"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def open_member(archive: tarfile.TarFile, name: str):
    matches = [m for m in archive.getmembers() if Path(m.name).name == name]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {name}; found {len(matches)}")
    stream = archive.extractfile(matches[0])
    if stream is None:
        raise ValueError(f"Cannot read archive member {name}")
    return stream


def derive_feature_names(
    feature_header: list[str], reference_config: dict
) -> tuple[list[str], list[str]]:
    training = reference_config["training_code"]
    excluded = (
        set(training["excluded_columns"])
        | set(training["additional_dropped_columns"])
        | {"oid"}
    )
    model_features = [name for name in feature_header if name not in excluded]
    if len(model_features) != 152:
        raise ValueError(
            f"Expected 152 reconstructed ALeRCE model features, got {len(model_features)}"
        )
    external = set(
        training["feature_grouping"]["inferred_external_or_metadata_feature_names"]
    )
    ztf_features = [name for name in model_features if name not in external]
    if len(ztf_features) != 142:
        raise ValueError(
            f"Expected 142 candidate ZTF-derived features, got {len(ztf_features)}"
        )
    return model_features, ztf_features


def build_group_keys(
    rows: list[dict[str, str]],
    numeric_reconciliation: dict,
) -> tuple[dict[str, str], dict[str, str]]:
    """Return OID -> group hash and OID -> exclusion reason.

    Gaia DR2 and Oh2015 numeric identifiers are grouped only by recovered
    source-native identifiers. Unresolved rows are quarantined. Other source
    identifiers remain exact lexical namespace/token pairs; this is a
    conservative split key, not a claim of physical identity.
    """
    recovered: dict[str, str] = {}
    unresolved_tokens: set[tuple[str, str]] = set()
    for item in numeric_reconciliation.get("mappings", []):
        source = str(item.get("source", "")).strip()
        token = str(item.get("published_token", "")).strip()
        if item.get("resolution_status") == "RECOVERED":
            recovered[str(item["alerce_oid"])] = str(item["recovered_source_native_id"])
        elif source in NUMERIC_SOURCES and token:
            unresolved_tokens.add((source, token))

    group_by_oid: dict[str, str] = {}
    excluded: dict[str, str] = {}
    for row in rows:
        oid = str(row["oid"]).strip()
        source = str(row["source"]).strip()
        token = str(row["id_source"]).strip()
        if not oid or not source or not token:
            excluded[oid] = "MISSING_OBJECT_OR_SOURCE_IDENTIFIER"
            continue
        if source in NUMERIC_SOURCES:
            native_id = recovered.get(oid)
            if (source, token) in unresolved_tokens or native_id is None:
                excluded[oid] = "UNRESOLVED_SOURCE_NATIVE_NUMERIC_ID"
                group_material = f"{source}\0UNRESOLVED\0{token}"
            else:
                group_material = f"{source}\0{native_id}"
        else:
            group_material = f"{source}\0{token}"
        group_by_oid[oid] = sha256_text(group_material)
    return group_by_oid, excluded


def assign_group_splits(
    rows: list[dict[str, str]],
    benchmark_oids: set[str],
    numeric_reconciliation: dict,
    seed: str = SPLIT_SEED,
) -> tuple[dict[str, str], list[dict], dict]:
    labels_by_oid: dict[str, str] = {}
    rows_by_oid: dict[str, dict[str, str]] = {}
    for row in rows:
        oid = str(row["oid"]).strip()
        label = str(row["classALeRCE"]).strip()
        if not oid or not label:
            raise ValueError("Blank OID or class in labelled set")
        if oid in labels_by_oid and labels_by_oid[oid] != label:
            raise ValueError(f"Conflicting labels for ALeRCE OID {oid}")
        labels_by_oid[oid] = label
        rows_by_oid[oid] = row
    # The frozen v0.2 benchmark is a separate immutable dataset. It is not
    # required to appear in the ALeRCE labelled subset. Exclude only exact OID
    # overlaps from development; record absent benchmark OIDs explicitly.
    benchmark_present = set(labels_by_oid).intersection(benchmark_oids)
    benchmark_missing = set(benchmark_oids).difference(labels_by_oid)

    group_by_oid, excluded = build_group_keys(rows, numeric_reconciliation)
    groups: dict[str, dict] = {}
    for oid, group_hash in group_by_oid.items():
        row = rows_by_oid[oid]
        group = groups.setdefault(
            group_hash,
            {
                "label": labels_by_oid[oid],
                "oids": [],
                "source": str(row["source"]),
            },
        )
        group["oids"].append(oid)
        if group["label"] != labels_by_oid[oid]:
            group["label"] = None

    conflict_groups = {key for key, value in groups.items() if value["label"] is None}
    benchmark_groups = {
        group_by_oid[oid] for oid in benchmark_present if oid in group_by_oid
    }
    split_by_group: dict[str, str] = {}
    assignments: list[dict] = []

    groups_by_class: dict[str, list[str]] = defaultdict(list)
    for group_hash, group in groups.items():
        if group_hash in conflict_groups or group_hash in benchmark_groups:
            continue
        if any(oid in excluded for oid in group["oids"]):
            continue
        groups_by_class[group["label"]].append(group_hash)

    for class_name, class_groups in sorted(groups_by_class.items()):
        ranked = sorted(
            class_groups,
            key=lambda key: hashlib.sha256(
                f"{seed}|{class_name}|{key}".encode()
            ).hexdigest(),
        )
        n = len(ranked)
        n_test = max(1, int(round(n * 0.10))) if n >= 3 else 0
        n_validation = max(1, int(round(n * 0.10))) if n >= 3 else 0
        while n_test + n_validation >= n and n >= 3:
            if n_test >= n_validation:
                n_test -= 1
            else:
                n_validation -= 1
        for index, group_hash in enumerate(ranked):
            if index < n_test:
                split = "test"
            elif index < n_test + n_validation:
                split = "validation"
            else:
                split = "train"
            split_by_group[group_hash] = split

    for group_hash, group in sorted(groups.items()):
        if group_hash in conflict_groups:
            split = "excluded_conflicting_group_labels"
        elif group_hash in benchmark_groups:
            split = "excluded_benchmark_overlap"
        elif any(oid in excluded for oid in group["oids"]):
            split = "excluded_unresolved_identifier"
        else:
            split = split_by_group[group_hash]
        assignments.append(
            {
                "group_sha256": group_hash,
                "source": group["source"],
                "class": group["label"] or "CONFLICT",
                "oid_count": len(group["oids"]),
                "split": split,
            }
        )

    oid_split: dict[str, str] = {}
    for oid in labels_by_oid:
        if oid in benchmark_present:
            oid_split[oid] = "excluded_benchmark_overlap"
        elif oid in excluded:
            oid_split[oid] = "excluded_unresolved_identifier"
        else:
            group_hash = group_by_oid.get(oid)
            if group_hash in conflict_groups:
                oid_split[oid] = "excluded_conflicting_group_labels"
            elif group_hash in benchmark_groups:
                oid_split[oid] = "excluded_benchmark_overlap"
            else:
                oid_split[oid] = split_by_group[group_hash]

    # Every known group must have exactly one development split.
    observed: dict[str, set[str]] = defaultdict(set)
    for oid, split in oid_split.items():
        group_hash = group_by_oid.get(oid)
        if group_hash and split in {"train", "validation", "test"}:
            observed[group_hash].add(split)
    overlap = {key: value for key, value in observed.items() if len(value) != 1}
    if overlap:
        raise ValueError(f"Group leakage detected across splits: {len(overlap)} groups")

    summary = {
        "labelled_oids": len(labels_by_oid),
        "unique_source_groups": len(groups),
        "benchmark_oids": len(benchmark_oids),
        "benchmark_oids_present_in_source_labels": len(benchmark_present),
        "benchmark_oids_absent_from_source_labels": len(benchmark_missing),
        "benchmark_absent_oids_sha256": sha256_text(
            "\n".join(sorted(benchmark_missing))
        ),
        "benchmark_groups_excluded_from_development": len(benchmark_groups),
        "conflicting_groups_excluded": len(conflict_groups),
        "unresolved_numeric_oids_excluded": sum(
            v == "UNRESOLVED_SOURCE_NATIVE_NUMERIC_ID" for v in excluded.values()
        ),
        "development_oids_by_split": dict(
            sorted(
                Counter(
                    split
                    for split in oid_split.values()
                    if split in {"train", "validation", "test"}
                ).items()
            )
        ),
        "oid_dispositions": dict(sorted(Counter(oid_split.values()).items())),
        "cross_split_group_overlap_count": 0,
    }
    return (
        oid_split,
        assignments,
        {
            "summary": summary,
            "group_by_oid": group_by_oid,
            "exclusion_reasons": excluded,
            "benchmark_overlap_audit": {
                "benchmark_objects": len(benchmark_oids),
                "present_in_alerce_labelled_set": len(benchmark_present),
                "absent_from_alerce_labelled_set": len(benchmark_missing),
                "present_oids": sorted(benchmark_present),
                "absent_oids": sorted(benchmark_missing),
                "overlap_groups_excluded": len(benchmark_groups),
                "note": "The frozen v0.2 benchmark remains separate and unchanged; only exact OID overlaps are excluded from this ALeRCE development cohort.",
            },
        },
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--benchmark-parquet", required=True, type=Path)
    parser.add_argument("--benchmark-manifest", required=True, type=Path)
    parser.add_argument("--reference-config", required=True, type=Path)
    parser.add_argument("--binary64-reconciliation", required=True, type=Path)
    parser.add_argument("--numeric-id-fidelity", type=Path, default=None)
    parser.add_argument("--reconciliation-run-id", type=int, default=None)
    parser.add_argument("--reconciliation-artifact-id", type=int, default=None)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    if sha256_file(args.archive) != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("ALeRCE archive SHA-256 mismatch")
    benchmark_manifest = json.loads(args.benchmark_manifest.read_text(encoding="utf-8"))
    if sha256_file(args.benchmark_parquet) != benchmark_manifest["artifact_sha256"]:
        raise ValueError("Frozen v0.2 benchmark artifact SHA-256 mismatch")

    reference_config = json.loads(args.reference_config.read_text(encoding="utf-8"))
    numeric_reconciliation = json.loads(
        args.binary64_reconciliation.read_text(encoding="utf-8")
    )
    numeric_fidelity = (
        json.loads(args.numeric_id_fidelity.read_text(encoding="utf-8"))
        if args.numeric_id_fidelity
        else {}
    )

    with tarfile.open(args.archive, "r:gz") as archive:
        label_stream = open_member(archive, LABEL_MEMBER)
        labels = pd.read_csv(label_stream, dtype=str, keep_default_na=False)
        label_stream.close()
        feature_header_stream = open_member(archive, FEATURE_MEMBER)
        feature_header = next(
            csv.reader(io.TextIOWrapper(feature_header_stream, encoding="utf-8-sig"))
        )
        feature_header_stream.close()

    required = {"oid", "classALeRCE", "source", "id_source"}
    if not required.issubset(labels.columns):
        raise ValueError(
            f"Missing labelled-set columns: {sorted(required - set(labels.columns))}"
        )
    if labels["oid"].duplicated().any():
        raise ValueError("Duplicate OIDs in labelled set; fail closed")

    benchmark = pd.read_parquet(args.benchmark_parquet, columns=["oid", "class"])
    benchmark["oid"] = benchmark["oid"].astype(str)
    if len(benchmark) != 150 or benchmark["oid"].nunique() != 150:
        raise ValueError("Frozen benchmark must contain exactly 150 unique OIDs")
    if (
        benchmark["class"].nunique() != 15
        or not (benchmark.groupby("class").size() == 10).all()
    ):
        raise ValueError(
            "Frozen benchmark class balance is not 10 objects in each of 15 classes"
        )
    benchmark_oids = set(benchmark["oid"])

    oid_split, assignments, details = assign_group_splits(
        labels.to_dict(orient="records"),
        benchmark_oids,
        numeric_reconciliation,
    )

    model_features, ztf_features = derive_feature_names(
        feature_header, reference_config
    )
    wanted_oids = set(oid_split)
    chunks = []
    usecols = ["oid"] + model_features
    with tarfile.open(args.archive, "r:gz") as archive:
        feature_stream = open_member(archive, FEATURE_MEMBER)
        for chunk in pd.read_csv(
            feature_stream,
            usecols=usecols,
            dtype={"oid": str},
            chunksize=100_000,
            low_memory=False,
        ):
            chunk = chunk[chunk["oid"].isin(wanted_oids)]
            if not chunk.empty:
                chunks.append(chunk)
        feature_stream.close()
    feature_frame = pd.concat(chunks, ignore_index=True)
    if feature_frame["oid"].duplicated().any():
        raise ValueError("Duplicate OIDs in feature table")
    missing_features = wanted_oids - set(feature_frame["oid"])
    if missing_features:
        raise ValueError(f"Labelled OIDs missing feature rows: {len(missing_features)}")

    label_columns = labels[["oid", "classALeRCE", "source", "id_source"]].copy()
    label_columns["split"] = label_columns["oid"].map(oid_split)
    label_columns["group_sha256"] = label_columns["oid"].map(details["group_by_oid"])
    merged = label_columns.merge(
        feature_frame, on="oid", how="left", validate="one_to_one"
    )
    if merged[model_features].isna().all(axis=1).any():
        raise ValueError("At least one labelled object has no feature values")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    split_files = {}
    for split in ["train", "validation", "test"]:
        subset = merged[merged["split"] == split].copy()
        if set(subset["oid"]) & benchmark_oids:
            raise ValueError("Benchmark leakage into development split")
        for schema_name, features in [
            ("142_ztf_candidate", ztf_features),
            ("152_alerce_reconstructed", model_features),
        ]:
            out_path = args.output_dir / f"{split}_{schema_name}.parquet"
            subset[
                ["oid", "classALeRCE", "source", "id_source", "group_sha256"] + features
            ].to_parquet(out_path, index=False)
            split_files[out_path.name] = {
                "rows": len(subset),
                "feature_count": len(features),
                "sha256": sha256_file(out_path),
                "size_bytes": out_path.stat().st_size,
            }

    benchmark_audit_path = args.output_dir / "benchmark_overlap_audit.json"
    benchmark_audit_path.write_text(
        json.dumps(details["benchmark_overlap_audit"], indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    assignment_path = args.output_dir / "group_assignments.csv"
    pd.DataFrame(assignments).to_csv(assignment_path, index=False)
    exclusion_path = args.output_dir / "exclusion_ledger.csv"
    exclusions = []
    source_by_oid = dict(zip(labels["oid"].astype(str), labels["source"].astype(str)))
    for oid, disposition in oid_split.items():
        if disposition.startswith("excluded"):
            exclusions.append(
                {
                    "oid": oid,
                    "disposition": disposition,
                    "group_sha256": details["group_by_oid"].get(oid, ""),
                    "source": source_by_oid.get(oid, ""),
                }
            )
    pd.DataFrame(exclusions).to_csv(exclusion_path, index=False)

    class_counts = {
        split: dict(
            sorted(
                Counter(
                    merged.loc[merged["split"] == split, "classALeRCE"].astype(str)
                ).items()
            )
        )
        for split in ["train", "validation", "test"]
    }
    group_counts = {
        split: dict(
            sorted(
                Counter(
                    item["class"] for item in assignments if item["split"] == split
                ).items()
            )
        )
        for split in ["train", "validation", "test"]
    }
    class_support = {}
    for class_name in sorted(labels["classALeRCE"].unique()):
        train_groups = group_counts["train"].get(class_name, 0)
        validation_groups = group_counts["validation"].get(class_name, 0)
        test_groups = group_counts["test"].get(class_name, 0)
        class_support[class_name] = {
            "train_groups": train_groups,
            "validation_groups": validation_groups,
            "test_groups": test_groups,
            "status": "WEAK_LABEL_TRAINABLE_EXPERIMENTAL"
            if train_groups >= 50 and validation_groups >= 5 and test_groups >= 5
            else "INSUFFICIENT_GROUP_SUPPORT",
        }

    manifest = {
        "schema_version": "alerce-weak-label-cohort-v1",
        "status": "CANDIDATE_COHORT_BUILT_REQUIRES_SCIENTIFIC_REVIEW",
        "source": {
            "name": "ALeRCE frozen labelled set and feature table",
            "doi": "10.5281/zenodo.4279623",
            "license": "CC BY 4.0",
            "attribution": "Sánchez-Sáez et al. (2020), The ALeRCE Light Curve Classifier",
            "archive_sha256": EXPECTED_ARCHIVE_SHA256,
            "archive_md5": EXPECTED_ARCHIVE_MD5,
            "data_cutoff": "2020-06-09",
            "label_type": "catalogue-derived weak reference labels; not independent astrophysical ground truth",
        },
        "baseline_protection": {
            "frozen_v0_2_unchanged": True,
            "benchmark_oids_excluded_from_development": True,
            "all_known_benchmark_source_groups_excluded": True,
            "benchmark_objects": 150,
            "benchmark_oids_present_in_alerce_labelled_set": details["summary"][
                "benchmark_oids_present_in_source_labels"
            ],
            "benchmark_oids_absent_from_alerce_labelled_set": details["summary"][
                "benchmark_oids_absent_from_source_labels"
            ],
            "benchmark_overlap_audit": details["benchmark_overlap_audit"],
            "benchmark_holdout": "The frozen v0.2 benchmark remains a separate unchanged artifact; it is not reconstructed from the ALeRCE labelled subset.",
            "benchmark_class_counts": dict(
                sorted(Counter(benchmark["class"].astype(str)).items())
            ),
        },
        "identity_and_split": {
            "grouping": "(source, exact id_source) lexical pairs; GAIADR2VS and Oh2015 use recovered source-native IDs",
            "numeric_source_id_unresolved_rows_excluded": True,
            "cross_split_group_overlap_count": details["summary"][
                "cross_split_group_overlap_count"
            ],
            "seed": SPLIT_SEED,
            "fractions_target": {"train": 0.8, "validation": 0.1, "test": 0.1},
            "physical_identity_claim": False,
        },
        "source_id_reconciliation": {
            "evidence_workflow_run_id": args.reconciliation_run_id,
            "evidence_artifact_id": args.reconciliation_artifact_id,
            "archive_sha256": EXPECTED_ARCHIVE_SHA256,
            "binary64_report_schema": numeric_reconciliation.get("schema_version"),
            "numeric_fidelity_report_schema": numeric_fidelity.get("schema_version"),
            "source_native_numeric_id_value_fidelity": numeric_reconciliation.get(
                "source_native_numeric_id_value_fidelity", "NOT_PROVIDED"
            ),
            "numeric_fidelity_status": numeric_fidelity.get(
                "source_native_numeric_id_value_fidelity", "NOT_PROVIDED"
            ),
            "source_checks": {
                name: {
                    "alerce_rows": report.get("alerce_rows"),
                    "recovered_rows": report.get(
                        "recovered_rows", report.get("recovered_unique_tokens")
                    ),
                    "unresolved_rows": report.get(
                        "unresolved_rows",
                        report.get("unresolved_unique_tokens_after_recovery"),
                    ),
                    "status": report.get("status"),
                }
                for name, report in numeric_fidelity.get("source_checks", {}).items()
            },
            "limitations": [
                "The numeric source-ID fidelity report remains NOT_VERIFIED.",
                "Eight Gaia DR2 source-ID rows remain unresolved and are excluded from development splits.",
                "Coordinate corroboration supports candidate recovery but does not prove physical identity.",
            ],
        },
        "features": {
            "152_alerce_reconstructed": {
                "count": 152,
                "feature_names": model_features,
                "status": "RECONSTRUCTED_FROM_PINNED_NOTEBOOK_RULES",
            },
            "142_ztf_candidate": {
                "count": 142,
                "feature_names": ztf_features,
                "status": "CANDIDATE_SUBSET; 10 EXTERNAL/METADATA FEATURES EXCLUDED",
            },
            "baseline_v0_2_42_feature_schema_mapping": "NONE; no automatic mapping",
        },
        "counts": details["summary"],
        "class_counts_by_split": class_counts,
        "group_counts_by_split": group_counts,
        "class_support": class_support,
        "artifacts": split_files,
        "group_assignments_sha256": sha256_file(assignment_path),
        "exclusion_ledger_sha256": sha256_file(exclusion_path),
        "benchmark_overlap_audit_sha256": sha256_file(benchmark_audit_path),
        "training_approval": "EXPERIMENTAL_WEAK_LABEL_TRAINING_ONLY_OWNER_AUTHORIZED_2026-12-21",
        "independent_evaluation_approval": "NOT_GRANTED",
        "scientific_limitations": [
            "ALeRCE labels are catalogue-derived and are not independent astrophysical ground truth.",
            "The 152-feature schema is reconstructed from the pinned public notebook; notebook execution is not reproduced.",
            "The 142-feature subset is a candidate ZTF-only schema; its ten excluded external/metadata fields require review.",
            "The model feature schema is not the frozen v0.2 42-feature schema.",
            "The 150-object frozen benchmark is excluded from all development source groups.",
            "Low-support classes must abstain until independent data increase source-group support.",
            "Source-pair grouping is a conservative leakage control, not proof of physical identity.",
            "The Gaia DR2 numeric source-ID fidelity report remains NOT_VERIFIED; unresolved rows are quarantined.",
            "The 150-object frozen benchmark is maintained separately; only exact OID overlaps in the ALeRCE labelled subset are excluded.",
        ],
    }
    manifest_path = args.output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "manifest": str(manifest_path),
                "status": manifest["status"],
                "counts": manifest["counts"],
                "class_support": manifest["class_support"],
                "artifacts": split_files,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
