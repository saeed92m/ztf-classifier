"""Acquire and QC a pinned stratified sample of ZTF DR24 light curves.

This is a bounded scientific diagnostic. It preserves per-OID identity and raw
photometry fields. One OID is not proof of one physical source. The output does
not approve a labelled training cohort or a production QC policy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path
import time
from typing import Any

import numpy as np
import pandas as pd

from ztf_classifier.reproducibility.checksums import sha256_json_payload

try:
    from scripts.probe_ztf_dr24_lightcurve_payload import (
        CATALOG_COLUMNS,
        DR24_LIGHTCURVES_HATS,
        PAYLOAD_COLUMNS,
        _nested_frame,
        _version,
        summarize_payload,
    )
except ModuleNotFoundError:
    from probe_ztf_dr24_lightcurve_payload import (
        CATALOG_COLUMNS,
        DR24_LIGHTCURVES_HATS,
        PAYLOAD_COLUMNS,
        _nested_frame,
        _version,
        summarize_payload,
    )


EPOCH_COLUMNS = ("objectid", "filterid", "fieldid", "rcid", *PAYLOAD_COLUMNS)


def build_epoch_frame(epoch_rows: list[dict[str, Any]]) -> pd.DataFrame:
    """Build the epoch table with a stable schema after checkpoint JSON reloads."""
    return pd.DataFrame(epoch_rows, columns=EPOCH_COLUMNS)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sample_content_sha256(sample: dict[str, Any]) -> str:
    """Return stable sample identity and verify any declared content digest.

    The exact JSON file checksum is recorded separately as
    sample_manifest_sha256. Generation time is provenance, not sample
    content, so it is excluded from this canonical identity digest.
    """
    digest = sha256_json_payload(
        sample, exclude_top_level_keys=("created_at_utc", "sample_content_sha256"),
    )
    declared = sample.get("sample_content_sha256")
    schema_version = sample.get("schema_version")
    if (
        schema_version == "dr24-sky-stratified-200-lightcurve-sample-v6"
        and declared is None
    ):
        raise ValueError("v6 sample manifest is missing sample_content_sha256")
    if declared is not None and declared != digest:
        raise ValueError(
            "sample_content_sha256 does not match canonical manifest content"
        )
    return digest


def summarize_lightcurve_qc(objectid: int, frame: pd.DataFrame) -> dict[str, Any]:
    """Summarize source-native QC diagnostics without filtering observations."""
    required = {"hmjd", "mag", "magerr", "clrcoeff", "catflags"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"DR24 payload missing QC columns: {', '.join(missing)}")

    hmjd = pd.to_numeric(frame["hmjd"], errors="coerce")
    mag = pd.to_numeric(frame["mag"], errors="coerce")
    magerr = pd.to_numeric(frame["magerr"], errors="coerce")
    flags = pd.to_numeric(frame["catflags"], errors="coerce")

    finite_hmjd = np.isfinite(hmjd.to_numpy(dtype=float))
    finite_mag = np.isfinite(mag.to_numpy(dtype=float))
    finite_magerr = np.isfinite(magerr.to_numpy(dtype=float))
    finite_flags = np.isfinite(flags.to_numpy(dtype=float))
    positive_error = finite_magerr & (magerr.to_numpy(dtype=float) > 0)
    negative_error = finite_magerr & (magerr.to_numpy(dtype=float) < 0)
    zero_error = finite_magerr & (magerr.to_numpy(dtype=float) == 0)

    flag_values = flags.to_numpy(dtype=float)
    flag_integer = finite_flags & (flag_values == np.floor(np.where(finite_flags, flag_values, 0)))
    strict_clean = finite_flags & (flag_values == 0)
    below_bit15 = finite_flags & (flag_values < 32768)

    ordered_times = np.sort(hmjd.to_numpy(dtype=float)[finite_hmjd])
    intervals = np.diff(ordered_times)
    positive_intervals = intervals[intervals > 0]
    unique_flags: dict[str, int] = {}
    for value, count in flags.value_counts(dropna=False).items():
        if pd.isna(value):
            key = "null"
        elif float(value).is_integer():
            key = str(int(value))
        else:
            key = str(value)
        unique_flags[key] = int(count)

    return {
        "objectid": int(objectid),
        "row_count": int(len(frame)),
        "hmjd_finite_count": int(finite_hmjd.sum()),
        "hmjd_nonfinite_count": int((~finite_hmjd).sum()),
        "mag_finite_count": int(finite_mag.sum()),
        "mag_nonfinite_count": int((~finite_mag).sum()),
        "magerr_finite_count": int(finite_magerr.sum()),
        "magerr_nonfinite_count": int((~finite_magerr).sum()),
        "magerr_positive_count": int(positive_error.sum()),
        "magerr_zero_count": int(zero_error.sum()),
        "magerr_negative_count": int(negative_error.sum()),
        "catflags_finite_count": int(finite_flags.sum()),
        "catflags_missing_or_nonfinite_count": int((~finite_flags).sum()),
        "catflags_integer_count": int(flag_integer.sum()),
        "catflags_noninteger_count": int((finite_flags & ~flag_integer).sum()),
        "catflags_zero_count": int(strict_clean.sum()),
        "catflags_nonzero_count": int((finite_flags & ~strict_clean).sum()),
        "catflags_below_32768_count": int(below_bit15.sum()),
        "catflags_at_or_above_32768_count": int((finite_flags & (flag_values >= 32768)).sum()),
        "catflags_value_counts": unique_flags,
        "hmjd_min": None if not finite_hmjd.any() else float(np.min(hmjd.to_numpy(dtype=float)[finite_hmjd])),
        "hmjd_max": None if not finite_hmjd.any() else float(np.max(hmjd.to_numpy(dtype=float)[finite_hmjd])),
        "hmjd_baseline_days": None if len(ordered_times) < 2 else float(ordered_times[-1] - ordered_times[0]),
        "duplicate_hmjd_count": int((intervals == 0).sum()),
        "positive_cadence_interval_count": int(len(positive_intervals)),
        "median_positive_cadence_days": None if not len(positive_intervals) else float(np.median(positive_intervals)),
        "min_positive_cadence_days": None if not len(positive_intervals) else float(np.min(positive_intervals)),
        "max_positive_cadence_days": None if not len(positive_intervals) else float(np.max(positive_intervals)),
        "diagnostic_strict_clean_positive_error_count": int((strict_clean & positive_error).sum()),
        "diagnostic_catflags_below_32768_positive_error_count": int((below_bit15 & positive_error).sum()),
        "qc_disposition": "DIAGNOSTIC_ONLY_NO_ROW_FILTERING",
    }


def load_sample(path: Path) -> tuple[dict[str, Any], list[int]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    supported_schemas = {
        "dr24-stratified-90-lightcurve-sample-v1",
        "dr24-sky-stratified-200-lightcurve-sample-v1",
        "dr24-sky-stratified-200-lightcurve-sample-v2",
        "dr24-sky-stratified-200-lightcurve-sample-v3",
        "dr24-sky-stratified-200-lightcurve-sample-v4",
        "dr24-sky-stratified-200-lightcurve-sample-v5",
        "dr24-sky-stratified-200-lightcurve-sample-v6",
    }
    if payload.get("schema_version") not in supported_schemas:
        raise ValueError("unsupported DR24 sample manifest schema")
    oids = payload.get("oids")
    if not isinstance(oids, list) or not oids:
        raise ValueError("sample manifest must contain a non-empty OID list")
    if len(oids) != payload.get("oid_count"):
        raise ValueError("OID count does not match the sample manifest")
    if len(oids) > 200:
        raise ValueError("bounded DR24 sample is limited to 200 OIDs")
    if any(not isinstance(value, int) or isinstance(value, bool) or value <= 0 for value in oids):
        raise ValueError("all OIDs must be positive integers")
    if len(set(oids)) != len(oids):
        raise ValueError("sample manifest contains duplicate OIDs")
    if oids != sorted(oids):
        raise ValueError("sample OIDs must be numerically sorted")
    return payload, oids


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> str:
    """Write deterministic JSON atomically and return its SHA-256."""
    encoded = json.dumps(
        payload, indent=2, sort_keys=True, allow_nan=False
    ) + "\n"
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(encoded, encoding="utf-8")
    temporary.replace(path)
    return sha256_file(path)


def _failure_history_event_id(event: dict[str, Any]) -> str:
    """Return a stable event identity independent of wall-clock timestamps."""
    identity = {
        key: value
        for key, value in event.items()
        if key not in {"event_id", "occurred_at_utc"}
    }
    return sha256_json_payload(identity)


def _load_failure_history(
    path: Path,
    legacy_failed_batches: list[dict[str, Any]],
    *,
    sample_content_sha256: str,
    code_revision: str,
) -> dict[str, Any]:
    """Load the append-only failure ledger or migrate legacy progress failures."""
    if path.is_file():
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("schema_version") != "dr24-retrieval-failure-history-v1":
            raise ValueError("Cannot resume: unsupported retrieval failure-history schema.")
        events = payload.get("events")
        if not isinstance(events, list):
            raise ValueError("Cannot resume: retrieval failure history has no event list.")
        seen_event_ids: set[str] = set()
        unresolved_by_batch: dict[int, set[str]] = {}
        batch_oids_by_index: dict[int, list[int]] = {}
        for event in events:
            if (
                not isinstance(event, dict)
                or event.get("event_type") not in {"BATCH_FAILED", "BATCH_RETRY_COMPLETED"}
                or not isinstance(event.get("event_id"), str)
            ):
                raise ValueError("Cannot resume: retrieval failure history contains an invalid event.")
            if event.get("sample_content_sha256") != sample_content_sha256:
                raise ValueError("Cannot resume: retrieval failure history sample mismatch.")
            if event.get("code_revision") != code_revision:
                raise ValueError("Cannot resume: retrieval failure history code revision mismatch.")
            event_id = event["event_id"]
            if event_id in seen_event_ids or event_id != _failure_history_event_id(event):
                raise ValueError("Cannot resume: retrieval failure history event ID mismatch or duplicate.")
            seen_event_ids.add(event_id)

            batch_index = event.get("batch_index")
            requested_oids = event.get("requested_oids")
            if (
                not isinstance(batch_index, int)
                or isinstance(batch_index, bool)
                or batch_index < 1
                or not isinstance(requested_oids, list)
                or not requested_oids
                or any(
                    not isinstance(oid, int) or isinstance(oid, bool) or oid <= 0
                    for oid in requested_oids
                )
            ):
                raise ValueError("Cannot resume: retrieval failure history has invalid batch identity.")
            known_oids = batch_oids_by_index.setdefault(batch_index, requested_oids)
            if known_oids != requested_oids:
                raise ValueError("Cannot resume: retrieval failure history batch OID mismatch.")

            unresolved = unresolved_by_batch.setdefault(batch_index, set())
            if event["event_type"] == "BATCH_FAILED":
                unresolved.add(event_id)
                continue

            recovered = event.get("recovered_failure_ids", [])
            if not isinstance(recovered, list) or any(
                not isinstance(value, str) for value in recovered
            ):
                raise ValueError("Cannot resume: retrieval failure history has invalid recovery links.")
            if event.get("outcome_status") != "COMPLETE" and recovered:
                raise ValueError("Cannot resume: partial retry cannot resolve a failed batch.")
            if not set(recovered).issubset(unresolved):
                raise ValueError("Cannot resume: retry references an unknown or already resolved failure.")
            if event.get("outcome_status") == "COMPLETE":
                unresolved.difference_update(recovered)
            if "unresolved_failure_ids" in event and set(
                event["unresolved_failure_ids"]
            ) != unresolved:
                raise ValueError("Cannot resume: unresolved failure links do not match event history.")
        return payload

    events: list[dict[str, Any]] = []
    for index, failure in enumerate(legacy_failed_batches):
        event = {
            "event_type": "BATCH_FAILED",
            "occurred_at_utc": None,
            "time_status": "NOT_RECORDED_IN_LEGACY_PROGRESS",
            "source": "legacy_progress",
            "sample_content_sha256": sample_content_sha256,
            "code_revision": code_revision,
            "batch_index": int(failure["batch_index"]),
            "requested_oids": [int(value) for value in failure.get("requested_oids", [])],
            "attempts": int(failure.get("attempts", 0)),
            "query_attempt_start": None,
            "query_attempt_end": None,
            "error_type": str(failure.get("error_type", "UnknownError")),
            "error": str(failure.get("error", "")),
            "legacy_event_index": index,
        }
        event["event_id"] = _failure_history_event_id(event)
        events.append(event)

    payload = {
        "schema_version": "dr24-retrieval-failure-history-v1",
        "events": events,
    }
    _atomic_write_json(path, payload)
    return payload


def _unresolved_failure_ids(
    events: list[dict[str, Any]],
    batch_index: int,
) -> list[str]:
    """Return failed-event IDs that have no later completed retry event."""
    unresolved: list[str] = []
    for event in events:
        if int(event.get("batch_index", -1)) != batch_index:
            continue
        if event.get("event_type") == "BATCH_FAILED":
            event_id = str(event["event_id"])
            if event_id not in unresolved:
                unresolved.append(event_id)
        elif (
            event.get("event_type") == "BATCH_RETRY_COMPLETED"
            and event.get("outcome_status") == "COMPLETE"
        ):
            resolved = set(event.get("recovered_failure_ids", []))
            unresolved = [event_id for event_id in unresolved if event_id not in resolved]
    return sorted(unresolved)


def retrieve_batched(
    oids: list[int],
    output_dir: Path,
    *,
    batch_size: int = 10,
    max_attempts: int = 3,
    sample_content_sha256: str | None = None,
    resume: bool = False,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Retrieve small indexed OID batches with durable, verifiable checkpoints.

    A single query for a large OID list can cause LSDB to materialize an
    unacceptably large catalog. Keep every source query bounded to at most ten
    OIDs. Each completed batch is written to an atomic JSON checkpoint before
    the next source query starts.

    Resume is explicit. It reuses only checkpoints whose sample, code revision,
    source schema, requested OIDs and checkpoint hashes match this run. The
    source is live and has no pinned immutable snapshot here, so a resumed
    result is explicitly marked as a multi-time diagnostic. Never issue a
    catalog query for more than ten OIDs in one batch.
    """
    import lsdb

    if not 1 <= batch_size <= 10:
        raise ValueError("DR24 payload batches must contain 1 to 10 OIDs.")
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least one.")
    if not oids or len(oids) != len(set(oids)):
        raise ValueError("Requested OIDs must be non-empty and unique.")

    output_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir = output_dir / "retrieval_batches"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    progress_path = output_dir / "dr24_retrieval_progress.json"
    run_metadata_path = output_dir / "dr24_retrieval_run.json"
    failure_history_path = output_dir / "dr24_retrieval_failure_history.json"

    catalog = lsdb.open_catalog(
        DR24_LIGHTCURVES_HATS,
        columns=list(CATALOG_COLUMNS),
    )
    available = set(catalog.all_columns)
    missing_columns = sorted(set(CATALOG_COLUMNS) - available)
    if missing_columns:
        raise ValueError(
            "DR24 HATS schema missing columns: " + ", ".join(missing_columns)
        )
    indexes = list(catalog.hc_collection.all_indexes.keys())
    if "objectid" not in indexes:
        raise ValueError("DR24 Lightcurves has no objectid index; refusing full scan.")

    schema_columns = sorted(str(column) for column in available)
    schema_bytes = json.dumps(
        schema_columns, separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")
    schema_sha256 = hashlib.sha256(schema_bytes).hexdigest()
    code_revision = os.environ.get("GITHUB_SHA", "unknown")
    sample_content_sha256 = sample_content_sha256 or sha256_json_payload({"oids": oids})
    if (
        not isinstance(sample_content_sha256, str)
        or len(sample_content_sha256) != 64
        or any(character not in "0123456789abcdef" for character in sample_content_sha256)
    ):
        raise ValueError("sample_content_sha256 must be a lowercase SHA-256 digest.")
    batches = [
        oids[index : index + batch_size]
        for index in range(0, len(oids), batch_size)
    ]

    run_metadata = {
        "schema_version": "dr24-retrieval-run-v2",
        "sample_content_sha256": sample_content_sha256,
        "code_revision": code_revision,
        "source": "IRSA ZTF DR24 Lightcurves HATS",
        "catalog_uri": DR24_LIGHTCURVES_HATS,
        "catalog_schema_sha256": schema_sha256,
        "requested_oids": oids,
        "batch_size": batch_size,
        "batch_count": len(batches),
        "created_at_utc": datetime.now(UTC).isoformat(),
        "runtime": {
            "python": __import__("sys").version.split()[0],
            "pandas": pd.__version__,
            "lsdb": _version("lsdb"),
            "s3fs": _version("s3fs"),
        },
    }

    if resume:
        if not run_metadata_path.is_file() or not progress_path.is_file():
            raise ValueError("Cannot resume: retrieval run metadata or progress is missing.")
        previous_metadata = json.loads(run_metadata_path.read_text(encoding="utf-8"))
        if previous_metadata.get("schema_version") != "dr24-retrieval-run-v2":
            raise ValueError("Cannot resume: unsupported retrieval run schema.")
        for key in (
            "sample_content_sha256",
            "code_revision",
            "source",
            "catalog_uri",
            "catalog_schema_sha256",
            "requested_oids",
            "batch_size",
            "batch_count",
            "runtime",
        ):
            if previous_metadata.get(key) != run_metadata.get(key):
                raise ValueError(f"Cannot resume: retrieval metadata mismatch for {key}.")
        progress = json.loads(progress_path.read_text(encoding="utf-8"))
        if progress.get("schema_version") != "dr24-retrieval-progress-v4":
            raise ValueError("Cannot resume: unsupported retrieval progress schema.")
    else:
        if (
            run_metadata_path.exists()
            or progress_path.exists()
            or failure_history_path.exists()
            or any(checkpoint_dir.glob("*.json"))
        ):
            raise ValueError(
                "Retrieval output already contains run data; use --resume with the same sample and code."
            )
        _atomic_write_json(run_metadata_path, run_metadata)
        progress = {
            "schema_version": "dr24-retrieval-progress-v4",
            "completed_batches": {},
            "batch_statuses": [],
            "failed_batches": [],
            "catalog_query_count": 0,
            "catalog_query_attempts": 0,
            "catalog_compute_seconds": 0.0,
        }
        _atomic_write_json(progress_path, progress)

    failure_history_payload = _load_failure_history(
        failure_history_path,
        progress.get("failed_batches", []),
        sample_content_sha256=sample_content_sha256,
        code_revision=code_revision,
    )
    failure_history_events = failure_history_payload["events"]

    summaries: list[dict[str, Any]] = []
    epoch_rows: list[dict[str, Any]] = []
    batch_statuses: list[dict[str, Any]] = []
    failed_batches: list[dict[str, Any]] = []
    returned_all: set[int] = set()
    resumed_batch_count = 0
    catalog_query_count = int(progress.get("catalog_query_count", 0))
    catalog_query_attempts = int(progress.get("catalog_query_attempts", 0))
    catalog_compute_seconds = float(progress.get("catalog_compute_seconds", 0.0))
    completed = progress.get("completed_batches", {})

    for batch_index, batch in enumerate(batches, start=1):
        checkpoint_path = checkpoint_dir / f"batch_{batch_index:03d}.json"
        batch_key = str(batch_index)
        existing = completed.get(batch_key)

        if existing and not checkpoint_path.is_file():
            raise ValueError(
                f"Progress references a missing checkpoint: {checkpoint_path.name}."
            )
        if checkpoint_path.exists():
            if not resume or not existing:
                raise ValueError(
                    f"Checkpoint {checkpoint_path.name} exists without an authorized resume record."
                )
            checkpoint_bytes = checkpoint_path.read_bytes()
            checkpoint_sha256 = hashlib.sha256(checkpoint_bytes).hexdigest()
            if checkpoint_sha256 != existing.get("checkpoint_sha256"):
                raise ValueError(f"Checkpoint hash mismatch: {checkpoint_path.name}.")
            checkpoint = json.loads(checkpoint_bytes)
            if checkpoint.get("schema_version") != "dr24-retrieval-batch-checkpoint-v2":
                raise ValueError(f"Unsupported checkpoint schema: {checkpoint_path.name}.")
            if checkpoint.get("requested_oids") != batch:
                raise ValueError(f"Checkpoint OID mismatch: {checkpoint_path.name}.")
            if checkpoint.get("sample_content_sha256") != sample_content_sha256:
                raise ValueError(f"Checkpoint sample mismatch: {checkpoint_path.name}.")
            if checkpoint.get("catalog_schema_sha256") != schema_sha256:
                raise ValueError(f"Checkpoint schema mismatch: {checkpoint_path.name}.")
            summaries.extend(checkpoint["summaries"])
            epoch_rows.extend(checkpoint["epochs"])
            returned_all.update(checkpoint["returned_oids"])
            batch_statuses.append(checkpoint["batch_status"])
            resumed_batch_count += 1
            unresolved = _unresolved_failure_ids(failure_history_events, batch_index)
            checkpoint_status = checkpoint["batch_status"].get("status")
            # Reusing a checkpoint is not a new retry. It can close earlier
            # failure events only when that checkpoint accounts for every OID.
            if unresolved and checkpoint_status == "COMPLETE":
                recovery_event = {
                    "event_type": "BATCH_RETRY_COMPLETED",
                    "occurred_at_utc": datetime.now(UTC).isoformat(),
                    "sample_content_sha256": sample_content_sha256,
                    "code_revision": code_revision,
                    "batch_index": batch_index,
                    "requested_oids": batch,
                    "recovered_failure_ids": unresolved,
                    "unresolved_failure_ids": [],
                    "returned_oids": checkpoint["batch_status"].get("returned_oids", []),
                    "missing_oids": checkpoint["batch_status"].get("missing_oids", []),
                    "recovery_source": "verified_checkpoint_reuse",
                    "outcome_status": checkpoint_status,
                    "query_attempt_start": None,
                    "query_attempt_end": None,
                    "attempts": int(checkpoint["batch_status"].get("attempts", 0)),
                }
                recovery_event["event_id"] = _failure_history_event_id(recovery_event)
                if not any(
                    event.get("event_id") == recovery_event["event_id"]
                    for event in failure_history_events
                ):
                    failure_history_events.append(recovery_event)
                    _atomic_write_json(
                        failure_history_path,
                        {
                            "schema_version": "dr24-retrieval-failure-history-v1",
                            "events": failure_history_events,
                        },
                    )
            continue

        attempts_used = 0
        query_seconds = 0.0
        last_error: Exception | None = None
        batch_summaries: list[dict[str, Any]] = []
        batch_epochs: list[dict[str, Any]] = []
        batch_returned: list[int] = []

        for attempt in range(1, max_attempts + 1):
            attempts_used = attempt
            batch_summaries = []
            batch_epochs = []
            batch_returned = []
            query_started = time.monotonic()
            try:
                result = catalog.id_search(values={"objectid": batch}).compute()
                if result.empty:
                    rows_by_oid = {}
                else:
                    if "objectid" not in result.columns:
                        result = result.reset_index()
                    if "objectid" not in result.columns:
                        raise ValueError("DR24 id_search result has no objectid column.")
                    if result["objectid"].duplicated().any():
                        raise ValueError("DR24 returned duplicate objectid rows.")
                    returned = {int(value) for value in result["objectid"].tolist()}
                    unexpected = sorted(returned - set(batch))
                    if unexpected:
                        raise ValueError(f"DR24 returned unrequested OIDs: {unexpected}")

                    rows_by_oid = {
                        int(row["objectid"]): row
                        for row in result.to_dict(orient="records")
                    }
                for oid in batch:
                    row = rows_by_oid.get(int(oid))
                    if row is None:
                        continue
                    payload = _nested_frame(row["lightcurve"], int(oid))
                    summary, epochs = summarize_payload(int(oid), row, payload)
                    batch_summaries.append(summary)
                    batch_epochs.extend(epochs)
                    batch_returned.append(int(oid))
                last_error = None
                break
            except Exception as exc:
                last_error = exc
                if attempt < max_attempts:
                    time.sleep(min(30, 3 * (2 ** (attempt - 1))))
            finally:
                query_seconds += time.monotonic() - query_started
                catalog_query_count += 1
                catalog_query_attempts += 1

        catalog_compute_seconds += query_seconds
        batch_missing = sorted(set(batch) - set(batch_returned))
        status = {
            "batch_index": batch_index,
            "requested_count": len(batch),
            "requested_oids": batch,
            "returned_count": len(batch_returned),
            "returned_oids": sorted(batch_returned),
            "missing_oids": batch_missing,
            "attempts": attempts_used,
            "query_seconds": round(query_seconds, 3),
            "status": (
                "FAILED" if last_error is not None
                else "COMPLETE" if not batch_missing
                else "MISSING_OIDS"
            ),
        }
        summaries.extend(batch_summaries)
        epoch_rows.extend(batch_epochs)
        returned_all.update(batch_returned)
        batch_statuses.append(status)
        checkpoint_sha256 = None
        if last_error is not None:
            failed_record = {
                **status,
                "error_type": type(last_error).__name__,
                "error": str(last_error),
            }
            failed_batches.append(failed_record)
            failure_event = {
                "event_type": "BATCH_FAILED",
                "occurred_at_utc": datetime.now(UTC).isoformat(),
                "sample_content_sha256": sample_content_sha256,
                "code_revision": code_revision,
                "batch_index": batch_index,
                "requested_oids": batch,
                "attempts": attempts_used,
                "query_attempt_start": catalog_query_attempts - attempts_used + 1,
                "query_attempt_end": catalog_query_attempts,
                "error_type": type(last_error).__name__,
                "error": str(last_error),
            }
            failure_event["event_id"] = _failure_history_event_id(failure_event)
            if not any(
                event.get("event_id") == failure_event["event_id"]
                for event in failure_history_events
            ):
                failure_history_events.append(failure_event)
                _atomic_write_json(
                    failure_history_path,
                    {
                        "schema_version": "dr24-retrieval-failure-history-v1",
                        "events": failure_history_events,
                    },
                )
        else:
            checkpoint = {
                "schema_version": "dr24-retrieval-batch-checkpoint-v2",
                "sample_content_sha256": sample_content_sha256,
                "code_revision": code_revision,
                "catalog_schema_sha256": schema_sha256,
                "retrieved_at_utc": datetime.now(UTC).isoformat(),
                "requested_oids": batch,
                "returned_oids": sorted(batch_returned),
                "missing_oids": batch_missing,
                "summaries": batch_summaries,
                "epochs": batch_epochs,
                "batch_status": status,
            }
            checkpoint_sha256 = _atomic_write_json(checkpoint_path, checkpoint)
            completed[batch_key] = {
                "checkpoint_sha256": checkpoint_sha256,
                "status": status["status"],
                "requested_oids": batch,
            }
            unresolved = _unresolved_failure_ids(failure_history_events, batch_index)
            if unresolved:
                recovery_event = {
                    "event_type": "BATCH_RETRY_COMPLETED",
                    "occurred_at_utc": datetime.now(UTC).isoformat(),
                    "sample_content_sha256": sample_content_sha256,
                    "code_revision": code_revision,
                    "batch_index": batch_index,
                    "requested_oids": batch,
                    "recovered_failure_ids": (
                        unresolved if status["status"] == "COMPLETE" else []
                    ),
                    "unresolved_failure_ids": (
                        [] if status["status"] == "COMPLETE" else unresolved
                    ),
                    "returned_oids": sorted(batch_returned),
                    "missing_oids": batch_missing,
                    "recovery_source": "new_query",
                    "outcome_status": status["status"],
                    "query_attempt_start": catalog_query_attempts - attempts_used + 1,
                    "query_attempt_end": catalog_query_attempts,
                    "attempts": attempts_used,
                }
                recovery_event["event_id"] = _failure_history_event_id(recovery_event)
                if not any(
                    event.get("event_id") == recovery_event["event_id"]
                    for event in failure_history_events
                ):
                    failure_history_events.append(recovery_event)
                    _atomic_write_json(
                        failure_history_path,
                        {
                            "schema_version": "dr24-retrieval-failure-history-v1",
                            "events": failure_history_events,
                        },
                    )
        progress = {
            "schema_version": "dr24-retrieval-progress-v4",
            "sample_content_sha256": sample_content_sha256,
            "code_revision": code_revision,
            "catalog_schema_sha256": schema_sha256,
            "batch_size": batch_size,
            "batch_count": len(batches),
            "completed_batches": completed,
            "batch_statuses": batch_statuses,
            "failed_batches": failed_batches,
            "catalog_query_count": catalog_query_count,
            "catalog_query_attempts": catalog_query_attempts,
            "catalog_compute_seconds": round(catalog_compute_seconds, 3),
            "requested_oids": len(oids),
            "returned_oids": len(returned_all),
            "epoch_rows": len(epoch_rows),
            "updated_at_utc": datetime.now(UTC).isoformat(),
        }
        _atomic_write_json(progress_path, progress)
        print(
            f"DR24 batch {batch_index}/{len(batches)}: "
            f"returned={len(batch_returned)}/{len(batch)} "
            f"total_oids={len(returned_all)}/{len(oids)} "
            f"epochs={len(epoch_rows)} "
            f"queries={catalog_query_count} "
            f"status={status['status']}",
            flush=True,
        )

    summaries.sort(key=lambda item: item["objectid"])
    epoch_rows.sort(
        key=lambda item: (
            int(item["objectid"]),
            float(item["hmjd"]) if item.get("hmjd") is not None else float("inf"),
        )
    )
    returned_sorted = sorted(returned_all)
    missing_sorted = sorted(set(oids) - returned_all)
    schema_columns = sorted(str(column) for column in available)
    retrieval = {
        "source": "IRSA ZTF DR24 Lightcurves HATS",
        "catalog_uri": DR24_LIGHTCURVES_HATS,
        "code_revision": code_revision,
        "index_column": "objectid",
        "index_columns": indexes,
        "catalog_schema": {
            "available_columns": schema_columns,
            "column_count": len(schema_columns),
            "column_names_sha256": schema_sha256,
        },
        "requested_oids": oids,
        "returned_oids": returned_sorted,
        "missing_oids": missing_sorted,
        "batch_size": batch_size,
        "batch_count": len(batches),
        "batch_statuses": batch_statuses,
        "failed_batches": failed_batches,
        "failure_history": failure_history_events,
        "failure_history_sha256": sha256_file(failure_history_path),
        "failure_history_path": failure_history_path.name,
        "retrieval_method": "bounded_indexed_query_per_batch_with_atomic_checkpoints",
        "catalog_query_count": catalog_query_count,
        "catalog_query_attempts": catalog_query_attempts,
        "catalog_compute_seconds": round(catalog_compute_seconds, 3),
        "resumed_batch_count": resumed_batch_count,
        "checkpoint_manifest": completed,
        "source_snapshot_consistency": "NOT_ATOMIC_ACROSS_LIVE_BATCH_READS",
        "runtime": run_metadata["runtime"],
    }
    return summaries, epoch_rows, retrieval

def object_metadata_by_oid(sample: dict[str, Any]) -> dict[int, dict[str, Any]]:
    """Index Objects Table metadata by OID for joins with Lightcurves payloads."""
    return {
        int(item["oid"]): item
        for item in sample.get("objects", [])
        if isinstance(item, dict) and item.get("oid") is not None
    }


def enrich_payload_summaries(
    summaries: list[dict[str, Any]],
    sample: dict[str, Any],
) -> list[dict[str, Any]]:
    """Join Objects Table metadata and check its filter code against payload filterid."""
    object_metadata = object_metadata_by_oid(sample)
    filter_to_id = {"zg": 1, "zr": 2, "zi": 3}
    for summary in summaries:
        metadata = object_metadata.get(int(summary["objectid"]))
        if metadata is None:
            summary["filtercode_filterid_match"] = None
            continue
        filtercode = str(metadata.get("filtercode", "")).strip()
        expected_filterid = filter_to_id.get(filtercode)
        summary["objects_table_filtercode"] = filtercode
        summary["objects_table_ngoodobsrel"] = metadata.get("ngoodobsrel")
        summary["objects_table_stratum_order"] = metadata.get("stratum_order")
        summary["objects_table_stratum_pixel"] = metadata.get("stratum_pixel")
        summary["filtercode_filterid_match"] = (
            None
            if expected_filterid is None
            else int(summary["filterid"]) == expected_filterid
        )
    return summaries


SKY_SAMPLE_SCHEMAS = frozenset({
    "dr24-sky-stratified-200-lightcurve-sample-v1",
    "dr24-sky-stratified-200-lightcurve-sample-v2",
    "dr24-sky-stratified-200-lightcurve-sample-v3",
    "dr24-sky-stratified-200-lightcurve-sample-v4",
    "dr24-sky-stratified-200-lightcurve-sample-v5",
    "dr24-sky-stratified-200-lightcurve-sample-v6",
})


def is_sky_sample_schema(schema_version: str) -> bool:
    """Return whether a schema describes the 200-OID sky-stratified sample."""
    return schema_version in SKY_SAMPLE_SCHEMAS


def retrieval_manifest_name(schema_version: str) -> str:
    """Return the manifest filename for the exact sample schema."""
    if is_sky_sample_schema(schema_version):
        return "dr24_sky_stratified200_retrieval_manifest.json"
    if schema_version == "dr24-stratified-90-lightcurve-sample-v1":
        return "dr24_stratified90_retrieval_manifest.json"
    raise ValueError(f"unsupported DR24 sample schema: {schema_version}")


def run(
    sample_path: Path,
    output_dir: Path,
    *,
    resume: bool = False,
) -> dict[str, Any]:
    sample, oids = load_sample(sample_path)
    object_metadata = object_metadata_by_oid(sample)
    sample_content_digest = sample_content_sha256(sample)
    sample_manifest_digest = sha256_file(sample_path)
    summaries, epochs, retrieval = retrieve_batched(
        oids,
        output_dir,
        sample_content_sha256=sample_content_digest,
        resume=resume,
    )
    summaries = enrich_payload_summaries(summaries, sample)

    epoch_frame = build_epoch_frame(epochs)
    epoch_groups = (
        {
            int(oid): group
            for oid, group in epoch_frame.groupby("objectid", sort=True)
        }
        if not epoch_frame.empty
        else {}
    )
    empty_epoch_frame = pd.DataFrame(
        columns=["hmjd", "mag", "magerr", "clrcoeff", "catflags"]
    )
    summary_by_oid = {
        int(item["objectid"]): item
        for item in summaries
    }
    qc_rows = []
    for oid in oids:
        qc_row = summarize_lightcurve_qc(
            int(oid),
            epoch_groups.get(int(oid), empty_epoch_frame),
        )
        payload_summary = summary_by_oid.get(int(oid), {})
        metadata = object_metadata.get(int(oid), {})
        qc_row.update(
            {
                "fieldid": payload_summary.get("fieldid"),
                "rcid": payload_summary.get("rcid"),
                "filterid": payload_summary.get("filterid"),
                "payload_rows": payload_summary.get("payload_rows"),
                "catalog_nepochs": payload_summary.get("catalog_nepochs"),
                "epoch_count_matches": payload_summary.get("epoch_count_matches"),
                "retrieval_status": (
                    "RETRIEVED"
                    if payload_summary
                    else "MISSING_FROM_LIGHTCURVES"
                ),
                "filtercode": metadata.get("filtercode"),
                "ngoodobsrel": metadata.get("ngoodobsrel"),
                "stratum_order": metadata.get("stratum_order"),
                "stratum_pixel": metadata.get("stratum_pixel"),
            }
        )
        qc_rows.append(qc_row)

    epoch_count_mismatch_oids = [
        int(item["objectid"])
        for item in summaries
        if not item["epoch_count_matches"]
    ]
    filtercode_filterid_mismatch_oids = [
        int(item["objectid"])
        for item in summaries
        if item["filtercode_filterid_match"] is False
    ]
    zero_epoch_oids = [
        int(item["objectid"])
        for item in summaries
        if int(item["payload_rows"]) == 0
    ]
    ngoodobsrel_exceeds_payload_oids = [
        int(item["objectid"])
        for item in summaries
        if item.get("objects_table_ngoodobsrel") is not None
        and int(item["objects_table_ngoodobsrel"]) > int(item["payload_rows"])
    ]

    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = output_dir / "dr24_lightcurve_payload_summary.json"
    epoch_path = output_dir / "dr24_lightcurve_payload_epochs.csv"
    qc_path = output_dir / "dr24_lightcurve_qc_summary.json"
    schema_version = sample.get("schema_version", "")
    sky_sample = is_sky_sample_schema(schema_version)
    manifest_name = retrieval_manifest_name(schema_version)
    manifest_path = output_dir / manifest_name

    summary_path.write_text(
        json.dumps(summaries, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    epoch_frame.to_csv(epoch_path, index=False, lineterminator="\n")
    qc_payload = {
        "schema_version": "dr24-lightcurve-qc-diagnostic-v1",
        "sample_id": sample["sample_id"],
        "diagnostic_only": True,
        "row_filtering_performed": False,
        "objects_requested": len(oids),
        "objects_returned": len(summaries),
        "objects_with_qc_summary": len(qc_rows),
        "missing_oids": retrieval["missing_oids"],
        "epoch_rows": len(epoch_frame),
        "retrieval_batch_count": retrieval["batch_count"],
        "retrieval_batch_size": retrieval["batch_size"],
        "retrieval_failed_batches": retrieval["failed_batches"],
        "epoch_count_mismatch_oids": epoch_count_mismatch_oids,
        "filtercode_filterid_mismatch_oids": filtercode_filterid_mismatch_oids,
        "zero_epoch_oids": zero_epoch_oids,
        "ngoodobsrel_exceeds_payload_oids": ngoodobsrel_exceeds_payload_oids,
        "per_oid": qc_rows,
        "limitations": [
            "Positional DR24 OID candidates are not confirmed physical-source identities.",
            "Multiple OIDs may represent one astrophysical source across field, quadrant or filter.",
            "No proper-motion propagation or Gaia epoch-aware association is performed by this probe.",
            "catflags < 32768 is a diagnostic flag policy, not a universal scientific acceptance rule.",
            "magerr positive/zero/negative counts are diagnostics; no production eligibility decision is made.",
            "No training, calibration, abstention, anomaly detection or independent evaluation is performed.",
        ],
    }
    qc_path.write_text(
        json.dumps(qc_payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )

    manifest = {
        "schema_version": (
            "dr24-sky-stratified200-retrieval-manifest-v1"
            if sky_sample else "dr24-stratified90-retrieval-manifest-v1"
        ),
        "sample": sample,
        "sample_content_sha256": sample_content_digest,
        "sample_manifest_sha256": sample_manifest_digest,
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "code_revision": retrieval["code_revision"],
        "source": retrieval["source"],
        "catalog_uri": retrieval["catalog_uri"],
        "index_column": retrieval["index_column"],
        "index_columns": retrieval["index_columns"],
        "catalog_schema": retrieval["catalog_schema"],
        "requested_oids": oids,
        "returned_oids": retrieval["returned_oids"],
        "missing_oids": retrieval["missing_oids"],
        "summary_count": len(summaries),
        "epoch_row_count": len(epochs),
        "qc_summary_count": len(qc_rows),
        "batch_size": retrieval["batch_size"],
        "batch_count": retrieval["batch_count"],
        "batch_statuses": retrieval["batch_statuses"],
        "failed_batches": retrieval["failed_batches"],
        "failure_history": retrieval["failure_history"],
        "failure_history_sha256": retrieval["failure_history_sha256"],
        "catalog_query_count": retrieval["catalog_query_count"],
        "catalog_query_attempts": retrieval["catalog_query_attempts"],
        "catalog_compute_seconds": retrieval["catalog_compute_seconds"],
        "resumed_batch_count": retrieval["resumed_batch_count"],
        "checkpoint_manifest": retrieval["checkpoint_manifest"],
        "source_snapshot_consistency": retrieval["source_snapshot_consistency"],
        "retrieval_method": retrieval["retrieval_method"],
        "epoch_count_mismatch_oids": epoch_count_mismatch_oids,
        "filtercode_filterid_mismatch_oids": filtercode_filterid_mismatch_oids,
        "zero_epoch_oids": zero_epoch_oids,
        "ngoodobsrel_exceeds_payload_oids": ngoodobsrel_exceeds_payload_oids,
        "runtime": retrieval["runtime"],
        "outputs": {
            "summary": {"path": summary_path.name, "sha256": sha256_file(summary_path)},
            "epochs": {"path": epoch_path.name, "sha256": sha256_file(epoch_path), "rows": len(epoch_frame)},
            "qc": {"path": qc_path.name, "sha256": sha256_file(qc_path)},
            "retrieval_run": {
                "path": "dr24_retrieval_run.json",
                "sha256": sha256_file(output_dir / "dr24_retrieval_run.json"),
            },
            "retrieval_progress": {
                "path": "dr24_retrieval_progress.json",
                "sha256": sha256_file(output_dir / "dr24_retrieval_progress.json"),
            },
            "retrieval_failure_history": {
                "path": retrieval["failure_history_path"],
                "sha256": retrieval["failure_history_sha256"],
                "events": len(retrieval["failure_history"]),
            },
            "retrieval_checkpoints": [
                {
                    "path": f"retrieval_batches/batch_{int(index):03d}.json",
                    "sha256": details["checkpoint_sha256"],
                }
                for index, details in sorted(
                    retrieval["checkpoint_manifest"].items(),
                    key=lambda item: int(item[0]),
                )
            ],
        },
        "scientific_status": (
            (
                "COMPLETE_ACCOUNTED_WITH_MISSING_NOT_COHORT_APPROVAL"
                if retrieval["missing_oids"]
                else "COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL"
            )
            if (
                not retrieval["failed_batches"]
                and not epoch_count_mismatch_oids
                and not filtercode_filterid_mismatch_oids
                and not zero_epoch_oids
                and not ngoodobsrel_exceeds_payload_oids
                and set(retrieval["returned_oids"]).isdisjoint(
                    retrieval["missing_oids"]
                )
                and set(retrieval["returned_oids"]) | set(retrieval["missing_oids"])
                == set(oids)
            )
            else "PARTIAL_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL"
        ),
    }
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    if (
        retrieval["failed_batches"]
        or epoch_count_mismatch_oids
        or filtercode_filterid_mismatch_oids
        or zero_epoch_oids
        or ngoodobsrel_exceeds_payload_oids
        or not set(retrieval["returned_oids"]).isdisjoint(
            retrieval["missing_oids"]
        )
        or set(retrieval["returned_oids"]) | set(retrieval["missing_oids"])
        != set(oids)
    ):
        raise RuntimeError(
            "DR24 retrieval failed an accounting check; partial evidence was written."
        )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume only from hash-verified checkpoints for the same sample and code revision.",
    )
    args = parser.parse_args()
    manifest = run(args.sample, args.output_dir, resume=args.resume)
    print(
        "requested={requested} returned={returned} missing={missing} epochs={epochs}".format(
            requested=len(manifest["requested_oids"]),
            returned=manifest["summary_count"],
            missing=len(manifest["missing_oids"]),
            epochs=manifest["epoch_row_count"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
