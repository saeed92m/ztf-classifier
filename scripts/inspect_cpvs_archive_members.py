"""Inspect pinned CPVS ZIP archives without extracting or retaining source data.

The output contains archive/member metadata and bounded text-header samples only.
It does not compare membership or establish a scientific root cause.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

MAX_MEMBERS = 100
MAX_TOTAL_UNCOMPRESSED_BYTES = 2_000_000_000
MAX_MEMBER_UNCOMPRESSED_BYTES = 1_000_000_000
SAMPLE_BYTES = 8192
MAX_SAMPLE_LINES = 5
MAX_SAMPLE_LINE_CHARS = 300
TEXT_SUFFIXES = {".csv", ".dat", ".json", ".md", ".txt", ".tsv"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _text_sample(archive: zipfile.ZipFile, info: zipfile.ZipInfo) -> dict[str, Any]:
    with archive.open(info) as handle:
        sample = handle.read(SAMPLE_BYTES)
    decoded = sample.decode("utf-8-sig", errors="replace")
    lines = decoded.splitlines()
    first_line = lines[0][:MAX_SAMPLE_LINE_CHARS] if lines else ""
    delimiter = max(("\t", ",", ";", "|"), key=first_line.count)
    if first_line.count(delimiter) == 0:
        delimiter = None
        columns = first_line.split()
    else:
        columns = next(csv.reader([first_line], delimiter=delimiter))
    return {
        "sample_bytes_read": len(sample),
        "first_line_prefix": first_line,
        "delimiter_candidate": delimiter,
        "header_columns_candidate": [column.strip() for column in columns],
        "sample_lines": [
            line[:MAX_SAMPLE_LINE_CHARS] for line in lines[:MAX_SAMPLE_LINES]
        ],
        "sample_truncated": info.file_size > len(sample),
    }


def _inspect_zip(path: Path, label: str) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"{label} archive not found: {path}")
    with zipfile.ZipFile(path) as archive:
        infos = [info for info in archive.infolist() if not info.is_dir()]
        if len(infos) > MAX_MEMBERS:
            raise RuntimeError(
                f"{label} archive has {len(infos)} members; limit is {MAX_MEMBERS}"
            )
        total_uncompressed = sum(info.file_size for info in infos)
        if total_uncompressed > MAX_TOTAL_UNCOMPRESSED_BYTES:
            raise RuntimeError(
                f"{label} archive expands to {total_uncompressed} bytes; "
                f"limit is {MAX_TOTAL_UNCOMPRESSED_BYTES}"
            )

        members: list[dict[str, Any]] = []
        for info in sorted(infos, key=lambda item: item.filename):
            if info.file_size > MAX_MEMBER_UNCOMPRESSED_BYTES:
                raise RuntimeError(
                    f"{label} member {info.filename} exceeds the "
                    f"{MAX_MEMBER_UNCOMPRESSED_BYTES}-byte limit"
                )
            member: dict[str, Any] = {
                "name": info.filename,
                "basename": Path(info.filename).name,
                "compressed_bytes": info.compress_size,
                "uncompressed_bytes": info.file_size,
                "crc32": f"{info.CRC:08x}",
                "text_sample": None,
            }
            if Path(info.filename).suffix.lower() in TEXT_SUFFIXES:
                member["text_sample"] = _text_sample(archive, info)
            members.append(member)

    return {
        "label": label,
        "filename": path.name,
        "archive_size_bytes": path.stat().st_size,
        "archive_sha256": _sha256(path),
        "member_count": len(members),
        "total_uncompressed_bytes": total_uncompressed,
        "members": members,
    }


def inspect_cpvs_archives(parent_archive: Path, published_archive: Path) -> dict[str, Any]:
    parent = _inspect_zip(parent_archive, "parent_table2")
    published = _inspect_zip(published_archive, "published_membership")

    parent_basenames = {member["basename"] for member in parent["members"]}
    if "Table2.txt" not in parent_basenames:
        raise RuntimeError("parent archive does not contain the expected Table2.txt member")

    published_text_members = [
        member
        for member in published["members"]
        if member["text_sample"] is not None
    ]
    if not published_text_members:
        raise RuntimeError("published membership archive has no inspectable text members")

    return {
        "schema_version": "1.0",
        "inspected_at_utc": datetime.now(UTC).isoformat(),
        "purpose": "archive member and schema inventory only; no membership comparison",
        "limits": {
            "max_members": MAX_MEMBERS,
            "max_total_uncompressed_bytes": MAX_TOTAL_UNCOMPRESSED_BYTES,
            "max_member_uncompressed_bytes": MAX_MEMBER_UNCOMPRESSED_BYTES,
            "sample_bytes_per_text_member": SAMPLE_BYTES,
            "raw_archives_retained_in_artifact": False,
        },
        "parent_table2": parent,
        "published_membership": published,
        "next_step": (
            "Review the member names and header candidates. Do not compare IDs until "
            "the exact identifier columns and crosswalk semantics are approved."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent-archive", type=Path, required=True)
    parser.add_argument("--published-archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    report = inspect_cpvs_archives(args.parent_archive, args.published_archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
