"""Acquire and QC a pinned stratified sample of ZTF DR24 light curves.

This is a bounded scientific diagnostic. It preserves per-OID identity and raw
photometry fields. It does not infer physical-source identity or approve a
training cohort.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

try:
    from scripts.probe_ztf_dr24_lightcurve_payload import probe
except ModuleNotFoundError:
    from probe_ztf_dr24_lightcurve_payload import probe


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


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
    if payload.get("schema_version") != "dr24-stratified-90-lightcurve-sample-v1":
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


def run(sample_path: Path, output_dir: Path) -> dict[str, Any]:
    sample, oids = load_sample(sample_path)
    summaries, epochs, retrieval = probe(oids)
    epoch_frame = pd.DataFrame(epochs)
    qc_rows = [
        summarize_lightcurve_qc(int(oid), group)
        for oid, group in epoch_frame.groupby("objectid", sort=True)
    ] if not epoch_frame.empty else []

    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = output_dir / "dr24_lightcurve_payload_summary.json"
    epoch_path = output_dir / "dr24_lightcurve_payload_epochs.csv"
    qc_path = output_dir / "dr24_lightcurve_qc_summary.json"
    manifest_path = output_dir / "dr24_stratified90_retrieval_manifest.json"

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
        "schema_version": "dr24-stratified90-retrieval-manifest-v1",
        "sample": sample,
        "sample_manifest_sha256": sha256_file(sample_path),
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
        "runtime": retrieval["runtime"],
        "outputs": {
            "summary": {"path": summary_path.name, "sha256": sha256_file(summary_path)},
            "epochs": {"path": epoch_path.name, "sha256": sha256_file(epoch_path), "rows": len(epoch_frame)},
            "qc": {"path": qc_path.name, "sha256": sha256_file(qc_path)},
        },
        "scientific_status": "BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL",
    }
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    manifest = run(args.sample, args.output_dir)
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
