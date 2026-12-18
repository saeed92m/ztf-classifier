"""Inspect CPVS parent, published-membership and retained candidate evidence.

This step verifies source inventories and prior evidence hashes. It does not
recompute membership until the parent Table2 crosswalk schema is confirmed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any

EXPECTED_SELECTED_SHA256 = (
    "699ff34bcf8dd4b5043eed48384973cb5109fd86ca260f831a502097370238df"
)
EXPECTED_PARENT_METADATA_SHA256 = (
    "3675b1274f73fcb15d47e7a780f194ef8fa335cd248c6ff53ea4f01559c86591"
)
EXPECTED_SELECTION_DIAGNOSTICS_SHA256 = (
    "7e763d8804a57d75d1633d0a4089a4a6ac5aa40bb4695964d35e645b67ad5b61"
)
EXPECTED_SELECTED_DIAGNOSTIC_SHA256 = (
    "7c6ae465f3316f1c9e547e56911abe63af709fc739434477f7fe62845201e965"
)
EXPECTED_PARENT_TABLE2_SHA256 = (
    "0f3ca5d4e71f674c38b3c08553c12cca0c32d2d31f776166ab29ce80a75cf138"
)
EXPECTED_CANDIDATE_COUNT = 741786
EXPECTED_CANDIDATE_ONLY_COUNT = 11602
EXPECTED_PARENT_ROWS = 781602
EXPECTED_PUBLISHED_ROWS = 730184


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _inspect_parent_archive(path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(path) as archive:
        infos = [info for info in archive.infolist() if not info.is_dir()]
        if len(infos) > 100:
            raise RuntimeError(f"parent Table2 archive has too many members: {len(infos)}")
        matches = [info for info in infos if Path(info.filename).name == "Table2.txt"]
        if len(matches) != 1:
            raise RuntimeError(
                "parent Table2 archive must contain exactly one Table2.txt member"
            )
        info = matches[0]
        if info.file_size > 1_000_000_000:
            raise RuntimeError("parent Table2 member exceeds the 1 GB inspection limit")
        with archive.open(info) as handle:
            sample = handle.read(8192)
        lines = sample.decode("utf-8-sig", errors="replace").splitlines()
        return {
            "archive_filename": path.name,
            "archive_size_bytes": path.stat().st_size,
            "archive_sha256": _sha256(path),
            "member_count": len(infos),
            "member_names": sorted(info.filename for info in infos),
            "table2_member": info.filename,
            "table2_uncompressed_bytes": info.file_size,
            "table2_sample_lines": [line[:300] for line in lines[:5]],
            "sample_bytes_read": len(sample),
            "sample_truncated": info.file_size > len(sample),
        }


def _inspect_candidate_artifact(root: Path) -> dict[str, Any]:
    data_dir = root / "ztf_periodic_730k"
    parent_dir = root / "ztf_periodic_781k"
    selected_path = data_dir / "selected.tsv"
    diagnostics_path = data_dir / "selection_diagnostics.json"
    membership_path = data_dir / "membership_audit.json"
    parent_metadata_path = data_dir / "parent_metadata.tsv"
    selected_diagnostic_path = data_dir / "selected.tsv.diagnostic.json"
    parent_acquisition_path = parent_dir / "Table2.txt.zip.acquisition.json"

    required = [
        selected_path,
        diagnostics_path,
        membership_path,
        parent_metadata_path,
        selected_diagnostic_path,
        parent_acquisition_path,
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"retained CPVS artifact is missing files: {missing}")

    selected_hash = _sha256(selected_path)
    parent_metadata_hash = _sha256(parent_metadata_path)
    diagnostics_hash = _sha256(diagnostics_path)
    selected_diagnostic_hash = _sha256(selected_diagnostic_path)
    if selected_hash != EXPECTED_SELECTED_SHA256:
        raise RuntimeError("retained selected.tsv SHA-256 does not match the pinned artifact")
    if parent_metadata_hash != EXPECTED_PARENT_METADATA_SHA256:
        raise RuntimeError("retained parent_metadata.tsv SHA-256 does not match the pinned artifact")
    if diagnostics_hash != EXPECTED_SELECTION_DIAGNOSTICS_SHA256:
        raise RuntimeError("retained selection_diagnostics.json SHA-256 does not match")
    if selected_diagnostic_hash != EXPECTED_SELECTED_DIAGNOSTIC_SHA256:
        raise RuntimeError("retained selected.tsv diagnostic SHA-256 does not match")

    selected_ids: set[str] = set()
    with selected_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != ["SourceID"]:
            raise RuntimeError(f"unexpected selected.tsv columns: {reader.fieldnames}")
        for row in reader:
            source_id = row["SourceID"].strip()
            if not source_id:
                raise RuntimeError("selected.tsv contains an empty SourceID")
            if source_id in selected_ids:
                raise RuntimeError(f"selected.tsv contains duplicate SourceID {source_id}")
            selected_ids.add(source_id)
    if len(selected_ids) != EXPECTED_CANDIDATE_COUNT:
        raise RuntimeError(
            f"selected.tsv row count mismatch: expected {EXPECTED_CANDIDATE_COUNT}, "
            f"got {len(selected_ids)}"
        )

    diagnostics = json.loads(diagnostics_path.read_text(encoding="utf-8"))
    candidate_only = diagnostics["candidate_only_all_objects"]
    candidate_only_ids = {str(item["source_id"]) for item in candidate_only}
    if len(candidate_only) != EXPECTED_CANDIDATE_ONLY_COUNT:
        raise RuntimeError(
            f"candidate-only diagnostics count mismatch: expected "
            f"{EXPECTED_CANDIDATE_ONLY_COUNT}, got {len(candidate_only)}"
        )
    if len(candidate_only_ids) != EXPECTED_CANDIDATE_ONLY_COUNT:
        raise RuntimeError("candidate-only diagnostics contain duplicate SourceIDs")

    membership = json.loads(membership_path.read_text(encoding="utf-8"))
    selected_diagnostic = json.loads(
        selected_diagnostic_path.read_text(encoding="utf-8")
    )
    if selected_diagnostic["candidate_sha256"] != selected_hash:
        raise RuntimeError("selected.tsv diagnostic hash does not match selected.tsv")
    if selected_diagnostic["observed_selected_rows"] != EXPECTED_CANDIDATE_COUNT:
        raise RuntimeError("selected.tsv diagnostic row count does not match candidate list")
    parent_acquisition = json.loads(
        parent_acquisition_path.read_text(encoding="utf-8")
    )
    prior_parent_sha256 = parent_acquisition["artifact"]["sha256"]
    if prior_parent_sha256 != EXPECTED_PARENT_TABLE2_SHA256:
        raise RuntimeError("retained parent Table2 acquisition SHA-256 does not match")

    if membership["candidate_count"] != EXPECTED_CANDIDATE_COUNT:
        raise RuntimeError("prior membership audit candidate count is inconsistent")
    if membership["published_count"] != EXPECTED_PUBLISHED_ROWS:
        raise RuntimeError("prior membership audit published count is inconsistent")
    if membership["intersection_count"] != EXPECTED_PUBLISHED_ROWS:
        raise RuntimeError("prior membership audit intersection count is inconsistent")
    if membership["candidate_only_count"] != EXPECTED_CANDIDATE_ONLY_COUNT:
        raise RuntimeError("prior membership audit candidate-only count is inconsistent")
    if membership["published_only_count"] != 0:
        raise RuntimeError("prior membership audit reports unexpected published-only IDs")
    if membership["published_unmapped_name_count"] != 0:
        raise RuntimeError("prior membership audit reports unmapped published names")
    if membership["published_duplicate_name_count"] != 0:
        raise RuntimeError("prior membership audit reports duplicate published names")
    if membership["parent_name_mapping_count"] != EXPECTED_PARENT_ROWS:
        raise RuntimeError("prior membership audit parent mapping count is inconsistent")
    if membership["published_mapped_sourceid_count"] != EXPECTED_PUBLISHED_ROWS:
        raise RuntimeError("prior membership audit mapped membership count is inconsistent")
    if selected_diagnostic["expected_selected_rows"] != EXPECTED_PUBLISHED_ROWS:
        raise RuntimeError("selected.tsv diagnostic expected count is inconsistent")
    if not candidate_only_ids.issubset(selected_ids):
        raise RuntimeError("candidate-only diagnostic IDs are not a subset of selected.tsv")

    parent_sequences: set[int] = set()
    physical_lines = 0
    with parent_metadata_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            physical_lines += 1
            if line.startswith("#") or not line.strip():
                continue
            first_field = line.rstrip("\r\n").split("\t", 1)[0].strip()
            try:
                parent_sequences.add(int(first_field))
            except ValueError:
                # VizieR column header and separator rows are not data.
                continue

    if len(parent_sequences) != EXPECTED_PARENT_ROWS:
        raise RuntimeError(
            f"parent metadata row count mismatch: expected {EXPECTED_PARENT_ROWS}, "
            f"got {len(parent_sequences)}"
        )
    seq_min = min(parent_sequences)
    seq_max = max(parent_sequences)
    seq_gaps = sorted(set(range(seq_min, seq_max + 1)) - parent_sequences)

    residual = diagnostics["candidate_only_residual_analysis"]
    if residual["both_parent_mean_magnitudes_nonzero_count"] != 17:
        raise RuntimeError("candidate-only parent mean-magnitude diagnostic count changed")
    if residual["both_parent_mean_magnitudes_zero_or_one_zero_count"] != 11585:
        raise RuntimeError("candidate-only missing/zero mean-magnitude diagnostic count changed")
    return {
        "candidate_count": len(selected_ids),
        "candidate_selected_tsv_sha256": selected_hash,
        "candidate_only_count": len(candidate_only_ids),
        "candidate_only_diagnostics_sha256": diagnostics_hash,
        "candidate_only_sample_count": len(
            diagnostics.get("candidate_only_sample_by_source_id", [])
        ),
        "membership_audit_from_prior_run": membership,
        "selected_predicate_from_prior_run": selected_diagnostic[
            "quality_diagnostics"
        ]["intersection"]["selection_predicate"],
        "snr_candidates_removed_by_magnitude_quality": selected_diagnostic[
            "quality_diagnostics"
        ]["intersection"]["snr_candidates_removed_by_magnitude_quality"],
        "selected_diagnostic_sha256": selected_diagnostic_hash,
        "parent_metadata_physical_lines": physical_lines,
        "parent_metadata_data_rows": len(parent_sequences),
        "parent_metadata_sha256": parent_metadata_hash,
        "parent_seq_min": seq_min,
        "parent_seq_max": seq_max,
        "parent_seq_gaps": seq_gaps,
        "parent_table2_archive_sha256_from_prior_run": prior_parent_sha256,
        "parent_table2_archive_size_from_prior_run": parent_acquisition["artifact"]["size_bytes"],
        "parent_table2_archive_sha256_expected": EXPECTED_PARENT_TABLE2_SHA256,
        "parent_mean_magnitude_diagnostic": residual,
        "fixed_1000_sample_from_full_parent_present": False,
        "note": (
            "The previous audit reports a full membership comparison, and the full "
            "candidate-only list is retained. The raw VizieR Table4 bytes and parent "
            "Table2 crosswalk must be reacquired to reproduce the comparison."
        ),
    }


def inspect_sources(
    parent_archive: Path,
    table4_file: Path,
    parent_manifest_path: Path,
    table4_manifest_path: Path,
    candidate_artifact_dir: Path,
) -> dict[str, Any]:
    parent = _inspect_parent_archive(parent_archive)
    parent_manifest = json.loads(parent_manifest_path.read_text(encoding="utf-8"))
    if parent_manifest["sha256"] != parent["archive_sha256"]:
        raise RuntimeError("parent Table2 archive hash differs from its evidence manifest")
    if parent_manifest["sha256"] != EXPECTED_PARENT_TABLE2_SHA256:
        raise RuntimeError("reacquired parent Table2 archive differs from the retained prior-run hash")
    if parent_manifest["size_bytes"] != parent["archive_size_bytes"]:
        raise RuntimeError("parent Table2 archive size differs from its evidence manifest")
    table4_manifest = json.loads(table4_manifest_path.read_text(encoding="utf-8"))
    if table4_manifest["validation"]["row_count"] != EXPECTED_PUBLISHED_ROWS:
        raise RuntimeError("VizieR Table4 evidence manifest has an unexpected row count")
    if table4_manifest["validation"]["record_length_bytes"] != 63:
        raise RuntimeError("VizieR Table4 evidence manifest has an unexpected record length")
    if table4_file.stat().st_size != table4_manifest["file_size_bytes"]:
        raise RuntimeError("VizieR Table4 file size differs from its evidence manifest")

    candidate = _inspect_candidate_artifact(candidate_artifact_dir)
    return {
        "schema_version": "1.1",
        "purpose": "CPVS source and retained-artifact inventory; not a new membership comparison",
        "resource_limits": {
            "parent_table2_archive_bytes": 63989551,
            "vizier_table4_max_bytes": 60000000,
            "external_acquisition_max_bytes": 123989551,
            "retained_candidate_artifact_run_id": 38635891449,
            "retained_candidate_artifact_id": 11935357767,
            "raw_archives_retained_in_artifact": False,
        },
        "primary_published_membership": {
            "source": "VizieR J/ApJ/932/118/table4.dat",
            "doi": "10.26093/cds/vizier/ba-x4-3p",
            "rights_status": "Refer to CDS usage; commercial reuse not verified",
            "manifest": table4_manifest,
        },
        "parent_table2": {**parent, "evidence_manifest": parent_manifest},
        "retained_candidate_artifact": candidate,
        "secondary_zenodo_archive": {
            "doi": "10.5281/zenodo.5764899",
            "role": "secondary corroboration only",
            "membership_equivalence_to_vizier_table4": "NOT_VERIFIED",
        },
        "next_step": (
            "Inspect Table2.txt schema and verify SourceID/Seq-to-ZTF mapping, then "
            "recompute the full object-level membership comparison. Do not infer a "
            "selector change from the parent mean-magnitude diagnostic."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent-archive", type=Path, required=True)
    parser.add_argument("--table4-file", type=Path, required=True)
    parser.add_argument("--parent-manifest", type=Path, required=True)
    parser.add_argument("--table4-manifest", type=Path, required=True)
    parser.add_argument("--candidate-artifact-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    report = inspect_sources(
        args.parent_archive,
        args.table4_file,
        args.parent_manifest,
        args.table4_manifest,
        args.candidate_artifact_dir,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
