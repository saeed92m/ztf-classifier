#!/usr/bin/env python3
"""Acquire and audit the pinned SCoPe Parquet file; never approve training."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import urllib.request
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

EXPECTED_BYTES = 436_156_804
EXPECTED_MD5 = "d310d280134cd3f09e4ceab9799bf3a9"
URLS = (
    "https://zenodo.org/api/records/20057104/files/training_set.parquet/content",
    "https://zenodo.org/records/20057104/files/training_set.parquet?download=1",
)
MAX_BYTES = 500_000_000
ROW_ID_FIELDS = ("ztf_id",)
PHYSICAL_SOURCE_FIELDS = ("obj_id",)
EXTERNAL_CATALOG_FIELDS = ("AllWISE___id", "Gaia_EDR3___id", "PS1_DR1___id")
SCOPE_LABEL_COLUMNS = (
    "variable", "YSO", "periodic", "pulsator", "RR Lyrae", "Cepheid",
    "multi periodic", "sinusoidal", "non-variable", "bogus", "bright star",
    "long timescale", "irregular", "blend", "extended", "eclipsing", "EW",
    "flaring", "ccd artifact", "binary star", "detached eclipsing MS-MS",
    "W UMa", "RR Lyrae ab", "RR Lyrae c", "Delta Scu", "RR Lyrae d",
    "Cepheid type-II", "RS CVn", "EB", "Beta Lyr", "sawtooth",
    "RR Lyrae Blazhko", "EA", "dipping", "wrong period", "double period",
    "AGN", "RV Tau", "LPV", "Mira", "half period", "SRV", "W Virginis",
    "compact binary", "eclipsing WD+dM (NN Ser)", "F", "O", "BL Her",
    "OSARG", "eclipsing sdB+dM (HW Vir)", "ellipsoidal", "Redback pulsar", "CV",
)


def classify_columns(names: list[str]) -> dict[str, list[str]]:
    """Use the exact published SCoPe schema plus conservative name patterns."""
    normalized = {name: re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") for name in names}
    ids = set(ROW_ID_FIELDS + PHYSICAL_SOURCE_FIELDS + EXTERNAL_CATALOG_FIELDS)
    labels = set(SCOPE_LABEL_COLUMNS)
    splits: set[str] = set()
    bands: set[str] = set()
    provenance: set[str] = set()
    for original, name in normalized.items():
        tokens = set(name.split("_"))
        if tokens & {"split", "partition", "subset", "fold"}:
            splits.add(original)
        if name in {"filter", "fid", "band"} or tokens & {"band", "filter"}:
            bands.add(original)
        if tokens & {"catalog", "catalogue", "origin", "provenance", "label_source", "review_source"}:
            provenance.add(original)
        if name in {"obj_id", "ztf_id"} or name.endswith("___id"):
            ids.add(original)
    provenance.difference_update(ids)
    return {
        "row_identifier_fields": sorted(name for name in ROW_ID_FIELDS if name in names),
        "physical_source_identifier_fields": sorted(name for name in PHYSICAL_SOURCE_FIELDS if name in names),
        "external_catalog_identifier_fields": sorted(name for name in EXTERNAL_CATALOG_FIELDS if name in names),
        "identifier_candidates": sorted(ids.intersection(names)),
        "label_candidates": sorted(labels.intersection(names)),
        "split_candidates": sorted(splits),
        "band_candidates": sorted(bands),
        "provenance_candidates": sorted(provenance),
        "missing_expected_label_fields": sorted(set(SCOPE_LABEL_COLUMNS).difference(names)),
    }


def download_verified(path: Path) -> dict[str, Any]:
    failures = []
    for url in URLS:
        md5, sha = hashlib.md5(), hashlib.sha256()
        total = 0
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "ZTF-Classifier-WKS02-SCoPe-Audit/1.0"})
            with urllib.request.urlopen(request, timeout=90) as response, path.open("wb") as stream:
                final_url = response.geturl()
                declared = response.headers.get("Content-Length")
                if declared and int(declared) > MAX_BYTES:
                    raise ValueError("Content-Length exceeds hard download cap")
                while chunk := response.read(1024 * 1024):
                    total += len(chunk)
                    if total > MAX_BYTES:
                        raise ValueError("Downloaded bytes exceed hard download cap")
                    stream.write(chunk)
                    md5.update(chunk)
                    sha.update(chunk)
            if total != EXPECTED_BYTES:
                raise ValueError(f"Size mismatch: {total}")
            if md5.hexdigest() != EXPECTED_MD5:
                raise ValueError(f"Publisher MD5 mismatch: {md5.hexdigest()}")
            return {
                "requested_url": url,
                "final_url": final_url,
                "retrieved_at_utc": datetime.now(UTC).isoformat(),
                "bytes": total,
                "md5": md5.hexdigest(),
                "sha256": sha.hexdigest(),
                "publisher_size_verified": True,
                "publisher_md5_verified": True,
            }
        except Exception as exc:
            failures.append(f"{url}: {type(exc).__name__}: {exc}")
            path.unlink(missing_ok=True)
    raise RuntimeError("Pinned Zenodo download failed: " + " | ".join(failures))


def _union_find_summary(objects: set[str], external_maps: dict[str, dict[str, set[str]]]) -> dict[str, Any]:
    parent = {value: value for value in objects}
    size = {value: 1 for value in objects}

    def find(value: str) -> str:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def union(left: str, right: str) -> None:
        a, b = find(left), find(right)
        if a == b:
            return
        if size[a] < size[b]:
            a, b = b, a
        parent[b] = a
        size[a] += size[b]

    shared_ids = {}
    for field, mapping in external_maps.items():
        shared = {key: values for key, values in mapping.items() if len(values) > 1}
        shared_ids[field] = {
            "shared_external_identifier_count": len(shared),
            "objects_in_shared_identifier_links": len({obj for values in shared.values() for obj in values}),
            "max_objects_per_external_identifier": max((len(values) for values in shared.values()), default=0),
        }
        for values in shared.values():
            ordered = sorted(values)
            for other in ordered[1:]:
                union(ordered[0], other)

    component_sizes = Counter(size[find(value)] for value in objects)
    return {
        "method": "candidate connected components from exact obj_id plus shared exact external catalogue IDs; no positional inference",
        "object_ids": len(objects),
        "candidate_components": len(component_sizes),
        "components_with_multiple_obj_ids": sum(count for component_size, count in component_sizes.items() if component_size > 1),
        "largest_component_obj_id_count": max(component_sizes, default=0),
        "component_size_histogram": dict(sorted((str(k), v) for k, v in component_sizes.items())),
        "shared_external_ids_by_namespace": shared_ids,
        "interpretation": "Candidate identity grouping only. Shared catalogue identifiers require scientific review before they are accepted as physical-source equivalence.",
    }


def audit_parquet(path: Path) -> dict[str, Any]:
    try:
        import pyarrow.compute as pc
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise RuntimeError("pyarrow is required") from exc

    parquet = pq.ParquetFile(path)
    schema = parquet.schema_arrow
    names = list(schema.names)
    candidates = classify_columns(names)
    label_names = candidates["label_candidates"]
    obj_field = "obj_id" if "obj_id" in names else None
    row_id_fields = candidates["row_identifier_fields"]
    ext_fields = candidates["external_catalog_identifier_fields"]
    filter_field = "filter" if "filter" in names else (candidates["band_candidates"][0] if candidates["band_candidates"] else None)
    selected = set(label_names + candidates["identifier_candidates"] + candidates["split_candidates"] + candidates["band_candidates"])
    selected.update(name for name in ("ra", "dec", "field", "ccd", "quad") if name in names)

    nulls: Counter[str] = Counter()
    value_counts: dict[str, Counter[str]] = {name: Counter() for name in selected}
    id_values: dict[str, set[str]] = {name: set() for name in candidates["identifier_candidates"]}
    id_occurrences: dict[str, Counter[str]] = {name: Counter() for name in candidates["identifier_candidates"]}
    object_rows: Counter[str] = Counter()
    object_filters: dict[str, set[str]] = {}
    object_filter_rows: Counter[tuple[str, str]] = Counter()
    object_coordinate_bounds: dict[str, list[float]] = {}
    external_maps: dict[str, dict[str, set[str]]] = {name: {} for name in ext_fields}
    label_profiles: dict[str, dict[str, Any]] = {
        name: {
            "rows": 0, "null_rows": 0, "finite_rows": 0, "min": None, "max": None,
            "sum": 0.0, "exact_zero_rows": 0, "exact_one_rows": 0,
            "fractional_rows": 0, "negative_rows": 0, "greater_than_one_rows": 0,
            "distinct_values_sample": set(),
        } for name in label_names
    }
    label_first_by_object: dict[str, tuple[float | None, ...]] = {}
    label_inconsistent_objects: dict[str, set[str]] = {name: set() for name in label_names}
    rows_seen = 0

    for batch in parquet.iter_batches(batch_size=32768):
        rows_seen += batch.num_rows
        for index, field in enumerate(schema):
            arr = batch.column(index)
            nulls[field.name] += int(pc.sum(pc.is_null(arr)).as_py() or 0)
            if field.name in value_counts:
                for value in arr.to_pylist():
                    if value is not None:
                        token = json.dumps(value, sort_keys=True, default=str, separators=(",", ":")) if isinstance(value, (dict, list)) else str(value)
                        counts = value_counts[field.name]
                        if len(counts) < 500 or token in counts:
                            counts[token] += 1

        if obj_field is None:
            continue
        obj_values = batch.column(names.index(obj_field)).to_pylist()
        filter_values = batch.column(names.index(filter_field)).to_pylist() if filter_field else [None] * batch.num_rows
        ra_values = batch.column(names.index("ra")).to_pylist() if "ra" in names else [None] * batch.num_rows
        dec_values = batch.column(names.index("dec")).to_pylist() if "dec" in names else [None] * batch.num_rows
        label_arrays = {name: batch.column(names.index(name)).to_pylist() for name in label_names}
        ext_arrays = {name: batch.column(names.index(name)).to_pylist() for name in ext_fields}
        for id_name in candidates["identifier_candidates"]:
            for value in batch.column(names.index(id_name)).to_pylist():
                if value is not None:
                    token = str(value)
                    id_values[id_name].add(token)
                    id_occurrences[id_name][token] += 1

        for row_index, obj_value in enumerate(obj_values):
            if obj_value is None:
                continue
            obj_id = str(obj_value)
            object_rows[obj_id] += 1
            if filter_values[row_index] is not None:
                filter_value = str(filter_values[row_index])
                object_filters.setdefault(obj_id, set()).add(filter_value)
                object_filter_rows[(obj_id, filter_value)] += 1
            ra, dec = ra_values[row_index], dec_values[row_index]
            if ra is not None and dec is not None:
                bounds = object_coordinate_bounds.setdefault(obj_id, [float(ra), float(ra), float(dec), float(dec)])
                bounds[0] = min(bounds[0], float(ra))
                bounds[1] = max(bounds[1], float(ra))
                bounds[2] = min(bounds[2], float(dec))
                bounds[3] = max(bounds[3], float(dec))

            for field, values in ext_arrays.items():
                value = values[row_index]
                if value is None:
                    continue
                token = str(value)
                external_maps[field].setdefault(token, set()).add(obj_id)

            current_labels = []
            for name in label_names:
                value = label_arrays[name][row_index]
                profile = label_profiles[name]
                profile["rows"] += 1
                if value is None:
                    profile["null_rows"] += 1
                    current_labels.append(None)
                    continue
                number = float(value)
                if not math.isfinite(number):
                    profile["null_rows"] += 1
                    current_labels.append(None)
                    continue
                profile["finite_rows"] += 1
                profile["sum"] += number
                profile["min"] = number if profile["min"] is None else min(profile["min"], number)
                profile["max"] = number if profile["max"] is None else max(profile["max"], number)
                profile["exact_zero_rows"] += number == 0.0
                profile["exact_one_rows"] += number == 1.0
                profile["fractional_rows"] += 0.0 < number < 1.0
                profile["negative_rows"] += number < 0.0
                profile["greater_than_one_rows"] += number > 1.0
                if len(profile["distinct_values_sample"]) < 1000:
                    profile["distinct_values_sample"].add(number)
                current_labels.append(number)

            label_tuple = tuple(current_labels)
            previous = label_first_by_object.get(obj_id)
            if previous is None:
                label_first_by_object[obj_id] = label_tuple
            else:
                for index, name in enumerate(label_names):
                    if previous[index] != label_tuple[index]:
                        label_inconsistent_objects[name].add(obj_id)

    id_report: dict[str, Any] = {}
    for name, unique in id_values.items():
        id_report[name] = {
            "physical_type": str(schema.field(name).type),
            "null_rows": nulls[name],
            "unique_non_null_values": len(unique),
            "repeated_values": sum(count > 1 for count in id_occurrences[name].values()),
            "max_occurrences_per_value": max(id_occurrences[name].values(), default=0),
            "sorted_value_set_sha256": hashlib.sha256("\n".join(sorted(unique)).encode()).hexdigest(),
            "raw_values_emitted": False,
        }

    object_count_distribution = Counter(object_rows.values())
    filter_count_distribution = Counter(len(values) for values in object_filters.values())
    duplicate_object_filter_pairs = sum(count > 1 for count in object_filter_rows.values())
    duplicate_object_filter_rows = sum(count - 1 for count in object_filter_rows.values() if count > 1)
    external_identity = _union_find_summary(set(object_rows), external_maps) if object_rows else None

    label_report = {}
    for name, profile in label_profiles.items():
        finite = profile["finite_rows"]
        label_report[name] = {
            **{key: value for key, value in profile.items() if key != "distinct_values_sample" and key != "sum"},
            "mean": profile["sum"] / finite if finite else None,
            "distinct_values_sample_count": len(profile["distinct_values_sample"]),
            "distinct_values_sample": sorted(profile["distinct_values_sample"])[:100],
            "objects_with_label_value_variation_across_lightcurves": len(label_inconsistent_objects[name]),
        }

    schema_rows = [{"name": f.name, "type": str(f.type), "nullable": f.nullable, "null_rows": nulls[f.name]} for f in schema]
    schema_sha = hashlib.sha256(json.dumps(schema_rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    missing_provenance = not candidates["provenance_candidates"]
    return {
        "row_count": parquet.metadata.num_rows,
        "rows_streamed": rows_seen,
        "row_group_count": parquet.metadata.num_row_groups,
        "schema_column_count": len(schema),
        "schema_sha256": schema_sha,
        "schema": schema_rows,
        "candidate_fields": candidates,
        "identifier_audits": id_report,
        "physical_source_group_audit": {
            "grouping_field": obj_field,
            "unique_obj_ids": len(object_rows),
            "obj_ids_with_multiple_lightcurve_rows": sum(count > 1 for count in object_rows.values()),
            "max_lightcurve_rows_per_obj_id": max(object_rows.values(), default=0),
            "lightcurve_rows_per_obj_id_histogram": dict(sorted((str(k), v) for k, v in object_count_distribution.items())),
            "distinct_filter_count_per_obj_id_histogram": dict(sorted((str(k), v) for k, v in filter_count_distribution.items())),
            "obj_id_filter_pairs_with_multiple_rows": duplicate_object_filter_pairs,
            "extra_rows_in_repeated_obj_id_filter_pairs": duplicate_object_filter_rows,
            "coordinate_bounds_available_for_obj_ids": len(object_coordinate_bounds),
            "external_catalog_identity_graph": external_identity,
            "interpretation": "obj_id is the source-level grouping candidate. ztf_id is treated as a light-curve row identifier, not as the physical-source grouping key.",
        },
        "label_value_profiles": label_report,
        "split_value_counts": {name: dict(sorted(value_counts[name].items())) for name in candidates["split_candidates"]},
        "band_value_counts": {name: dict(sorted(value_counts[name].items())) for name in candidates["band_candidates"]},
        "label_provenance": {
            "per_assertion_provenance_fields": candidates["provenance_candidates"],
            "status": "NO_PER_ASSERTION_PROVENANCE_FIELD_DETECTED" if missing_provenance else "CANDIDATE_FIELDS_REQUIRE_SEMANTIC_REVIEW",
            "interpretation": "The paper describes mixed catalogue, seed-manual and active-learning review provenance. The Parquet schema must carry per-object provenance to support source-level lineage; column-name absence does not prove no provenance exists outside this file.",
        },
        "published_split_audit": {
            "split_columns": candidates["split_candidates"],
            "status": "NOT_MEASURABLE_FROM_PARQUET" if not candidates["split_candidates"] else "MEASURED",
            "note": "The paper reports an 81/9/10 row split. This Parquet file contains no split assignment field, so the published membership cannot be checked here.",
        },
        "null_summary": {
            "columns_with_nulls": sum(count > 0 for count in nulls.values()),
            "total_null_cells": sum(nulls.values()),
            "null_counts_by_column": {name: count for name, count in nulls.items() if count},
        },
        "interpretation_limits": [
            "The 53 SCoPe taxonomy columns are numeric label assertions; their probability/score semantics require validation against the paper and source code.",
            "SCoPe labels are multilabel and mix ontological and phenomenological taxonomies; do not force them into the frozen 15-class taxonomy.",
            "obj_id is a source-level grouping candidate; external catalogue identifiers create candidate links, not proven physical identity.",
            "The Parquet file does not include published split membership; no claim of publisher split leakage or isolation is made.",
            "No label is automatically mapped to the frozen project taxonomy.",
            "No training or independent-evaluation approval is granted by this audit.",
        ],
    }


def write_reports(output: Path, acquisition: dict[str, Any], audit: dict[str, Any]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    report = {
        "report_id": "ZTF-P6-WKS02-SCOPE-FILE-AUDIT-001",
        "report_version": "0.2.0",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "source": {
            "name": "ZTF Source Classification Project (SCoPe)",
            "record_id": "20057104",
            "record_version": "1.1.2",
            "concept_doi": "10.5281/zenodo.8410825",
            "version_doi": "10.5281/zenodo.20057104",
            "paper_doi": "10.3847/1538-4365/ad33c6",
            "license_record": "CC BY 4.0",
        },
        "acquisition": acquisition,
        "parquet_audit": audit,
        "training_approval": "NOT_GRANTED",
        "independent_evaluation_approval": "NOT_GRANTED",
        "wks02_status": "BLOCKED_PENDING_LABEL_SEMANTICS_IDENTITY_AND_RIGHTS_REVIEW",
    }
    (output / "scope_file_audit.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# SCoPe exact-file audit",
        "",
        "- Zenodo record/version: 20057104 / 1.1.2",
        f"- Retrieved bytes: {acquisition['bytes']:,}",
        f"- Publisher MD5 verified: {acquisition['md5']}",
        f"- SHA-256: {acquisition['sha256']}",
        f"- Rows: {audit['row_count']:,}",
        f"- Columns: {audit['schema_column_count']:,}",
        f"- Schema SHA-256: {audit['schema_sha256']}",
        f"- Source-level obj_id groups: {audit['physical_source_group_audit']['unique_obj_ids']:,}",
        f"- Lightcurve rows per obj_id: {audit['physical_source_group_audit']['lightcurve_rows_per_obj_id_histogram']}",
        f"- Label fields: {len(audit['candidate_fields']['label_candidates'])}",
        f"- Split audit: {audit['published_split_audit']['status']}",
        f"- Per-label provenance: {audit['label_provenance']['status']}",
        "",
        "## Identity and group audit",
        "",
    ]
    identity = audit["physical_source_group_audit"]
    lines.extend([
        f"- obj_id groups: {identity['unique_obj_ids']:,}",
        f"- Groups with multiple light-curve rows: {identity['obj_ids_with_multiple_lightcurve_rows']:,}",
        f"- Maximum rows per obj_id: {identity['max_lightcurve_rows_per_obj_id']}",
        f"- obj_id/filter pairs with multiple rows: {identity['obj_id_filter_pairs_with_multiple_rows']:,}",
        f"- Candidate external-ID component summary: {identity['external_catalog_identity_graph']}",
        "",
        "## Label score profile",
        "",
    ])
    for name, profile in audit["label_value_profiles"].items():
        lines.append(
            f"- {name}: finite={profile['finite_rows']:,}; min={profile['min']}; "
            f"max={profile['max']}; mean={profile['mean']}; "
            f"fractional={profile['fractional_rows']:,}; "
            f"objects with across-lightcurve variation={profile['objects_with_label_value_variation_across_lightcurves']:,}"
        )
    lines.extend([
        "",
        "## Decision limits",
        "",
        "- This report does not establish independent astrophysical truth.",
        "- It does not approve mapping to the frozen 15-class taxonomy.",
        "- It does not approve the published split as group-safe.",
        "- It does not grant training or independent-evaluation approval.",
        "- Raw Parquet bytes are removed before artifact upload.",
    ])
    (output / "scope_file_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--download-path", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        if not args.download:
            raise ValueError("Only pinned Zenodo acquisition is supported.")
        acquisition = download_verified(args.download_path)
        audit = audit_parquet(args.download_path)
        write_reports(args.output_dir, acquisition, audit)
    except Exception as exc:
        print(f"SCoPe audit failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(
        f"SCoPe audit completed: {audit['row_count']} rows; "
        f"{audit['schema_column_count']} columns; "
        f"{audit['physical_source_group_audit']['unique_obj_ids']} obj_id groups"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
