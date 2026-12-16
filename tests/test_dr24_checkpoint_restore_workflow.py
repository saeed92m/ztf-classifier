"""Contract tests for the guarded DR24 checkpoint-restore workflow."""

import pathlib

import yaml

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

    for required in (
        "20/20 restored batches",
        "Catalog query count changed during resume.",
        "Catalog query attempts changed during resume.",
        "Restored output differs from original artifact",
        "sample_content_sha256",
        "checkpoint_manifest",
        "source_snapshot_consistency",
        "NOT_ATOMIC_ACROSS_LIVE_BATCH_READS",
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
