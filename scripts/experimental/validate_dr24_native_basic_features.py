from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BAND_BY_FILTER = {1: "g", 2: "r"}
BASIC_FEATURE_MAP = {
    "n_obs": "n_obs",
    "baseline_days": "baseline_hmjd_days",
    "mean_mag": "mean_native_mag",
    "median_mag": "median_native_mag",
    "weighted_mean_mag": "weighted_mean_native_mag",
    "std_mag": "std_native_mag",
    "mad_mag": "mad_native_mag",
    "min_mag": "min_native_mag",
    "max_mag": "max_native_mag",
    "amplitude_mag": "amplitude_native_mag",
    "p05_mag": "p05_native_mag",
    "p25_mag": "p25_native_mag",
    "p75_mag": "p75_native_mag",
    "p95_mag": "p95_native_mag",
    "iqr_mag": "iqr_native_mag",
    "p95_p05_mag": "p95_p05_native_mag",
    "mean_magerr": "mean_magerr",
    "median_magerr": "median_magerr",
    "rms_mag": "rms_native_mag",
    "reduced_chi2_like": "reduced_chi2_like",
    "median_abs_norm_resid": "median_abs_norm_resid",
}
BASIC_OUTPUT_NAMES = tuple(BASIC_FEATURE_MAP.values()) + (
    "median_sampling_interval_days",
)
POLICIES = {"strict_clean", "likely_usable"}


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def recompute_basic_features(selected: pd.DataFrame) -> dict[str, float]:
    """Independently recompute basic statistics from already eligible raw epochs."""
    required = {"hmjd", "mag", "magerr"}
    missing = required - set(selected.columns)
    if missing:
        raise ValueError(f"Raw epochs are missing columns: {sorted(missing)}")
    if selected.empty:
        raise ValueError("At least one selected observation is required.")

    times = pd.to_numeric(selected["hmjd"], errors="coerce").to_numpy(float)
    magnitudes = pd.to_numeric(selected["mag"], errors="coerce").to_numpy(float)
    errors = pd.to_numeric(selected["magerr"], errors="coerce").to_numpy(float)
    valid = (
        np.isfinite(times)
        & np.isfinite(magnitudes)
        & np.isfinite(errors)
        & (errors > 0)
    )
    if not bool(np.all(valid)):
        raise ValueError("Input to the reference calculation contains invalid epochs.")

    median = float(np.median(magnitudes))
    weights = 1.0 / np.square(errors)
    weighted_mean = float(np.sum(weights * magnitudes) / np.sum(weights))
    residuals = magnitudes - weighted_mean
    q05, q25, q75, q95 = np.percentile(magnitudes, [5, 25, 75, 95])
    unique_times = np.sort(np.unique(times))
    intervals = np.diff(unique_times)
    median_interval = float(np.median(intervals)) if len(intervals) else float("nan")

    return {
        "n_obs": float(len(magnitudes)),
        "baseline_hmjd_days": float(np.max(times) - np.min(times)),
        "mean_native_mag": float(np.mean(magnitudes)),
        "median_native_mag": median,
        "weighted_mean_native_mag": weighted_mean,
        "std_native_mag": float(np.std(magnitudes, ddof=1)),
        "mad_native_mag": float(np.median(np.abs(magnitudes - median))),
        "min_native_mag": float(np.min(magnitudes)),
        "max_native_mag": float(np.max(magnitudes)),
        "amplitude_native_mag": float(np.max(magnitudes) - np.min(magnitudes)),
        "p05_native_mag": float(q05),
        "p25_native_mag": float(q25),
        "p75_native_mag": float(q75),
        "p95_native_mag": float(q95),
        "iqr_native_mag": float(q75 - q25),
        "p95_p05_native_mag": float(q95 - q05),
        "mean_magerr": float(np.mean(errors)),
        "median_magerr": float(np.median(errors)),
        "rms_native_mag": float(np.sqrt(np.mean(np.square(residuals)))),
        "reduced_chi2_like": float(np.sum(np.square(residuals / errors)) / len(errors)),
        "median_abs_norm_resid": float(np.median(np.abs(residuals / errors))),
        "median_sampling_interval_days": median_interval,
    }


def select_epochs(raw: pd.DataFrame, policy: str) -> pd.DataFrame:
    if policy not in POLICIES:
        raise ValueError(f"Unsupported quality policy: {policy}")
    flags = pd.to_numeric(raw["catflags"], errors="coerce")
    flags_valid = (
        flags.notna()
        & np.isfinite(flags)
        & (flags >= 0)
        & (np.floor(flags) == flags)
    )
    if policy == "strict_clean":
        quality_valid = flags_valid & (flags == 0)
    else:
        quality_valid = flags_valid & (flags < 32768)

    hmjd = pd.to_numeric(raw["hmjd"], errors="coerce")
    mag = pd.to_numeric(raw["mag"], errors="coerce")
    magerr = pd.to_numeric(raw["magerr"], errors="coerce")
    photometry_valid = (
        np.isfinite(hmjd)
        & np.isfinite(mag)
        & np.isfinite(magerr)
        & (magerr > 0)
    )
    return raw.loc[quality_valid & photometry_valid].copy()


def audit(
    lightcurve_archive: Path,
    feature_dir: Path,
    output_path: Path,
) -> dict[str, Any]:
    archive_sha = sha256_file(lightcurve_archive)
    feature_path = feature_dir / "dr24_native_features.csv"
    manifest_path = feature_dir / "dr24_native_feature_evaluation_manifest.json"
    if not feature_path.is_file() or not manifest_path.is_file():
        raise FileNotFoundError("Feature output or feature manifest is missing.")
    features_sha = sha256_file(feature_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    with zipfile.ZipFile(lightcurve_archive) as archive:
        epochs_bytes = archive.read("dr24_lightcurve_payload_epochs.csv")
        retrieval_manifest = json.loads(
            archive.read("dr24_stratified90_retrieval_manifest.json")
        )
    epochs_sha = sha256_bytes(epochs_bytes)
    expected_epochs_sha = manifest.get("epochs_csv_sha256")
    if epochs_sha != expected_epochs_sha:
        raise ValueError("Raw epoch CSV SHA-256 does not match the feature manifest.")

    if manifest.get("status") != "COMPLETE_BOUNDED_EXPERIMENTAL_FEATURE_EXTRACTION":
        raise ValueError("Feature manifest does not declare a completed bounded extraction.")
    if manifest.get("object_count") != 129 or manifest.get("feature_run_count") != 258:
        raise ValueError("Feature manifest object/run counts do not match the pinned pilot.")
    if manifest.get("feature_count") != 56:
        raise ValueError("Unexpected DR24 feature count.")
    if manifest.get("classification_status") != "NOT_EVALUATED":
        raise ValueError("Classification status must remain NOT_EVALUATED.")
    if manifest.get("grouping_applied") is not False:
        raise ValueError("This feature pilot must not claim source grouping.")
    if manifest.get("physical_identity_confirmed") is not False:
        raise ValueError("This feature pilot must not claim physical identity confirmation.")
    requested = set(map(int, retrieval_manifest.get("requested_oids", [])))
    returned = set(map(int, retrieval_manifest.get("returned_oids", [])))
    if len(requested) != 129 or returned != requested:
        raise ValueError("Pinned retrieval request/return OID sets do not match.")
    if retrieval_manifest.get("missing_oids") or retrieval_manifest.get("failed_batches"):
        raise ValueError("Pinned retrieval manifest contains missing OIDs or failed batches.")
    if retrieval_manifest.get("epoch_row_count") != 52347:
        raise ValueError("Pinned retrieval epoch row count does not match 52,347.")

    features = pd.read_csv(feature_path)
    epochs = pd.read_csv(pd.io.common.BytesIO(epochs_bytes))
    if len(features) != 258 or features["objectid"].nunique() != 129:
        raise ValueError("Feature output must contain two policy rows for 129 OIDs.")
    if set(features["quality_policy"].astype(str)) != POLICIES:
        raise ValueError("Feature output must contain both declared QC policies.")
    if features.duplicated(["objectid", "quality_policy"]).any():
        raise ValueError("Feature output contains duplicate OID/policy rows.")
    if len(epochs) != 52347:
        raise ValueError("Raw epoch CSV has an unexpected number of rows.")

    feature_schema = manifest.get("feature_schema_version")
    if feature_schema != "ztf-dr24-native-feature-v1":
        raise ValueError(f"Unexpected feature schema: {feature_schema}")

    checked = 0
    ineligible = 0
    mismatches: list[dict[str, Any]] = []
    max_abs_error: dict[str, float] = {name: 0.0 for name in BASIC_OUTPUT_NAMES}
    finite_counts: dict[str, int] = {name: 0 for name in BASIC_OUTPUT_NAMES}
    rows_by_oid_policy = {
        (int(row.objectid), str(row.quality_policy)): row
        for row in features.itertuples(index=False)
    }

    for (objectid, policy), feature_row in rows_by_oid_policy.items():
        filterid_values = epochs.loc[epochs["objectid"] == objectid, "filterid"].dropna().unique()
        if len(filterid_values) != 1:
            raise ValueError(f"OID {objectid} has {len(filterid_values)} filter IDs in raw epochs.")
        filterid = int(filterid_values[0])
        if filterid not in BAND_BY_FILTER:
            raise ValueError(f"Unsupported DR24 filterid {filterid} for OID {objectid}.")
        band = BAND_BY_FILTER[filterid]
        if str(feature_row.band) != band or int(feature_row.filterid) != filterid:
            raise ValueError(f"Feature band metadata is inconsistent for OID {objectid}.")
        raw = epochs.loc[
            (epochs["objectid"] == objectid) & (epochs["filterid"] == filterid)
        ].copy()
        selected = select_epochs(raw, policy)
        reported_count = int(feature_row.selected_epoch_count)
        if len(selected) != reported_count:
            raise ValueError(
                f"Selected epoch count mismatch for OID {objectid}, policy {policy}: "
                f"{len(selected)} != {reported_count}."
            )

        prefix = f"{band}_"
        other_prefix = "r_" if band == "g" else "g_"
        if len(selected) < 10:
            ineligible += 1
            for name in BASIC_OUTPUT_NAMES:
                value = getattr(feature_row, prefix + name)
                if not pd.isna(value):
                    mismatches.append(
                        {
                            "objectid": objectid,
                            "policy": policy,
                            "feature": prefix + name,
                            "expected": None,
                            "observed": float(value),
                            "reason": "feature should be NaN below minimum basic-observation count",
                        }
                    )
            continue

        expected = recompute_basic_features(selected)
        for short_name, output_name in BASIC_FEATURE_MAP.items():
            name = prefix + output_name
            observed = getattr(feature_row, name)
            reference = expected[output_name]
            finite_counts[output_name] += 1
            checked += 1
            if not np.isfinite(observed) or not np.isclose(
                float(observed), reference, rtol=2e-10, atol=2e-12
            ):
                mismatches.append(
                    {
                        "objectid": objectid,
                        "policy": policy,
                        "feature": name,
                        "expected": reference,
                        "observed": None if pd.isna(observed) else float(observed),
                        "reason": "independent NumPy reference mismatch",
                    }
                )
            else:
                max_abs_error[output_name] = max(
                    max_abs_error[output_name], abs(float(observed) - reference)
                )

        interval_name = prefix + "median_sampling_interval_days"
        observed_interval = getattr(feature_row, interval_name)
        reference_interval = expected["median_sampling_interval_days"]
        if np.isfinite(reference_interval):
            finite_counts["median_sampling_interval_days"] += 1
            checked += 1
            if not np.isfinite(observed_interval) or not np.isclose(
                float(observed_interval), reference_interval, rtol=2e-10, atol=2e-12
            ):
                mismatches.append(
                    {
                        "objectid": objectid,
                        "policy": policy,
                        "feature": interval_name,
                        "expected": reference_interval,
                        "observed": None if pd.isna(observed_interval) else float(observed_interval),
                        "reason": "independent NumPy reference mismatch",
                    }
                )
            else:
                max_abs_error["median_sampling_interval_days"] = max(
                    max_abs_error["median_sampling_interval_days"],
                    abs(float(observed_interval) - reference_interval),
                )

        for name in [c for c in features.columns if c.startswith(other_prefix)]:
            if not pd.isna(getattr(feature_row, name)):
                mismatches.append(
                    {
                        "objectid": objectid,
                        "policy": policy,
                        "feature": name,
                        "expected": None,
                        "observed": float(getattr(feature_row, name)),
                        "reason": "opposite-filter features must remain missing for this single-filter OID",
                    }
                )

    expected_feature_sha = manifest.get("outputs", {}).get(
        "dr24_native_features.csv", {}
    ).get("sha256")
    if expected_feature_sha != features_sha:
        raise ValueError("Feature CSV SHA-256 does not match the feature manifest.")

    result = {
        "schema_version": "dr24-native-basic-feature-independent-audit-v1",
        "status": "PASS" if not mismatches else "FAIL",
        "scope": "basic photometric and sampling-interval features only",
        "method": "Independent NumPy reference formulas; no project feature backend imported.",
        "inputs": {
            "lightcurve_archive_sha256": archive_sha,
            "raw_epoch_csv_sha256": epochs_sha,
            "feature_csv_sha256": features_sha,
        },
        "source_evidence": {
            "requested_oids": len(requested),
            "returned_oids": len(returned),
            "raw_epoch_rows": len(epochs),
            "feature_rows": len(features),
            "object_count": int(features["objectid"].nunique()),
            "policy_count": int(features["quality_policy"].nunique()),
            "source_count": int(manifest.get("source_count", 0)),
        },
        "checks": {
            "feature_values_compared": checked,
            "ineligible_basic_feature_rows": ineligible,
            "mismatch_count": len(mismatches),
            "tolerance": {"rtol": 2e-10, "atol": 2e-12},
            "max_absolute_error_by_feature": max_abs_error,
            "finite_recomputed_values_by_feature": finite_counts,
        },
        "limitations": [
            "This audit does not independently validate Lomb-Scargle periodicity values.",
            "This audit does not approve either QC policy for scientific production use.",
            "This sample is a bounded, source-selected 9-class diagnostic set with 41 catalogue source IDs.",
            "Grouping and physical-source identity are not established.",
            "This audit does not validate the 56-slot schema for classification or model performance.",
        ],
        "mismatches": mismatches[:100],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lightcurve-archive", type=Path, required=True)
    parser.add_argument("--feature-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.lightcurve_archive, args.feature_dir, args.output)
    print(
        "status={status} compared={compared} mismatches={mismatches}".format(
            status=result["status"],
            compared=result["checks"]["feature_values_compared"],
            mismatches=result["checks"]["mismatch_count"],
        )
    )
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
