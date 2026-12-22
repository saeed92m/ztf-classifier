import json

import pandas as pd
import pytest

from ztf_classifier.validation.gate import _evidence_blockers
from ztf_classifier.validation.manifest import BenchmarkManifest
from ztf_classifier.validation.registry import BenchmarkRegistry
from ztf_classifier.validation.regression import compare_metrics
from ztf_classifier.validation.runner import run_table_benchmark


def manifest(**overrides):
    payload = {
        "benchmark_id": "test_benchmark",
        "dataset_name": "Test benchmark",
        "source": "test-source",
        "version": "1",
        "retrieval_date": "2026-09-25",
        "object_id_column": "oid",
        "label_column": "truth",
        "label_taxonomy": "binary",
        "class_mapping": {"A": "A", "B": "B"},
        "split_definition": {"strategy": "object-level"},
        "leakage_exclusions": ["no duplicate objects"],
        "preprocessing_contract": {"version": "1"},
        "input_contract": {"prediction_column": "prediction"},
        "ground_truth_provenance": {"kind": "independent labels"},
        "reference_system_provenance": {
            "kind": "independent reference",
            "is_ground_truth": False,
        },
        "benchmark_code_version": "test",
        "evaluation_role": "ground_truth",
        "required_leakage_checks": ["duplicate_objects"],
    }
    payload.update(overrides)
    return BenchmarkManifest.from_dict(payload)


def test_registry_loads_all_project_benchmarks():
    registry = BenchmarkRegistry("configs/benchmarks")
    ids = registry.validate_all()
    assert {
        "star_embed_ztf_40k",
        "ztf_periodic_730k",
        "ztf_periodic_781k",
        "ztf_dr24_source_subset",
        "alerce_reference",
    }.issubset(ids)


def test_reference_system_is_not_ground_truth():
    loaded = BenchmarkManifest.from_json("configs/benchmarks/alerce_reference.json")
    assert loaded.ground_truth_provenance["is_model_agreement"] is False
    assert loaded.reference_system_provenance["is_ground_truth"] is False


def test_dr24_subset_is_explicitly_metadata_only():
    loaded = BenchmarkManifest.from_json(
        "configs/benchmarks/ztf_dr24_source_subset.json"
    )
    assert loaded.evaluation_role == "metadata_probe"
    assert loaded.object_id_column == "oid"
    assert loaded.label_column is None
    assert loaded.label_taxonomy is None
    assert loaded.class_mapping == {}
    assert loaded.input_contract.get("prediction_column") is None
    assert set(loaded.input_contract["query"]["expected_columns"]) == {
        "oid",
        "ra",
        "dec",
        "ngoodobsrel",
    }
    assert loaded.validate_release_contract() == ()


def test_metadata_probe_cannot_be_run_as_a_labelled_benchmark(tmp_path):
    loaded = BenchmarkManifest.from_json(
        "configs/benchmarks/ztf_dr24_source_subset.json"
    )
    with pytest.raises(ValueError, match="metadata-only source probes"):
        run_table_benchmark(
            manifest=loaded,
            input_path=tmp_path / "does-not-exist.csv",
            output_dir=tmp_path / "report",
        )


def test_runner_reports_metrics_and_hash(tmp_path):
    frame = pd.DataFrame(
        {
            "oid": ["A", "B", "C", "D"],
            "truth": ["A", "B", "A", "B"],
            "prediction": ["A", "B", "B", "B"],
            "p_a": [0.9, 0.1, 0.4, 0.1],
            "p_b": [0.1, 0.9, 0.6, 0.9],
        }
    )
    input_path = tmp_path / "predictions.parquet"
    frame.to_parquet(input_path, index=False)
    result = run_table_benchmark(
        manifest=manifest(probability_columns=["p_a", "p_b"]),
        input_path=input_path,
        output_dir=tmp_path / "report",
    )
    assert result.status == "PASS"
    assert result.row_count == 4
    assert len(result.input_sha256) == 64
    payload = json.loads((tmp_path / "report" / "benchmark_result.json").read_text())
    assert payload["metrics"]["accuracy"] == 0.75


def test_duplicate_objects_are_release_blocking(tmp_path):
    frame = pd.DataFrame(
        {
            "oid": ["A", "A"],
            "truth": ["A", "B"],
            "prediction": ["A", "B"],
        }
    )
    input_path = tmp_path / "predictions.csv"
    frame.to_csv(input_path, index=False)
    result = run_table_benchmark(
        manifest=manifest(),
        input_path=input_path,
        output_dir=tmp_path / "report",
    )
    assert result.status == "BLOCKED"
    assert result.leakage["duplicate_objects"] == "FAIL"


def test_regression_comparison_is_explicit():
    result = compare_metrics(
        {"macro_f1": 0.90, "accuracy": 0.95},
        {"macro_f1": 0.92, "accuracy": 0.95},
        tolerances={"macro_f1": 0.01, "accuracy": 0.0},
    )
    assert result["status"] == "REGRESSION"
    assert "macro_f1" in result["regressions"]


def test_reference_system_role_is_preserved_in_manifest_and_result(tmp_path):
    manifest_instance = manifest(
        evaluation_role="reference_system",
        label_column="reference_label",
        ground_truth_provenance={},
    )
    frame = pd.DataFrame(
        {
            "oid": ["A", "B"],
            "reference_label": ["A", "B"],
            "prediction": ["A", "B"],
        }
    )
    input_path = tmp_path / "reference.parquet"
    frame.to_parquet(input_path, index=False)
    result = run_table_benchmark(
        manifest=manifest_instance,
        input_path=input_path,
        output_dir=tmp_path / "report",
    )
    assert result.evaluation_role == "reference_system"
    assert result.status == "PASS"
    payload = json.loads((tmp_path / "report" / "benchmark_result.json").read_text())
    assert payload["evaluation_role"] == "reference_system"


def test_release_benchmark_manifests_declare_full_check_contract_and_canonical_adapters():
    required = {
        "object_overlap",
        "duplicate_objects",
        "target_leakage",
        "future_data_leakage",
        "benchmark_trained_artifacts",
        "preprocessing_consistency",
        "schema_compatibility",
        "feature_generation_determinism",
        "qc_acceptance",
        "inference_reproducibility",
        "failure_code_correctness",
        "provenance",
    }
    registry = BenchmarkRegistry("configs/benchmarks")
    for benchmark_id in (
        "star_embed_ztf_40k",
        "ztf_periodic_730k",
        "ztf_periodic_781k",
        "ztf_dr24_source_subset",
        "alerce_reference",
    ):
        loaded = registry.load(benchmark_id)
        assert set(loaded.required_leakage_checks) == required
        assert loaded.input_contract["adapter"] == benchmark_id


def test_product_gate_is_separate_from_external_cpvs_reproduction():
    from ztf_classifier.validation.gate import (
        EXTERNAL_REPRODUCTION_BENCHMARKS,
        PRODUCT_BENCHMARKS,
    )

    assert "ztf_periodic_730k" in EXTERNAL_REPRODUCTION_BENCHMARKS
    assert "ztf_periodic_781k" in EXTERNAL_REPRODUCTION_BENCHMARKS
    assert "ztf_periodic_730k" not in PRODUCT_BENCHMARKS
    assert "ztf_periodic_781k" not in PRODUCT_BENCHMARKS
    assert "ztf_dr24_labelled_cohort" in PRODUCT_BENCHMARKS
    assert "alerce_reference" in PRODUCT_BENCHMARKS
    assert "ztf_dr24_source_subset" not in PRODUCT_BENCHMARKS
    assert "star_embed_ztf_40k" not in PRODUCT_BENCHMARKS


def test_release_gate_accepts_executable_external_adapter_contracts():
    from ztf_classifier.validation.gate import _manifest_blockers

    registry = BenchmarkRegistry("configs/benchmarks")
    for benchmark_id in ("ztf_dr24_source_subset", "alerce_reference"):
        blockers = _manifest_blockers(registry.load(benchmark_id))
        assert not any(
            "canonical adapter contract is not executable" in item for item in blockers
        )


def test_release_manifest_contract_rejects_missing_check_and_adapter():
    loaded = manifest(
        required_leakage_checks=["duplicate_objects"],
        input_contract={"prediction_column": "prediction"},
    )
    blockers = loaded.validate_release_contract()
    assert any("omits required scientific checks" in item for item in blockers)
    assert "manifest does not declare canonical input_contract.adapter" in blockers


def test_external_benchmark_adapters_have_pinned_query_contracts():
    registry = BenchmarkRegistry("configs/benchmarks")

    dr24 = registry.load("ztf_dr24_source_subset")
    dr24_plan = __import__(
        "ztf_classifier.validation.adapters",
        fromlist=["build_adapter_plan"],
    ).build_adapter_plan(dr24)
    assert dr24_plan.query_manifest["selection"]["limit"] == 150
    assert dr24_plan.query_manifest["object_id_column"] == "oid"

    alerce = registry.load("alerce_reference")
    alerce_plan = __import__(
        "ztf_classifier.validation.adapters",
        fromlist=["build_adapter_plan"],
    ).build_adapter_plan(alerce)
    assert alerce_plan.query_manifest["endpoint"] == "https://tap.alerce.online/tap"
    assert alerce_plan.query_manifest["schema"] == "alerce_tap"
    assert alerce_plan.query_manifest["object_table"] == "alerce_tap.object"
    assert alerce_plan.query_manifest["probability_table"] == "alerce_tap.probability"
    assert alerce_plan.query_manifest["classifier_table"] == "alerce_tap.classifier"
    assert alerce_plan.query_manifest["taxonomy_table"] == "alerce_tap.taxonomy"
    assert alerce_plan.query_manifest["survey_id"] == 0
    assert alerce_plan.query_manifest["classifier_id"] == 5
    assert (
        alerce_plan.query_manifest["classifier_name"]
        == "lc_classifier_BHRF_forced_phot"
    )
    assert alerce_plan.query_manifest["classifier_version"] == "2.2.0"
    assert alerce_plan.query_manifest["source_id_namespace"].startswith(
        "ALeRCE multi-survey internal numeric OID"
    )
    assert alerce_plan.query_manifest["identity_mapping_to_dr24"].startswith(
        "NOT_ESTABLISHED"
    )
    assert (
        "join alerce_tap.classifier as c"
        in alerce_plan.query_manifest["tap_query"].lower()
    )
    assert (
        "join alerce_tap.taxonomy as t"
        in alerce_plan.query_manifest["tap_query"].lower()
    )
    assert "p.sid = 0" in alerce_plan.query_manifest["tap_query"].lower()
    assert "p.classifier_id = 5" in alerce_plan.query_manifest["tap_query"].lower()
    assert "p.ranking = 1" in alerce_plan.query_manifest["tap_query"].lower()
    assert alerce_plan.query_manifest["max_rows"] == 150
    assert alerce_plan.query_manifest["reference_only"] is True


def test_release_benchmark_manifests_have_complete_contract():
    registry = BenchmarkRegistry("configs/benchmarks")
    for benchmark_id in (
        "star_embed_ztf_40k",
        "ztf_periodic_730k",
        "ztf_periodic_781k",
        "ztf_dr24_source_subset",
        "alerce_reference",
    ):
        loaded = registry.load(benchmark_id)
        assert loaded.validate_release_contract() == ()


def test_runner_reports_ood_and_performance_metrics(tmp_path):
    frame = pd.DataFrame(
        {
            "oid": ["A", "B", "C", "D"],
            "truth": ["A", "B", "A", "B"],
            "prediction": ["A", "B", "B", "B"],
            "p_a": [0.9, 0.1, 0.4, 0.1],
            "p_b": [0.1, 0.9, 0.6, 0.9],
            "ood_label": [0, 0, 1, 1],
            "ood_score": [0.1, 0.2, 0.8, 0.9],
            "accepted": [True, True, False, True],
        }
    )
    input_path = tmp_path / "predictions.parquet"
    frame.to_parquet(input_path, index=False)
    result = run_table_benchmark(
        manifest=manifest(
            probability_columns=["p_a", "p_b"],
            ood_label_column="ood_label",
            ood_score_column="ood_score",
            accepted_column="accepted",
        ),
        input_path=input_path,
        output_dir=tmp_path / "report",
    )
    assert result.status == "PASS"
    assert result.metrics["ood"]["auroc"] == 1.0
    assert result.metrics["ood"]["average_precision"] == 1.0
    assert result.metrics["ood"]["false_accept_rate"] == 0.5
    assert result.metrics["ood"]["false_reject_rate"] == 0.0
    assert result.metrics["performance"]["runtime_seconds"] >= 0.0
    assert result.metrics["performance"]["peak_rss_mb"] > 0.0


def test_runtime_bound_immutable_evidence_can_satisfy_artifact_binding(tmp_path):
    from ztf_classifier.validation.evidence import (
        EvidenceArtifact,
        write_evidence_manifest,
    )

    benchmark_dir = tmp_path / "runtime_bound"
    benchmark_dir.mkdir()
    artifact = benchmark_dir / "source.bin"
    artifact.write_bytes(b"immutable-evidence")
    manifest_path = benchmark_dir / "source.bin.evidence.json"
    write_evidence_manifest(
        manifest_path,
        benchmark_id="runtime_bound",
        source_id="ztf_periodic_781k",
        acquisition_timestamp="2026-09-27T00:00:00+00:00",
        code_version="test",
        artifacts=(EvidenceArtifact.from_path(artifact, "benchmark_snapshot"),),
    )

    # EvidenceManifest paths are repository-relative in production; emulate that
    # contract here by validating the artifact from the temporary repository root.
    payload = json.loads(manifest_path.read_text())
    payload["artifacts"][0]["path"] = str(artifact.relative_to(tmp_path))
    manifest_path.write_text(json.dumps(payload))
    blockers = _evidence_blockers("runtime_bound", tmp_path)
    assert blockers == []


def test_manifest_rejects_invalid_container_types():
    with pytest.raises(TypeError, match="class_mapping must be an object"):
        manifest(class_mapping=["not", "an", "object"])
    with pytest.raises(TypeError, match="leakage_exclusions must be a list"):
        manifest(leakage_exclusions="not-a-list")
