from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import requests

BASE_URL = "https://ztfcosmo.in2p3.fr/download"
METADATA_URL = f"{BASE_URL}/tables__snia_data.csv"
SAMPLE_SIZE = 100
RANDOM_STATE = 42


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def native(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): native(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [native(item) for item in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return None if not np.isfinite(value) else float(value)
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def fetch_bytes(url: str, attempts: int = 4) -> bytes:
    last_error = None
    for attempt in range(attempts):
        try:
            response = requests.get(
                url,
                timeout=(20, 120),
                headers={"User-Agent": "ZTF-Classifier-PhaseAlpha-Research/1.0"},
            )
            response.raise_for_status()
            return response.content
        except requests.RequestException as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(2**attempt)
    raise RuntimeError(
        f"Download failed after {attempts} attempts: {url}: {last_error}"
    )


def parse_header(raw: bytes) -> dict[str, Any]:
    header = raw[:12000].decode("utf-8", errors="replace")
    result: dict[str, Any] = {}
    for key in ("phot_source", "mjd_max_init", "sn_range", "n_detect"):
        match = re.search(
            rf"^#\s*{re.escape(key)}:\s*(.*?)\s*$", header, flags=re.MULTILINE
        )
        if match:
            result[key] = match.group(1)
            if key == "mjd_max_init":
                numeric = re.match(
                    r"^([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)", match.group(1)
                )
                result["mjd_max_init_numeric"] = (
                    float(numeric.group(1)) if numeric else None
                )
    return result


def summarize_lightcurve(name: str, meta: dict[str, Any]) -> dict[str, Any]:
    url = f"{BASE_URL}/lightcurves__{name}_lc.csv"
    raw = fetch_bytes(url)
    frame = pd.read_csv(io.BytesIO(raw), sep=r"\s+", comment="#")
    required = {
        "mjd",
        "filter",
        "flux",
        "flux_err",
        "ZP",
        "flag",
        "mag",
        "mag_err",
        "field_id",
        "rcid",
        "flux_offset",
        "offset_unc",
        "err_scale",
        "in_baseline",
    }
    missing_columns = sorted(required - set(frame.columns))
    if missing_columns:
        raise ValueError(f"{name}: missing columns {missing_columns}")

    numeric = {}
    for column in (
        "mjd",
        "flux",
        "flux_err",
        "mag",
        "mag_err",
        "flux_offset",
        "offset_unc",
        "err_scale",
    ):
        numeric[column] = pd.to_numeric(frame[column], errors="coerce")

    finite_mjd = numeric["mjd"].replace([np.inf, -np.inf], np.nan).dropna()
    finite_mag = numeric["mag"].replace([np.inf, -np.inf], np.nan).dropna()
    magerr = numeric["mag_err"].replace([np.inf, -np.inf], np.nan)
    fluxerr = numeric["flux_err"].replace([np.inf, -np.inf], np.nan)
    valid_mag = finite_mag.lt(90) & magerr.gt(0) & np.isfinite(magerr)

    filters = Counter(frame["filter"].astype(str))
    flags = Counter(frame["flag"].astype(str))
    baseline = Counter(frame["in_baseline"].astype(str))
    fields = Counter(frame["field_id"].astype(str))
    quadrants = Counter(frame["rcid"].astype(str))

    t0 = pd.to_numeric(pd.Series([meta.get("t0")]), errors="coerce").iloc[0]
    time_delta = None
    header = parse_header(raw)
    peak_init = header.get("mjd_max_init_numeric")
    if peak_init is not None and pd.notna(t0):
        time_delta = float(peak_init) - float(t0)

    return {
        "ztfname": name,
        "status": "DOWNLOADED",
        "bytes": len(raw),
        "sha256": sha256(raw),
        "rows": len(frame),
        "columns": list(frame.columns),
        "header": header,
        "filters": dict(filters),
        "flag_counts": dict(flags),
        "in_baseline_counts": dict(baseline),
        "field_count": len(fields),
        "rcid_count": len(quadrants),
        "mjd_min": float(finite_mjd.min()) if len(finite_mjd) else None,
        "mjd_max": float(finite_mjd.max()) if len(finite_mjd) else None,
        "finite_mag_rows": int(np.isfinite(numeric["mag"]).sum()),
        "mag_sentinel_99_rows": int(numeric["mag"].eq(99).sum()),
        "magerr_nonpositive_rows": int(magerr.le(0).sum()),
        "fluxerr_nonpositive_rows": int(fluxerr.le(0).sum()),
        "candidate_valid_mag_rows": int(valid_mag.sum()),
        "candidate_valid_mag_rows_definition": (
            "Finite magnitude < 90 with finite positive magnitude error; "
            "does not apply photometric flag, baseline, flux-error, or release-level "
            "fitquality/lccoverage filters."
        ),
        "candidate_valid_mag_rows_are_quality_filtered": False,
        "t0_metadata_mjd": float(t0) if pd.notna(t0) else None,
        "header_mjd_max_init_minus_t0_days": time_delta,
        "metadata_sn_type": meta.get("sn_type"),
        "metadata_sub_type": meta.get("sub_type"),
        "metadata_lccoverage_flag": meta.get("lccoverage_flag"),
        "metadata_fitquality_flag": meta.get("fitquality_flag"),
    }


def main() -> None:
    out_dir = Path(
        os.environ.get("SNIA_OUTPUT_DIR", "reports/phase_alpha/ztf_snia_dr2_audit")
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    retrieved_at = datetime.now(UTC).isoformat()
    report: dict[str, Any] = {
        "schema_version": "1.0",
        "benchmark_id": "ztf_snia_dr2_source_audit_20261204",
        "status": "SOURCE_UNAVAILABLE",
        "retrieved_at": retrieved_at,
        "source": "ZTF SN Ia DR2 public release via ztfcosmo remote file access",
        "metadata_url": METADATA_URL,
        "lightcurve_url_pattern": f"{BASE_URL}/lightcurves__{{ztfname}}_lc.csv",
        "sample_size_requested": SAMPLE_SIZE,
        "random_state": RANDOM_STATE,
        "rights_status": (
            "Public access confirmed. A separate licence for the underlying DR2 "
            "light-curve files was not verified. Commercial ML reuse is pending "
            "clarification from the release team."
        ),
    }
    try:
        metadata_raw = fetch_bytes(METADATA_URL)
        metadata = pd.read_csv(io.BytesIO(metadata_raw))
        if "ztfname" not in metadata.columns:
            raise ValueError("Metadata table has no ztfname column.")
        if metadata["ztfname"].isna().any():
            raise ValueError("Metadata table contains missing ztfname values.")
        if metadata["ztfname"].duplicated().any():
            raise ValueError("Metadata table contains duplicate ztfname values.")

        sample = metadata.sample(
            n=min(SAMPLE_SIZE, len(metadata)),
            random_state=RANDOM_STATE,
        ).sort_values("ztfname")
        sample_ids = sample["ztfname"].astype(str).tolist()
        sample_hash = sha256(("\n".join(sample_ids) + "\n").encode("utf-8"))

        class_counts = (
            metadata["sn_type"].fillna("<missing>").astype(str).value_counts().to_dict()
        )
        subtype_counts = (
            metadata["sub_type"]
            .fillna("<missing>")
            .astype(str)
            .value_counts()
            .to_dict()
        )
        coverage_counts = (
            metadata["lccoverage_flag"]
            .fillna("<missing>")
            .astype(str)
            .value_counts()
            .to_dict()
        )
        fit_counts = (
            metadata["fitquality_flag"]
            .fillna("<missing>")
            .astype(str)
            .value_counts()
            .to_dict()
        )

        report.update(
            {
                "metadata": {
                    "bytes": len(metadata_raw),
                    "sha256": sha256(metadata_raw),
                    "rows": len(metadata),
                    "unique_ztfname": int(metadata["ztfname"].nunique()),
                    "columns": list(metadata.columns),
                    "sn_type_counts": class_counts,
                    "sub_type_counts": subtype_counts,
                    "lccoverage_flag_counts": coverage_counts,
                    "fitquality_flag_counts": fit_counts,
                    "redshift_min": float(
                        pd.to_numeric(metadata["redshift"], errors="coerce").min()
                    ),
                    "redshift_median": float(
                        pd.to_numeric(metadata["redshift"], errors="coerce").median()
                    ),
                    "redshift_max": float(
                        pd.to_numeric(metadata["redshift"], errors="coerce").max()
                    ),
                    "t0_missing_rows": int(
                        pd.to_numeric(metadata["t0"], errors="coerce").isna().sum()
                    ),
                    "lightcurve_count_reported_by_release": 3591,
                    "target_count_reported_by_release": 3628,
                },
                "sample": {
                    "size": len(sample_ids),
                    "ztfname_sha256": sample_hash,
                    "ztfname": sample_ids,
                },
            }
        )

        results = []
        failures = []
        with ThreadPoolExecutor(max_workers=6) as pool:
            future_map = {
                pool.submit(
                    summarize_lightcurve,
                    str(row["ztfname"]),
                    row.to_dict(),
                ): str(row["ztfname"])
                for _, row in sample.iterrows()
            }
            for future in as_completed(future_map):
                name = future_map[future]
                try:
                    results.append(future.result())
                except (
                    RuntimeError,
                    ValueError,
                    OSError,
                    requests.RequestException,
                    pd.errors.ParserError,
                    pd.errors.EmptyDataError,
                ) as exc:
                    failures.append(
                        {
                            "ztfname": name,
                            "error": f"{type(exc).__name__}: {exc}",
                        }
                    )
        results.sort(key=lambda row: row["ztfname"])
        failures.sort(key=lambda row: row["ztfname"])
        report["lightcurve_sample"] = {
            "downloaded": len(results),
            "failed": len(failures),
            "failures": failures,
            "objects": results,
        }
        report["status"] = "ACQUIRED" if not failures else "PARTIAL"
        report["limitations"] = [
            "This is a deterministic 100-object source audit, not a training run.",
            "The release contains 3,628 spectroscopically confirmed targets but 3,591 released light curves; 37 normal nearby SNe Ia are withheld from the light-curve release.",
            "The DR2 photometry has a documented sensor-related non-linearity in some CCDs. The release is not yet calibrated for cosmological-parameter inference.",
            "Preserve source-native MJD, filter, field_id, rcid, flag, flux, flux_err and baseline-correction fields.",
            "Do not use SALT2 fit parameters as model input features. They are derived from the same light curves.",
            "The sample is not a representative test set. Use the complete released cohort or a pre-registered split for formal evaluation.",
        ]
    except (
        RuntimeError,
        ValueError,
        KeyError,
        TypeError,
        OSError,
        requests.RequestException,
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
    ) as exc:
        report["status"] = "SOURCE_UNAVAILABLE"
        report["error"] = f"{type(exc).__name__}: {exc}"

    (out_dir / "manifest.json").write_text(
        json.dumps(native(report), indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        stream.write(f"source_status={report['status']}\n")
    print(
        json.dumps(
            {
                "status": report["status"],
                "metadata_rows": report.get("metadata", {}).get("rows"),
                "sample_downloaded": report.get("lightcurve_sample", {}).get(
                    "downloaded"
                ),
                "sample_failed": report.get("lightcurve_sample", {}).get("failed"),
                "error": report.get("error"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
