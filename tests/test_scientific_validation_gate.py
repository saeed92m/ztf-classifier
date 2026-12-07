import json
from pathlib import Path

import pytest

from ztf_classifier.validation.__main__ import main
from ztf_classifier.validation.gate import (
    REQUIRED_SCIENTIFIC_CHECKS,
    _evidence_blockers,
    evaluate_release_gate,
)
from ztf_classifier.validation.manifest import BenchmarkManifest


def test_release_gate_fails_closed_when_evidence_is_missing(tmp_path):
    result = evaluate_release_gate(
        registry_dir="configs/benchmarks", evidence_dir=tmp_path
    )
    assert result["status"] == "NOT_VERIFIED"
    assert result["release_blocking"] is True
    assert result["blockers"]
    assert any(
        "benchmark evidence report is missing" in item for item in result["blockers"]
    )


@pytest.mark.parametrize(
    ("absolute_path", "account_marker"),
    [
        (
            r"C:\Users\PrivateUser\AppData\Local\ZTF\benchmarks\missing.json",
            "PrivateUser",
        ),
        (
            "/home/private-user/.local/share/ztf/benchmarks/missing.json",
            "private-user",
        ),
    ],
)
def test_release_gate_redacts_absolute_registry_paths(
    tmp_path, monkeypatch, absolute_path, account_marker
):
    def fail_load(self, benchmark_id):
        raise FileNotFoundError(f"Benchmark manifest does not exist: {absolute_path}")

    monkeypatch.setattr(
        "ztf_classifier.validation.gate.BenchmarkRegistry.load",
        fail_load,
    )
    result = evaluate_release_gate(
        registry_dir=tmp_path / "registry",
        evidence_dir=tmp_path / "evidence",
    )
    rendered = json.dumps(result)

    assert account_marker not in rendered
    assert "manifest unavailable: file missing" in rendered
    assert "resource_key=benchmark_registry/ztf_dr24_labelled_cohort" in rendered


@pytest.mark.parametrize(
    ("absolute_path", "account_marker"),
    [
        (
            r"C:\Users\PrivateUser\AppData\Local\ZTF\evidence\source.bin",
            "PrivateUser",
        ),
        (
            "/home/private-user/.local/share/ztf/evidence/source.bin",
            "private-user",
        ),
    ],
)
def test_evidence_blocker_redacts_unreadable_manifest_paths(
    tmp_path, monkeypatch, absolute_path, account_marker
):
    benchmark_dir = tmp_path / "runtime_bound"
    benchmark_dir.mkdir()
    (benchmark_dir / "source.evidence.json").write_text("{}", encoding="utf-8")

    def fail_from_dict(payload):
        raise PermissionError(f"Cannot read local evidence at {absolute_path}")

    monkeypatch.setattr(
        "ztf_classifier.validation.gate.EvidenceManifest.from_dict",
        fail_from_dict,
    )
    blockers = _evidence_blockers("runtime_bound", tmp_path)
    rendered = json.dumps(blockers)

    assert account_marker not in rendered
    assert "file unreadable (error_type=PermissionError)" in rendered
    assert (
        "resource_key=benchmark_evidence/runtime_bound/source.evidence.json"
    ) in rendered


@pytest.mark.parametrize(
    ("absolute_path", "account_marker"),
    [
        (
            r"C:\\Users\\PrivateUser\\AppData\\Local\\ZTF\\evidence\\benchmark_result.json",
            "PrivateUser",
        ),
        (
            "/home/private-user/.local/share/ztf/evidence/benchmark_result.json",
            "private-user",
        ),
    ],
)
def test_release_gate_redacts_unreadable_report_paths(
    tmp_path, monkeypatch, absolute_path, account_marker
):
    class FakeManifest:
        evaluation_role = "metadata_probe"
        ground_truth_provenance = None
        reference_system_provenance = None

        def validate_release_contract(self):
            return []

    monkeypatch.setattr(
        "ztf_classifier.validation.gate.BenchmarkRegistry.load",
        lambda self, benchmark_id: FakeManifest(),
    )
    monkeypatch.setattr(
        "ztf_classifier.validation.gate.build_adapter_plan",
        lambda manifest: None,
    )

    evidence_root = tmp_path / "evidence"
    report_path = (
        evidence_root / "ztf_dr24_labelled_cohort" / "benchmark_result.json"
    )
    report_path.parent.mkdir(parents=True)
    report_path.write_text("{}", encoding="utf-8")
    original_read_text = Path.read_text

    def fail_report_read(path, *args, **kwargs):
        if path == report_path:
            raise PermissionError(f"Access denied: {absolute_path}")
        return original_read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", fail_report_read)
    result = evaluate_release_gate(
        registry_dir=tmp_path / "registry",
        evidence_dir=evidence_root,
    )
    rendered = json.dumps(result)

    assert account_marker not in rendered
    assert "invalid evidence report: file unreadable" in rendered
    assert (
        "resource_key=benchmark_evidence/"
        "ztf_dr24_labelled_cohort/benchmark_result.json"
    ) in rendered


def test_release_gate_requires_full_scientific_check_contract(tmp_path):
    evidence = tmp_path / "alerce_reference"
    evidence.mkdir()
    checks = {name: "PASS" for name in REQUIRED_SCIENTIFIC_CHECKS}
    checks.pop("failure_code_correctness")
    (evidence / "benchmark_result.json").write_text(
        json.dumps({"status": "PASS", "provenance_complete": True, "checks": checks}),
        encoding="utf-8",
    )
    result = evaluate_release_gate(
        registry_dir="configs/benchmarks", evidence_dir=tmp_path
    )
    alerce = next(
        item
        for item in result["benchmarks"]
        if item["benchmark_id"] == "alerce_reference"
    )
    assert alerce["status"] == "BLOCKED"
    assert any(
        "scientific check failure_code_correctness is NOT_EXECUTED" in item
        for item in alerce["blockers"]
    )


def test_manifest_rejects_unknown_scientific_checks():
    payload = {
        "benchmark_id": "example",
        "dataset_name": "Example",
        "source": "example",
        "version": "1",
        "retrieval_date": "2026-09-25",
        "object_id_column": "oid",
        "label_column": "label",
        "label_taxonomy": "example",
        "class_mapping": {"a": "a"},
        "split_definition": {},
        "leakage_exclusions": [],
        "preprocessing_contract": {},
        "input_contract": {},
        "ground_truth_provenance": {},
        "reference_system_provenance": {},
        "benchmark_code_version": "test",
        "required_leakage_checks": ["not_a_real_check"],
    }
    with pytest.raises(ValueError, match="unknown scientific checks"):
        BenchmarkManifest.from_dict(payload)


def test_external_reproduction_does_not_block_product_gate(tmp_path):
    evidence = tmp_path / "alerce_reference"
    evidence.mkdir()
    checks = {name: "PASS" for name in REQUIRED_SCIENTIFIC_CHECKS}
    (evidence / "benchmark_result.json").write_text(
        json.dumps({"status": "PASS", "provenance_complete": True, "checks": checks}),
        encoding="utf-8",
    )
    result = evaluate_release_gate(
        registry_dir="configs/benchmarks", evidence_dir=tmp_path
    )
    assert result["release_blocking"] is True
    assert result["product_gate"]["release_blocking"] is True
    assert result["external_reproduction"]["release_blocking"] is False
    assert result["status"] == "NOT_VERIFIED"
    assert any(
        "ztf_dr24_labelled_cohort: manifest unavailable" in item
        for item in result["blockers"]
    )
    assert not any("star_embed_ztf_40k" in item for item in result["blockers"])
    labelled = next(
        item
        for item in result["benchmarks"]
        if item["benchmark_id"] == "ztf_dr24_labelled_cohort"
    )
    assert labelled["validation_scope"] == "product"
    assert labelled["status"] == "BLOCKED"
    assert result["external_blockers"]


def _malformed_manifest_payload():
    return {
        "benchmark_id": "ztf_dr24_labelled_cohort",
        "dataset_name": "Malformed labelled cohort",
        "source": "test",
        "version": "1",
        "retrieval_date": "2026-11-29",
        "object_id_column": "oid",
        "label_column": "label",
        "label_taxonomy": "test",
        "class_mapping": ["not", "an", "object"],
        "split_definition": {},
        "leakage_exclusions": [],
        "preprocessing_contract": {},
        "input_contract": {},
        "ground_truth_provenance": {"source": "test"},
        "reference_system_provenance": {},
        "benchmark_code_version": "test",
    }


def test_release_gate_reports_malformed_class_mapping_as_blocked(tmp_path):
    registry_dir = tmp_path / "registry"
    registry_dir.mkdir()
    (registry_dir / "ztf_dr24_labelled_cohort.json").write_text(
        json.dumps(_malformed_manifest_payload()), encoding="utf-8"
    )
    result = evaluate_release_gate(
        registry_dir=registry_dir, evidence_dir=tmp_path / "evidence"
    )
    labelled = next(
        item
        for item in result["benchmarks"]
        if item["benchmark_id"] == "ztf_dr24_labelled_cohort"
    )
    assert labelled["status"] == "BLOCKED"
    assert labelled["evaluation_role"] == "NOT_DECLARED"
    assert any(
        "manifest unavailable: class_mapping must be an object" in item
        for item in labelled["blockers"]
    )


def test_cli_returns_blocked_exit_code_for_malformed_class_mapping(tmp_path, capsys):
    registry_dir = tmp_path / "registry"
    registry_dir.mkdir()
    (registry_dir / "ztf_dr24_labelled_cohort.json").write_text(
        json.dumps(_malformed_manifest_payload()), encoding="utf-8"
    )
    exit_code = main(
        [
            "--registry-dir",
            str(registry_dir),
            "validate",
            "--benchmark-id",
            "ztf_dr24_labelled_cohort",
            "--input",
            str(tmp_path / "unused.csv"),
            "--output-dir",
            str(tmp_path / "report"),
        ]
    )
    captured = capsys.readouterr()
    assert exit_code == 2
    assert "error: class_mapping must be an object" in captured.err
    assert "Traceback" not in captured.err
