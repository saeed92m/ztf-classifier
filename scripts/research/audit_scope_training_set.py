#!/usr/bin/env python3
"""Acquire and audit the pinned SCoPe Parquet file; never approve training."""
from __future__ import annotations

import argparse
import hashlib
import json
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


def classify_columns(names: list[str]) -> dict[str, list[str]]:
    result = {"identifier_candidates": [], "label_candidates": [], "split_candidates": [], "band_candidates": [], "provenance_candidates": []}
    for original in names:
        name = re.sub(r"[^a-z0-9]+", "_", original.lower()).strip("_")
        tokens = set(name.split("_"))
        if name in {"id", "oid", "objectid", "object_id", "sourceid", "source_id", "ztfid", "ztf_id"} or {"source", "id"} <= tokens or {"object", "id"} <= tokens or name.endswith(("_source_id", "_object_id")):
            result["identifier_candidates"].append(original)
        if tokens & {"label", "class", "classification", "ontology", "phenomenology", "taxonomy"} or name in {"type", "subtype"}:
            result["label_candidates"].append(original)
        if tokens & {"split", "partition", "subset", "fold"}:
            result["split_candidates"].append(original)
        if tokens & {"band", "filter"}:
            result["band_candidates"].append(original)
        if tokens & {"catalog", "catalogue", "origin", "provenance", "source"}:
            result["provenance_candidates"].append(original)
    result["provenance_candidates"] = [name for name in result["provenance_candidates"] if name not in result["identifier_candidates"]]
    return {key: sorted(set(values)) for key, values in result.items()}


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
    candidate_fields = set(sum(candidates.values(), []))
    nulls: Counter[str] = Counter()
    values: dict[str, Counter[str]] = {name: Counter() for name in candidate_fields}
    ids: dict[str, set[str]] = {name: set() for name in candidates["identifier_candidates"]}
    occurrences: dict[str, Counter[str]] = {name: Counter() for name in candidates["identifier_candidates"]}
    split_sets: dict[str, dict[str, set[str]]] = {name: {} for name in candidates["identifier_candidates"]}
    rows = 0
    for batch in parquet.iter_batches(batch_size=32768):
        rows += batch.num_rows
        for index, field in enumerate(schema):
            arr = batch.column(index)
            nulls[field.name] += int(pc.sum(pc.is_null(arr)).as_py() or 0)
            if field.name not in candidate_fields:
                continue
            for value in arr.to_pylist():
                if value is None:
                    continue
                token = json.dumps(value, sort_keys=True, default=str, separators=(",", ":")) if isinstance(value, (dict, list)) else str(value)
                if field.name in values and (len(values[field.name]) < 500 or token in values[field.name]):
                    values[field.name][token] += 1
                if field.name in ids:
                    ids[field.name].add(token)
                    occurrences[field.name][token] += 1
        for id_name in candidates["identifier_candidates"]:
            for split_name in candidates["split_candidates"]:
                id_values = batch.column(names.index(id_name)).to_pylist()
                split_values = batch.column(names.index(split_name)).to_pylist()
                for object_id, split_value in zip(id_values, split_values, strict=True):
                    if object_id is not None and split_value is not None:
                        key, split = str(object_id), str(split_value)
                        split_sets[id_name].setdefault(key, set()).add(split)
    id_report = {}
    for name, unique in ids.items():
        overlaps = sum(len(groups) > 1 for groups in split_sets[name].values())
        id_report[name] = {
            "physical_type": str(schema.field(name).type),
            "identifier_key_status": "EXACT_STRING_CANDIDATE" if str(schema.field(name).type) in {"string", "large_string"} else "NOT_EXACT_STRING_KEY_REQUIRES_REVIEW",
            "raw_identifier_values_emitted": False,
            "null_rows": nulls[name],
            "unique_non_null_values": len(unique),
            "repeated_values": sum(count > 1 for count in occurrences[name].values()),
            "max_occurrences_per_value": max(occurrences[name].values(), default=0),
            "sorted_value_set_sha256": hashlib.sha256("\n".join(sorted(unique)).encode()).hexdigest(),
            "published_split_overlap_unique_ids": overlaps if candidates["split_candidates"] else None,
            "published_split_overlap_status": "MEASURED" if candidates["split_candidates"] else "NO_SPLIT_COLUMN_IN_FILE",
        }
    schema_rows = [{"name": f.name, "type": str(f.type), "nullable": f.nullable, "null_rows": nulls[f.name]} for f in schema]
    schema_sha = hashlib.sha256(json.dumps(schema_rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {
        "row_count": parquet.metadata.num_rows,
        "rows_streamed": rows,
        "row_group_count": parquet.metadata.num_row_groups,
        "schema_sha256": schema_sha,
        "schema": schema_rows,
        "candidate_fields": candidates,
        "identifier_audits": id_report,
        "label_value_counts": {n: dict(sorted(values[n].items())) for n in candidates["label_candidates"]},
        "split_value_counts": {n: dict(sorted(values[n].items())) for n in candidates["split_candidates"]},
        "band_value_counts": {n: dict(sorted(values[n].items())) for n in candidates["band_candidates"]},
        "provenance_value_counts": {n: dict(sorted(values[n].items())) for n in candidates["provenance_candidates"]},
        "limitations": [
            "Column-name matching identifies candidate fields only; it does not prove physical-source identity or label semantics.",
            "Repeated identifiers may represent multiple light curves, not duplicate defects.",
            "No split leakage can be measured if no split column exists in the Parquet file.",
            "No source label is automatically mapped to the frozen 15-class taxonomy.",
        ],
    }


def write_reports(output: Path, acquisition: dict[str, Any], audit: dict[str, Any]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    report = {
        "report_id": "ZTF-P6-WKS02-SCOPE-FILE-AUDIT-001",
        "report_version": "0.1.0",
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
        "wks02_status": "BLOCKED_PENDING_SCIENTIFIC_REVIEW",
    }
    (output / "scope_file_audit.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# SCoPe exact-file audit",
        "",
        f"- Zenodo record/version: 20057104 / 1.1.2",
        f"- Retrieved bytes: {acquisition['bytes']:,}",
        f"- Publisher MD5 verified: {acquisition['md5']}",
        f"- SHA-256: {acquisition['sha256']}",
        f"- Rows: {audit['row_count']:,}",
        f"- Row groups: {audit['row_group_count']:,}",
        f"- Schema SHA-256: {audit['schema_sha256']}",
        f"- Identifier candidates: {', '.join(audit['candidate_fields']['identifier_candidates']) or 'none'}",
        f"- Label candidates: {', '.join(audit['candidate_fields']['label_candidates']) or 'none'}",
        f"- Split candidates: {', '.join(audit['candidate_fields']['split_candidates']) or 'none'}",
        "",
        "## Identifier audit",
        "",
    ]
    for name, item in audit["identifier_audits"].items():
        lines.append(f"- {name} ({item['physical_type']}): {item['unique_non_null_values']:,} unique; {item['repeated_values']:,} repeated; max multiplicity {item['max_occurrences_per_value']}; split overlap {item['published_split_overlap_status']} ({item['published_split_overlap_unique_ids']}).")
    lines.extend(["", "## Label value summaries", ""])
    for name, counts in audit["label_value_counts"].items():
        lines.append(f"### {name}")
        lines.extend([f"- {label}: {count:,}" for label, count in counts.items()] or ["- No non-null values"])
        lines.append("")
    lines.extend([
        "## Decision limits",
        "",
        "- This report does not establish independent astrophysical truth.",
        "- It does not approve mapping to the frozen 15-class taxonomy.",
        "- It does not approve the publisher split as group-safe.",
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
    print(f"SCoPe audit completed: {audit['row_count']} rows; schema SHA-256 {audit['schema_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
