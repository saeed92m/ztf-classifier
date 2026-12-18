from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import scripts.inspect_cpvs_sources as inspector


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def _write_zip(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("Table2.txt", "Seq\tID\n1\tZTF1\n2\tZTF2\n")


def test_inspect_sources_verifies_parent_table_and_retained_candidate_artifact(
    tmp_path: Path, monkeypatch
) -> None:
    parent_archive = tmp_path / "parent" / "Table2.txt.zip"
    _write_zip(parent_archive)
    parent_sha = hashlib.sha256(parent_archive.read_bytes()).hexdigest()

    candidate_root = tmp_path / "candidate"
    data_dir = candidate_root / "ztf_periodic_730k"
    parent_dir = candidate_root / "ztf_periodic_781k"
    data_dir.mkdir(parents=True)
    parent_dir.mkdir(parents=True)

    selected = b"SourceID\n1\n2\n"
    (data_dir / "selected.tsv").write_bytes(selected)
    diagnostics = {
        "candidate_only_all_objects": [{"source_id": 2}],
        "candidate_only_sample_by_source_id": [{"source_id": 2}],
        "candidate_only_residual_analysis": {
            "both_parent_mean_magnitudes_nonzero_count": 17,
            "both_parent_mean_magnitudes_zero_or_one_zero_count": 11585,
        },
    }
    diagnostics_bytes = json.dumps(diagnostics).encode()
    (data_dir / "selection_diagnostics.json").write_bytes(diagnostics_bytes)
    membership = {
        "candidate_count": 2,
        "candidate_only_count": 1,
        "intersection_count": 1,
        "published_count": 1,
        "published_only_count": 0,
        "published_unmapped_name_count": 0,
        "published_duplicate_name_count": 0,
        "parent_name_mapping_count": 2,
        "published_mapped_sourceid_count": 1,
    }
    _write_json(data_dir / "membership_audit.json", membership)
    parent_metadata = (
        "# source\nSeq\tPer\n---\t---\n1\t1.0\n2\t2.0\n"
    ).encode()
    (data_dir / "parent_metadata.tsv").write_bytes(parent_metadata)
    selected_diagnostic = {
        "candidate_sha256": hashlib.sha256(selected).hexdigest(),
        "expected_selected_rows": 1,
        "observed_selected_rows": 2,
        "quality_diagnostics": {
            "intersection": {
                "selection_predicate": "g SNR >= 2.5 AND r SNR >= 3.0",
                "snr_candidates_removed_by_magnitude_quality": 0,
            }
        },
    }
    selected_diagnostic_bytes = json.dumps(selected_diagnostic).encode()
    (data_dir / "selected.tsv.diagnostic.json").write_bytes(selected_diagnostic_bytes)
    _write_json(
        parent_dir / "Table2.txt.zip.acquisition.json",
        {"artifact": {"sha256": parent_sha, "size_bytes": parent_archive.stat().st_size}},
    )

    monkeypatch.setattr(inspector, "EXPECTED_SELECTED_SHA256", hashlib.sha256(selected).hexdigest())
    monkeypatch.setattr(
        inspector,
        "EXPECTED_PARENT_METADATA_SHA256",
        hashlib.sha256(parent_metadata).hexdigest(),
    )
    monkeypatch.setattr(
        inspector,
        "EXPECTED_SELECTION_DIAGNOSTICS_SHA256",
        hashlib.sha256(diagnostics_bytes).hexdigest(),
    )
    monkeypatch.setattr(
        inspector,
        "EXPECTED_SELECTED_DIAGNOSTIC_SHA256",
        hashlib.sha256(selected_diagnostic_bytes).hexdigest(),
    )
    monkeypatch.setattr(inspector, "EXPECTED_PARENT_TABLE2_SHA256", parent_sha)
    monkeypatch.setattr(inspector, "EXPECTED_CANDIDATE_COUNT", 2)
    monkeypatch.setattr(inspector, "EXPECTED_CANDIDATE_ONLY_COUNT", 1)
    monkeypatch.setattr(inspector, "EXPECTED_PARENT_ROWS", 2)
    monkeypatch.setattr(inspector, "EXPECTED_PUBLISHED_ROWS", 1)

    table4_file = tmp_path / "table4.dat"
    table4_file.write_bytes(b"synthetic table4")
    parent_manifest = tmp_path / "parent" / "evidence_manifest.json"
    _write_json(
        parent_manifest,
        {"sha256": parent_sha, "size_bytes": parent_archive.stat().st_size},
    )
    table4_manifest = tmp_path / "table4_evidence.json"
    _write_json(
        table4_manifest,
        {
            "file_size_bytes": table4_file.stat().st_size,
            "validation": {"row_count": 1, "record_length_bytes": 63},
        },
    )

    report = inspector.inspect_sources(
        parent_archive,
        table4_file,
        parent_manifest,
        table4_manifest,
        candidate_root,
    )

    assert report["retained_candidate_artifact"]["candidate_count"] == 2
    assert report["retained_candidate_artifact"]["candidate_only_count"] == 1
    assert report["parent_table2"]["archive_sha256"] == parent_sha
    assert report["primary_published_membership"]["manifest"]["validation"]["row_count"] == 1
