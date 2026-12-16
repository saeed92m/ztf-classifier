import hashlib
import json
import sys
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.probe_ztf_dr24_stratified90_qc import (
    CATALOG_COLUMNS,
    EPOCH_COLUMNS,
    build_epoch_frame,
    is_sky_sample_schema,
    load_sample,
    retrieval_manifest_name,
    retrieve_batched,
    sample_content_sha256,
    summarize_lightcurve_qc,
)
from ztf_classifier.reproducibility.checksums import sha256_json_payload



def test_build_epoch_frame_uses_stable_columns_after_checkpoint_json_roundtrip():
    # Checkpoint JSON is written with sort_keys=True, so dictionaries reload
    # in alphabetical key order. The output schema must not inherit that order.
    record = {
        "catflags": 0,
        "clrcoeff": 0.1,
        "fieldid": 123,
        "filterid": 1,
        "hmjd": 60000.0,
        "mag": 18.0,
        "magerr": 0.1,
        "objectid": 101,
        "rcid": 4,
    }

    frame = build_epoch_frame([record])

    assert tuple(frame.columns) == EPOCH_COLUMNS
    assert frame.iloc[0].to_dict() == {
        column: record[column] for column in EPOCH_COLUMNS
    }


def test_sample_content_sha256_ignores_generation_time_and_rejects_tampering():
    sample = {
        "schema_version": "dr24-sky-stratified-200-lightcurve-sample-v6",
        "sample_id": "dr24-sample-test",
        "oid_count": 2,
        "oids": [101, 102],
        "created_at_utc": "2026-12-10T10:00:00+00:00",
    }
    digest = sha256_json_payload(
        sample,
        exclude_top_level_keys=("created_at_utc", "sample_content_sha256"),
    )
    sample["sample_content_sha256"] = digest
    assert sample_content_sha256(sample) == digest
    regenerated = {
        **sample,
        "created_at_utc": "2026-12-10T11:00:00+00:00",
    }

    assert sample_content_sha256(regenerated) == digest

    tampered = {**regenerated, "oids": [101, 103]}
    with pytest.raises(ValueError, match="does not match canonical manifest content"):
        sample_content_sha256(tampered)

    missing_digest = {
        key: value for key, value in sample.items() if key != "sample_content_sha256"
    }
    with pytest.raises(
        ValueError, match="v6 sample manifest is missing sample_content_sha256"
    ):
        sample_content_sha256(missing_digest)


def test_qc_summary_counts_invalid_errors_flags_and_cadence():
    frame = pd.DataFrame(
        {
            "objectid": [101] * 5,
            "filterid": [1] * 5,
            "fieldid": [123] * 5,
            "rcid": [4] * 5,
            "hmjd": [60000.0, 60001.0, 60001.0, float("nan"), 60003.0],
            "mag": [17.0, 17.1, float("inf"), 17.3, 17.4],
            "magerr": [0.02, 0.0, -0.1, float("nan"), 0.03],
            "clrcoeff": [0.1] * 5,
            "catflags": [0, 32768, 1, float("nan"), 32768.5],
        }
    )
    result = summarize_lightcurve_qc(101, frame)

    assert result["row_count"] == 5
    assert result["hmjd_finite_count"] == 4
    assert result["mag_finite_count"] == 4
    assert result["magerr_positive_count"] == 2
    assert result["magerr_zero_count"] == 1
    assert result["magerr_negative_count"] == 1
    assert result["catflags_zero_count"] == 1
    assert result["catflags_below_32768_count"] == 2
    assert result["catflags_at_or_above_32768_count"] == 2
    assert result["catflags_noninteger_count"] == 1
    assert result["duplicate_hmjd_count"] == 1
    assert result["hmjd_baseline_days"] == pytest.approx(3.0)
    assert result["qc_disposition"] == "DIAGNOSTIC_ONLY_NO_ROW_FILTERING"


def test_load_sample_rejects_duplicate_or_unsorted_oids(tmp_path):
    payload = {
        "schema_version": "dr24-stratified-90-lightcurve-sample-v1",
        "sample_id": "test",
        "oid_count": 2,
        "oids": [102, 101],
    }
    path = tmp_path / "sample.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="numerically sorted"):
        load_sample(path)

    payload["oids"] = [101, 101]
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate"):
        load_sample(path)


def test_load_sample_accepts_v3_sky_stratified_manifest(tmp_path):
    payload = {
        "schema_version": "dr24-sky-stratified-200-lightcurve-sample-v3",
        "sample_id": "test-v3",
        "oid_count": 3,
        "oids": [101, 102, 103],
    }
    path = tmp_path / "sample-v3.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    loaded, oids = load_sample(path)

    assert loaded["schema_version"] == "dr24-sky-stratified-200-lightcurve-sample-v3"
    assert oids == [101, 102, 103]


def test_load_sample_accepts_v5_sky_stratified_manifest(tmp_path):
    payload = {
        "schema_version": "dr24-sky-stratified-200-lightcurve-sample-v5",
        "sample_id": "test-v5-canonical-arrow-ipc-hash-rank",
        "oid_count": 3,
        "oids": [101, 102, 103],
        "objects": [
            {
                "selected_partition_row_count": 2,
                "selected_partition_content_sha256": "b" * 64,
            }
        ],
    }
    path = tmp_path / "sample-v5.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    loaded, oids = load_sample(path)

    assert loaded["schema_version"] == "dr24-sky-stratified-200-lightcurve-sample-v5"
    assert oids == [101, 102, 103]


def test_load_sample_accepts_v4_sky_stratified_manifest(tmp_path):
    payload = {
        "schema_version": "dr24-sky-stratified-200-lightcurve-sample-v4",
        "sample_id": "test-v4",
        "oid_count": 3,
        "oids": [101, 102, 103],
        "objects": [
            {
                "selected_partition_row_count": 2,
                "selected_partition_content_sha256": "a" * 64,
            }
        ],
    }
    path = tmp_path / "sample-v4.json"
    path.write_text(json.dumps(payload), encoding="utf-8")

    loaded, oids = load_sample(path)

    assert loaded["schema_version"] == "dr24-sky-stratified-200-lightcurve-sample-v4"
    assert oids == [101, 102, 103]


@pytest.mark.parametrize(
    "schema",
    [
        "dr24-sky-stratified-200-lightcurve-sample-v1",
        "dr24-sky-stratified-200-lightcurve-sample-v2",
        "dr24-sky-stratified-200-lightcurve-sample-v3",
        "dr24-sky-stratified-200-lightcurve-sample-v4",
        "dr24-sky-stratified-200-lightcurve-sample-v5",
        "dr24-sky-stratified-200-lightcurve-sample-v6",
    ],
)
def test_sky_stratified_schemas_use_sky_manifest(schema):
    assert is_sky_sample_schema(schema) is True
    assert (
        retrieval_manifest_name(schema)
        == "dr24_sky_stratified200_retrieval_manifest.json"
    )


def test_legacy_stratified90_schema_uses_legacy_manifest():
    assert is_sky_sample_schema("dr24-stratified-90-lightcurve-sample-v1") is False
    assert (
        retrieval_manifest_name("dr24-stratified-90-lightcurve-sample-v1")
        == "dr24_stratified90_retrieval_manifest.json"
    )


def test_unknown_schema_has_no_manifest_name():
    with pytest.raises(ValueError, match="unsupported DR24 sample schema"):
        retrieval_manifest_name("unknown-schema")


def test_load_sample_accepts_pinned_small_sample(tmp_path):
    payload = {
        "schema_version": "dr24-stratified-90-lightcurve-sample-v1",
        "sample_id": "test",
        "oid_count": 2,
        "oids": [101, 102],
    }
    path = tmp_path / "sample.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    loaded, oids = load_sample(path)
    assert loaded["sample_id"] == "test"
    assert oids == [101, 102]


def test_load_sample_accepts_sky_stratified_manifest(tmp_path):
    for schema in (
        "dr24-sky-stratified-200-lightcurve-sample-v1",
        "dr24-sky-stratified-200-lightcurve-sample-v2",
        "dr24-sky-stratified-200-lightcurve-sample-v3",
        "dr24-sky-stratified-200-lightcurve-sample-v4",
        "dr24-sky-stratified-200-lightcurve-sample-v5",
        "dr24-sky-stratified-200-lightcurve-sample-v6",
    ):
        payload = {
            "schema_version": schema,
            "sample_id": "dr24-sky-stratified-200",
            "oid_count": 2,
            "oids": [101, 102],
            "selection": {"method": "ordered-healpix-partition-sample"},
        }
        path = tmp_path / "sample.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        loaded, oids = load_sample(path)
        assert loaded["sample_id"] == "dr24-sky-stratified-200"
        assert oids == [101, 102]


def _fake_dr24_lightcurve_row(oid: int) -> dict:
    return {
        "objectid": oid,
        "filterid": 1,
        "fieldid": 123,
        "rcid": 4,
        "objra": 12.5,
        "objdec": -4.5,
        "nepochs": 1,
        "lightcurve": pd.DataFrame(
            {
                "hmjd": [60000.0],
                "mag": [18.0],
                "magerr": [0.1],
                "clrcoeff": [0.0],
                "catflags": [0],
            }
        ),
    }


def test_retrieve_batched_uses_bounded_queries_and_writes_checkpoints(
    tmp_path, monkeypatch
):
    requested_oids = list(range(101, 112))
    returned_oids = requested_oids[:-1]

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})
            self.search_calls = []

        def id_search(self, *, values):
            self.search_calls.append(values)
            batch = values["objectid"]
            rows = [
                _fake_dr24_lightcurve_row(oid) for oid in batch if oid in returned_oids
            ]
            return SimpleNamespace(compute=lambda: pd.DataFrame(rows))

    catalog = FakeCatalog()
    fake_lsdb = SimpleNamespace(open_catalog=lambda *args, **kwargs: catalog)
    monkeypatch.setitem(sys.modules, "lsdb", fake_lsdb)

    summaries, epochs, retrieval = retrieve_batched(
        requested_oids,
        tmp_path,
        batch_size=10,
        sample_content_sha256="a" * 64,
    )

    assert catalog.search_calls == [
        {"objectid": requested_oids[:10]},
        {"objectid": requested_oids[10:]},
    ]
    assert retrieval["catalog_query_count"] == 2
    assert retrieval["catalog_query_attempts"] == 2
    assert retrieval["retrieval_method"] == (
        "bounded_indexed_query_per_batch_with_atomic_checkpoints"
    )
    assert [row["objectid"] for row in summaries] == returned_oids
    assert len(epochs) == len(returned_oids)
    assert retrieval["returned_oids"] == returned_oids
    assert retrieval["missing_oids"] == [requested_oids[-1]]
    assert len(retrieval["batch_statuses"]) == 2
    assert retrieval["batch_statuses"][0]["status"] == "COMPLETE"
    assert retrieval["batch_statuses"][1]["status"] == "MISSING_OIDS"
    assert retrieval["batch_statuses"][1]["missing_oids"] == [requested_oids[-1]]

    progress = json.loads(
        (tmp_path / "dr24_retrieval_progress.json").read_text(encoding="utf-8")
    )
    assert progress["schema_version"] == "dr24-retrieval-progress-v4"
    assert len(progress["completed_batches"]) == 2
    run_metadata = json.loads(
        (tmp_path / "dr24_retrieval_run.json").read_text(encoding="utf-8")
    )
    assert run_metadata["schema_version"] == "dr24-retrieval-run-v2"
    assert run_metadata["sample_content_sha256"] == "a" * 64
    checkpoint = json.loads(
        (tmp_path / "retrieval_batches" / "batch_001.json").read_text(encoding="utf-8")
    )
    assert checkpoint["schema_version"] == "dr24-retrieval-batch-checkpoint-v2"
    assert checkpoint["sample_content_sha256"] == "a" * 64
    assert (tmp_path / "retrieval_batches" / "batch_001.json").is_file()
    assert (tmp_path / "retrieval_batches" / "batch_002.json").is_file()


def test_retrieve_batched_resumes_only_hash_verified_matching_checkpoints(
    tmp_path, monkeypatch
):
    requested_oids = list(range(201, 212))

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})
            self.search_calls = []

        def id_search(self, *, values):
            self.search_calls.append(values)
            rows = [_fake_dr24_lightcurve_row(oid) for oid in values["objectid"]]
            return SimpleNamespace(compute=lambda: pd.DataFrame(rows))

    catalog = FakeCatalog()
    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: catalog),
    )

    retrieve_batched(
        requested_oids,
        tmp_path,
        batch_size=10,
        sample_content_sha256="b" * 64,
    )
    catalog.search_calls.clear()

    summaries, epochs, retrieval = retrieve_batched(
        requested_oids,
        tmp_path,
        batch_size=10,
        sample_content_sha256="b" * 64,
        resume=True,
    )

    assert catalog.search_calls == []
    assert len(summaries) == len(requested_oids)
    assert len(epochs) == len(requested_oids)
    assert retrieval["resumed_batch_count"] == 2
    assert retrieval["catalog_query_count"] == 2


def test_retrieve_batched_rejects_modified_checkpoint_on_resume(tmp_path, monkeypatch):
    requested_oids = [301]

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})

        def id_search(self, *, values):
            rows = [_fake_dr24_lightcurve_row(oid) for oid in values["objectid"]]
            return SimpleNamespace(compute=lambda: pd.DataFrame(rows))

    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: FakeCatalog()),
    )
    retrieve_batched(
        requested_oids,
        tmp_path,
        sample_content_sha256="c" * 64,
    )
    checkpoint = tmp_path / "retrieval_batches" / "batch_001.json"
    checkpoint.write_text(
        checkpoint.read_text(encoding="utf-8") + " ", encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Checkpoint hash mismatch"):
        retrieve_batched(
            requested_oids,
            tmp_path,
            sample_content_sha256="c" * 64,
            resume=True,
        )


def test_retrieve_batched_retries_failed_batches_and_preserves_history(
    tmp_path, monkeypatch
):
    requested_oids = [401]
    calls = {"count": 0}

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})

        def id_search(self, *, values):
            calls["count"] += 1
            if calls["count"] == 1:
                raise RuntimeError("temporary source error")
            rows = [_fake_dr24_lightcurve_row(oid) for oid in values["objectid"]]
            return SimpleNamespace(compute=lambda: pd.DataFrame(rows))

    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: FakeCatalog()),
    )
    first_summaries, _, first = retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="d" * 64,
    )
    assert first_summaries == []
    assert len(first["failed_batches"]) == 1
    assert first["catalog_query_count"] == 1
    assert first["catalog_query_attempts"] == 1
    assert not (tmp_path / "retrieval_batches" / "batch_001.json").exists()

    history_path = tmp_path / "dr24_retrieval_failure_history.json"
    first_history = json.loads(history_path.read_text(encoding="utf-8"))
    assert first_history["schema_version"] == "dr24-retrieval-failure-history-v1"
    assert len(first_history["events"]) == 1
    failure_event = first_history["events"][0]
    assert failure_event["event_type"] == "BATCH_FAILED"
    assert failure_event["batch_index"] == 1
    assert failure_event["requested_oids"] == requested_oids
    assert failure_event["error_type"] == "RuntimeError"
    failure_id = failure_event["event_id"]

    second_summaries, _, second = retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="d" * 64,
        resume=True,
    )
    assert len(second_summaries) == 1
    assert second["failed_batches"] == []
    assert second["catalog_query_count"] == 2
    assert second["catalog_query_attempts"] == 2
    assert second["batch_statuses"][0]["status"] == "COMPLETE"
    assert calls["count"] == 2

    final_history = json.loads(history_path.read_text(encoding="utf-8"))
    assert [event["event_type"] for event in final_history["events"]] == [
        "BATCH_FAILED",
        "BATCH_RETRY_COMPLETED",
    ]
    retry_event = final_history["events"][1]
    assert retry_event["recovered_failure_ids"] == [failure_id]
    assert retry_event["outcome_status"] == "COMPLETE"
    assert len(second["failure_history"]) == 2
    assert (
        second["failure_history_sha256"]
        == hashlib.sha256(history_path.read_bytes()).hexdigest()
    )
    checkpoint = tmp_path / "retrieval_batches" / "batch_001.json"
    assert checkpoint.is_file()


def test_retrieve_batched_migrates_legacy_failed_batch_history_on_resume(
    tmp_path, monkeypatch
):
    requested_oids = [402]
    calls = {"count": 0}

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})

        def id_search(self, *, values):
            calls["count"] += 1
            if calls["count"] == 1:
                raise RuntimeError("legacy temporary source error")
            rows = [_fake_dr24_lightcurve_row(oid) for oid in values["objectid"]]
            return SimpleNamespace(compute=lambda: pd.DataFrame(rows))

    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: FakeCatalog()),
    )
    _, _, first = retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="e" * 64,
    )
    assert len(first["failed_batches"]) == 1

    # Simulate a v4 artifact created before the append-only sidecar existed.
    (tmp_path / "dr24_retrieval_failure_history.json").unlink()
    second_summaries, _, second = retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="e" * 64,
        resume=True,
    )
    assert len(second_summaries) == 1
    assert second["failed_batches"] == []
    assert calls["count"] == 2
    events = second["failure_history"]
    assert [event["event_type"] for event in events] == [
        "BATCH_FAILED",
        "BATCH_RETRY_COMPLETED",
    ]
    assert events[0]["source"] == "legacy_progress"
    assert events[0]["occurred_at_utc"] is None
    assert events[0]["time_status"] == "NOT_RECORDED_IN_LEGACY_PROGRESS"
    assert events[1]["recovered_failure_ids"] == [events[0]["event_id"]]


def test_retrieve_batched_resumes_partial_checkpoints_and_queries_only_missing_batch(
    tmp_path, monkeypatch
):
    requested_oids = list(range(501, 512))

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})
            self.search_calls = []

        def id_search(self, *, values):
            self.search_calls.append(values)
            rows = [_fake_dr24_lightcurve_row(oid) for oid in values["objectid"]]
            return SimpleNamespace(compute=lambda: pd.DataFrame(rows))

    catalog = FakeCatalog()
    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: catalog),
    )

    retrieve_batched(
        requested_oids,
        tmp_path,
        batch_size=10,
        sample_content_sha256="e" * 64,
    )
    assert len(catalog.search_calls) == 2
    catalog.search_calls.clear()

    progress_path = tmp_path / "dr24_retrieval_progress.json"
    progress = json.loads(progress_path.read_text(encoding="utf-8"))
    assert set(progress["completed_batches"]) == {"1", "2"}
    del progress["completed_batches"]["2"]
    progress_path.write_text(
        json.dumps(progress, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (tmp_path / "retrieval_batches" / "batch_002.json").unlink()

    summaries, epochs, retrieval = retrieve_batched(
        requested_oids,
        tmp_path,
        batch_size=10,
        sample_content_sha256="e" * 64,
        resume=True,
    )

    assert catalog.search_calls == [{"objectid": requested_oids[10:]}]
    assert len(summaries) == len(requested_oids)
    assert len(epochs) == len(requested_oids)
    assert retrieval["resumed_batch_count"] == 1
    assert retrieval["catalog_query_count"] == 3
    assert retrieval["catalog_query_attempts"] == 3
    assert retrieval["failed_batches"] == []
    assert (tmp_path / "retrieval_batches" / "batch_001.json").is_file()
    assert (tmp_path / "retrieval_batches" / "batch_002.json").is_file()
    updated_progress = json.loads(progress_path.read_text(encoding="utf-8"))
    assert set(updated_progress["completed_batches"]) == {"1", "2"}
    assert updated_progress["catalog_query_count"] == 3
    assert updated_progress["catalog_query_attempts"] == 3


def test_retry_with_missing_oids_does_not_resolve_prior_failure(tmp_path, monkeypatch):
    requested_oids = [601]
    calls = {"count": 0}

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})

        def id_search(self, *, values):
            calls["count"] += 1
            if calls["count"] == 1:
                raise RuntimeError("temporary source error")
            return SimpleNamespace(compute=lambda: pd.DataFrame())

    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: FakeCatalog()),
    )

    _, _, first = retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="f" * 64,
    )
    assert len(first["failed_batches"]) == 1

    _, _, second = retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="f" * 64,
        resume=True,
    )
    assert second["missing_oids"] == requested_oids
    assert second["batch_statuses"][0]["status"] == "MISSING_OIDS"

    history_path = tmp_path / "dr24_retrieval_failure_history.json"
    history = json.loads(history_path.read_text(encoding="utf-8"))
    assert [event["event_type"] for event in history["events"]] == [
        "BATCH_FAILED",
        "BATCH_RETRY_COMPLETED",
    ]
    failure_id = history["events"][0]["event_id"]
    retry_event = history["events"][1]
    assert retry_event["outcome_status"] == "MISSING_OIDS"
    assert retry_event["recovered_failure_ids"] == []
    assert retry_event["unresolved_failure_ids"] == [failure_id]
    assert retry_event["returned_oids"] == []
    assert retry_event["missing_oids"] == requested_oids

    # Reusing a partial checkpoint is not another retry and must not close
    # the unresolved failure event or append a duplicate recovery record.
    _, _, third = retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="f" * 64,
        resume=True,
    )
    assert third["missing_oids"] == requested_oids
    assert calls["count"] == 2
    final_history = json.loads(history_path.read_text(encoding="utf-8"))
    assert final_history == history


def test_resume_rejects_failure_history_from_another_sample(tmp_path, monkeypatch):
    requested_oids = [701]

    class FakeCatalog:
        def __init__(self):
            self.all_columns = set(CATALOG_COLUMNS)
            self.hc_collection = SimpleNamespace(all_indexes={"objectid": object()})

        def id_search(self, *, values):
            raise RuntimeError("temporary source error")

    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: FakeCatalog()),
    )
    retrieve_batched(
        requested_oids,
        tmp_path,
        max_attempts=1,
        sample_content_sha256="1" * 64,
    )

    history_path = tmp_path / "dr24_retrieval_failure_history.json"
    history = json.loads(history_path.read_text(encoding="utf-8"))
    history["events"][0]["sample_content_sha256"] = "2" * 64
    history_path.write_text(
        json.dumps(history, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="failure history sample mismatch"):
        retrieve_batched(
            requested_oids,
            tmp_path,
            max_attempts=1,
            sample_content_sha256="1" * 64,
            resume=True,
        )
