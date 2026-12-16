"""Contract tests for the guarded DR24 checkpoint-restore workflow."""

import csv
import hashlib
import json
import pathlib

import pytest
import yaml

from scripts.normalize_dr24_epoch_csv import EPOCH_COLUMNS, normalize_epoch_csv

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "dr24-checkpoint-restore-dispatch.yml"


def _load_workflow() -> dict:
    return yaml.load(
        WORKFLOW_PATH.read_text(encoding="utf-8"),
        Loader=yaml.BaseLoader,
    )


def test_checkpoint_restore_workflow_has_only_guarded_entry_points() -> None:
    workflow = _load_workflow()

    assert set(workflow["on"]) == {"push", "workflow_dispatch"}
    push = workflow["on"]["push"]
    assert push["branches"] == ["main"]
    assert push["paths"] == [".github/workflows/dr24-checkpoint-restore-dispatch.yml"]

    job = workflow["jobs"]["restore-and-verify"]
    condition = job["if"]
    assert "github.event_name == 'workflow_dispatch'" in condition
    assert "github.ref == 'refs/heads/main'" in condition
    assert "[dr24-checkpoint-restore]" in condition
    assert job["timeout-minutes"] == "120"
    assert workflow["permissions"] == {"contents": "read", "actions": "read"}


def test_checkpoint_restore_workflow_is_bound_to_the_original_run() -> None:
    workflow = _load_workflow()
    steps = workflow["jobs"]["restore-and-verify"]["steps"]

    checkout = next(
        step
        for step in steps
        if step.get("name") == "Check out the exact acquisition revision"
    )
    install = next(
        step
        for step in steps
        if step.get("name") == "Install locked dependencies and DR24 reader"
    )
    tools_checkout = next(
        step
        for step in steps
        if step.get("name") == "Check out checkpoint-restore utilities"
    )
    normalize = next(
        step
        for step in steps
        if step.get("name")
        == "Normalize epoch CSV columns after checkpoint JSON reload"
    )
    restore = next(
        step
        for step in steps
        if step.get("name") == "Restore the prior evidence artifact safely"
    )
    resume = next(
        step
        for step in steps
        if step.get("name") == "Resume from hash-verified checkpoints"
    )
    verify = next(
        step
        for step in steps
        if step.get("name")
        == "Assert full checkpoint restore and byte-stable scientific outputs"
    )

    assert "2e70aa4e6f6e7a2be6681b89d134c8a22b419a0d" in checkout["with"]["ref"]
    assert "16472160197" in restore["env"]["ARTIFACT_ID"]
    assert "s3fs==2026.9.0" in install["run"]
    assert "lsdb==0.10.4" in install["run"]
    assert "--resume" in resume["run"]

    assert tools_checkout["with"]["ref"] == "${{ github.sha }}"
    assert tools_checkout["with"]["path"] == "workflow-tools"
    assert "scripts/normalize_dr24_epoch_csv.py" in normalize["run"]
    assert "--expected-rows 21365" in normalize["run"]

    assert steps.index(resume) < steps.index(normalize) < steps.index(verify)
    for required in (
        "20/20 restored batches",
        "Catalog query count changed during resume.",
        "Catalog query attempts changed during resume.",
        "Restored output differs from original artifact",
        "sample_content_sha256",
        "checkpoint_manifest",
        "source_snapshot_consistency",
        "NOT_ATOMIC_ACROSS_LIVE_BATCH_READS",
        "epoch_output_normalization",
    ):
        assert required in verify["run"]


def test_checkpoint_restore_workflow_does_not_claim_scientific_acceptance() -> None:
    workflow = _load_workflow()
    steps = workflow["jobs"]["restore-and-verify"]["steps"]
    verify = next(
        step
        for step in steps
        if step.get("name")
        == "Assert full checkpoint restore and byte-stable scientific outputs"
    )
    run = verify["run"]

    assert "COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL" in run
    assert "physical-source identity" in run
    assert "does not approve a training cohort or validate a model." in run


def test_normalize_epoch_csv_reorders_fields_without_changing_values(tmp_path):
    csv_path = tmp_path / "epochs.csv"
    manifest_path = tmp_path / "manifest.json"
    source_columns = list(reversed(EPOCH_COLUMNS))
    source_rows = [
        {
            "objectid": "101",
            "filterid": "2",
            "fieldid": "200",
            "rcid": "33",
            "hmjd": "59104.39517",
            "mag": "16.57598114013672",
            "magerr": "0.024601727724075317",
            "clrcoeff": "0.20144836604595184",
            "catflags": "32768",
        },
        {
            "objectid": "102",
            "filterid": "1",
            "fieldid": "201",
            "rcid": "34",
            "hmjd": "59105.39517",
            "mag": "17.57598114013672",
            "magerr": "0.034601727724075317",
            "clrcoeff": "0.10144836604595184",
            "catflags": "0",
        },
    ]

    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=source_columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(source_rows)

    source_sha256 = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    manifest_path.write_text(
        json.dumps({"outputs": {"epochs": {"rows": 2, "sha256": source_sha256}}}),
        encoding="utf-8",
    )

    result = normalize_epoch_csv(csv_path, manifest_path, expected_rows=2)

    with csv_path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        normalized_rows = list(reader)
        normalized_columns = reader.fieldnames
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert normalized_columns == list(EPOCH_COLUMNS)
    assert normalized_rows == source_rows
    assert result["values_transformed"] is False
    assert result["source_columns"] == source_columns
    assert result["canonical_columns"] == list(EPOCH_COLUMNS)
    assert result["sha256"] == hashlib.sha256(csv_path.read_bytes()).hexdigest()
    assert manifest["outputs"]["epochs"]["sha256"] == result["sha256"]
    assert manifest["outputs"]["epochs"]["columns"] == list(EPOCH_COLUMNS)
    assert manifest["epoch_output_normalization"]["values_transformed"] is False
    assert manifest["epoch_output_normalization"]["source_sha256"] == source_sha256
    assert (
        manifest["epoch_output_normalization"]["normalized_sha256"] == result["sha256"]
    )


def test_normalize_epoch_csv_rejects_unexpected_columns(tmp_path):
    csv_path = tmp_path / "epochs.csv"
    manifest_path = tmp_path / "manifest.json"
    csv_path.write_text("objectid,mag\n101,18.0\n", encoding="utf-8")
    source_sha256 = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    manifest_path.write_text(
        json.dumps({"outputs": {"epochs": {"rows": 1, "sha256": source_sha256}}}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="columns do not match"):
        normalize_epoch_csv(csv_path, manifest_path, expected_rows=1)


def test_normalize_epoch_csv_rejects_manifest_hash_mismatch(tmp_path):
    csv_path = tmp_path / "epochs.csv"
    manifest_path = tmp_path / "manifest.json"
    csv_content = "\n".join(
        [
            ",".join(EPOCH_COLUMNS),
            ",".join(["101", "2", "200", "33", "59104.3", "16.5", "0.02", "0.2", "0"]),
        ]
    ) + "\n"
    csv_path.write_text(csv_content, encoding="utf-8")
    manifest_path.write_text(
        json.dumps({"outputs": {"epochs": {"rows": 1, "sha256": "0" * 64}}}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="pre-normalization manifest"):
        normalize_epoch_csv(csv_path, manifest_path, expected_rows=1)

