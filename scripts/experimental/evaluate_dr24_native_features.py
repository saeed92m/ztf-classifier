from __future__ import annotations

import argparse
import hashlib
import json
import math
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ztf_classifier.features.dr24_native import (
    DR24_FILTERS,
    DR24_FEATURE_SCHEMA_VERSION,
    DR24NativeFeatureBackend,
    build_dr24_feature_parameters,
)

EXPECTED_LIGHTCURVE_ARCHIVE_SHA256 = (
    "3da31936abe7170c442d4845a83377ad70d14e92e730825f94ff6e1f74d027f6"
)
EXPECTED_SOURCE_ARCHIVE_SHA256 = (
    "72a3c88c325bd81a46ef9890434ee696ba32a9d4da0f13c6f84cba47c6f26f7a"
)
EXPECTED_CANDIDATE_CSV_SHA256 = (
    "586fd71159409b95275446673ae8cf8f21addfdf1f89fe69d12aa1ebdb4309f1"
)
EXPECTED_EPOCHS_CSV_SHA256 = (
    "922033b22542c5831c1c514a7b687fee0df86373ae81db1fd78896e153d2e80d"
)


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json_sha256(payload: dict[str, Any]) -> str:
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return sha256_bytes(encoded)


def load_inputs(lightcurve_archive: Path, source_archive: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    lightcurve_hash = sha256_file(lightcurve_archive)
    source_hash = sha256_file(source_archive)
    if lightcurve_hash != EXPECTED_LIGHTCURVE_ARCHIVE_SHA256:
        raise ValueError(f"Lightcurve archive checksum mismatch: {lightcurve_hash}")
    if source_hash != EXPECTED_SOURCE_ARCHIVE_SHA256:
        raise ValueError(f"Source archive checksum mismatch: {source_hash}")

    with zipfile.ZipFile(lightcurve_archive) as archive:
        epochs_bytes = archive.read("dr24_lightcurve_payload_epochs.csv")
        retrieval_manifest = json.loads(
            archive.read("dr24_stratified90_retrieval_manifest.json")
        )
    if sha256_bytes(epochs_bytes) != EXPECTED_EPOCHS_CSV_SHA256:
        raise ValueError("Epoch CSV checksum mismatch.")

    with zipfile.ZipFile(source_archive) as archive:
        candidate_bytes = archive.read(
            "stratified/wks02_leaves_dr24_oid_candidates.csv"
        )
    if sha256_bytes(candidate_bytes) == EXPECTED_CANDIDATE_CSV_SHA256:
        candidate_csv_hash = EXPECTED_CANDIDATE_CSV_SHA256
    else:
        raise ValueError("Candidate CSV checksum mismatch.")

    from io import BytesIO

    epochs = pd.read_csv(BytesIO(epochs_bytes))
    candidates = pd.read_csv(BytesIO(candidate_bytes))
    return epochs, candidates, {
        "lightcurve_archive_sha256": lightcurve_hash,
        "source_archive_sha256": source_hash,
        "epochs_csv_sha256": sha256_bytes(epochs_bytes),
        "candidate_csv_sha256": candidate_csv_hash,
        "retrieval_manifest": retrieval_manifest,
    }


def validate_retrieval_manifest(
    retrieval_manifest: dict[str, Any],
    expected_oid_count: int = 129,
    expected_epoch_count: int = 52347,
) -> None:
    requested_oids = retrieval_manifest.get("requested_oids")
    returned_oids = retrieval_manifest.get("returned_oids")
    if not isinstance(requested_oids, list) or len(requested_oids) != expected_oid_count:
        raise ValueError(
            f"Retrieval manifest must list {expected_oid_count} requested OIDs."
        )
    if not isinstance(returned_oids, list) or len(returned_oids) != expected_oid_count:
        raise ValueError(
            f"Retrieval manifest must list {expected_oid_count} returned OIDs."
        )
    try:
        requested_set = {int(oid) for oid in requested_oids}
        returned_set = {int(oid) for oid in returned_oids}
    except (TypeError, ValueError) as exc:
        raise ValueError("Retrieval manifest OIDs must be integer identifiers.") from exc
    if len(requested_set) != expected_oid_count or len(returned_set) != expected_oid_count:
        raise ValueError("Retrieval manifest contains duplicate OIDs.")
    if requested_set != returned_set:
        raise ValueError("Requested and returned OID sets do not match.")
    if retrieval_manifest.get("missing_oids"):
        raise ValueError("Retrieval manifest reports missing OIDs.")
    if retrieval_manifest.get("failed_batches"):
        raise ValueError("Retrieval manifest reports failed batches.")
    if retrieval_manifest.get("summary_count") != expected_oid_count:
        raise ValueError("Retrieval manifest summary_count does not match the OID count.")
    if retrieval_manifest.get("qc_summary_count") != expected_oid_count:
        raise ValueError("Retrieval manifest qc_summary_count does not match the OID count.")
    if retrieval_manifest.get("epoch_row_count") != expected_epoch_count:
        raise ValueError(
            f"Retrieval manifest must report {expected_epoch_count} epoch rows."
        )


def source_mapping(candidates: pd.DataFrame, object_ids: set[int]) -> dict[int, dict[str, Any]]:
    required = {"dr24_oid", "source_id", "source_class", "filtercode"}
    missing = required - set(candidates.columns)
    if missing:
        raise ValueError(f"Candidate table missing columns: {sorted(missing)}")
    subset = candidates.loc[candidates["dr24_oid"].isin(object_ids)].copy()
    mapping: dict[int, dict[str, Any]] = {}
    for object_id, group in subset.groupby("dr24_oid", sort=True):
        source_ids = sorted(group["source_id"].dropna().astype(str).unique().tolist())
        classes = sorted(group["source_class"].dropna().astype(str).unique().tolist())
        filtercodes = sorted(group["filtercode"].dropna().astype(str).unique().tolist())
        mapping[int(object_id)] = {
            "source_id": source_ids[0] if len(source_ids) == 1 else None,
            "source_class": classes[0] if len(classes) == 1 else None,
            "filtercode": filtercodes[0] if len(filtercodes) == 1 else None,
            "source_mapping_ambiguous": len(source_ids) != 1,
            "source_candidate_count": len(source_ids),
        }
    return mapping


def canonical_input_hash(frame: pd.DataFrame) -> str:
    ordered = frame.sort_values(["hmjd"], kind="stable").copy()
    columns = [
        "objectid",
        "fieldid",
        "rcid",
        "filterid",
        "hmjd",
        "mag",
        "magerr",
        "catflags",
        "clrcoeff",
    ]
    payload = ordered[columns].to_csv(
        index=False,
        float_format="%.12g",
        lineterminator="\n",
    ).encode("utf-8")
    return sha256_bytes(payload)


def feature_record(
    backend: DR24NativeFeatureBackend,
    frame: pd.DataFrame,
    policy: str,
    identity: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    parameters = build_dr24_feature_parameters(policy)
    diagnostics = backend.diagnose(frame, parameters=parameters)
    values = backend.extract(frame, parameters=parameters)
    names = diagnostics["feature_names"]
    ordered_values: dict[str, float | None] = {}
    for name in names:
        value = float(values[name])
        ordered_values[name] = value if math.isfinite(value) else None

    input_hash = canonical_input_hash(frame)
    feature_payload = {
        "schema_version": DR24_FEATURE_SCHEMA_VERSION,
        "objectid": int(frame["objectid"].iloc[0]),
        "source_id": identity["source_id"],
        "source_class": identity["source_class"],
        "filtercode": identity["filtercode"],
        "fieldid": int(frame["fieldid"].iloc[0]),
        "rcid": int(frame["rcid"].iloc[0]),
        "filterid": int(frame["filterid"].iloc[0]),
        "canonical_input_sha256": input_hash,
        "physical_identity_confirmed": False,
        "parameters": parameters,
        "feature_order_sha256": diagnostics["feature_order_sha256"],
        "feature_names": names,
        "values": ordered_values,
    }
    output_hash = canonical_json_sha256(feature_payload)
    filter_id = int(frame["filterid"].iloc[0])
    band = DR24_FILTERS[filter_id]
    band_diag = diagnostics["bands"][band]
    finite_count = sum(value is not None for value in ordered_values.values())

    record = {
        "objectid": int(frame["objectid"].iloc[0]),
        **identity,
        "fieldid": int(frame["fieldid"].iloc[0]),
        "rcid": int(frame["rcid"].iloc[0]),
        "filterid": filter_id,
        "band": band,
        "quality_policy": policy,
        "raw_epoch_count": int(len(frame)),
        "selected_epoch_count": int(band_diag["selected_epoch_count"]),
        "quality_eligible_count": int(band_diag["quality_eligible_count"]),
        "photometry_eligible_count": int(band_diag["photometry_eligible_count"]),
        "basic_features_eligible": bool(band_diag["basic_features_eligible"]),
        "periodicity_features_eligible": bool(
            band_diag["periodicity_features_eligible"]
        ),
        "finite_feature_count": int(finite_count),
        "feature_count": len(names),
        "feature_schema_version": DR24_FEATURE_SCHEMA_VERSION,
        "feature_order_sha256": diagnostics["feature_order_sha256"],
        "canonical_input_sha256": input_hash,
        "feature_output_sha256": output_hash,
        "classification_status": "NOT_EVALUATED",
        "model_inference_performed": False,
        "source_mapping_ambiguous": bool(identity["source_mapping_ambiguous"]),
        "physical_identity_confirmed": False,
    }
    record.update(ordered_values)

    diag_record = {
        "objectid": int(frame["objectid"].iloc[0]),
        **identity,
        "quality_policy": policy,
        "policy_id": diagnostics["policy_id"],
        "policy_status": diagnostics["policy_status"],
        "quality_definition": diagnostics["quality_definition"],
        "raw_epochs_mutated": diagnostics["raw_epochs_mutated"],
        "raw_epochs_deleted": diagnostics["raw_epochs_deleted"],
        "classification_status": diagnostics["classification_status"],
        "physical_identity_confirmed": False,
    }
    for band, band_diagnostics in diagnostics["bands"].items():
        for key, value in band_diagnostics.items():
            diag_record[f"{band}_{key}"] = value
    return record, diag_record


def evaluate(lightcurve_archive: Path, source_archive: Path, output_dir: Path) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    epochs, candidates, provenance = load_inputs(lightcurve_archive, source_archive)
    required = {
        "objectid",
        "fieldid",
        "rcid",
        "filterid",
        "hmjd",
        "mag",
        "magerr",
        "catflags",
        "clrcoeff",
    }
    missing = required - set(epochs.columns)
    if missing:
        raise ValueError(f"Epoch table missing columns: {sorted(missing)}")

    retrieval_manifest = provenance["retrieval_manifest"]
    validate_retrieval_manifest(retrieval_manifest)
    object_ids = set(epochs["objectid"].astype("int64").unique().tolist())
    if len(epochs) != 52347:
        raise ValueError(f"Expected 52,347 epoch rows, received {len(epochs)}.")
    identity_map = source_mapping(candidates, object_ids)
    if len(object_ids) != 129:
        raise ValueError(f"Expected 129 OIDs, received {len(object_ids)}.")
    if set(identity_map) != object_ids:
        raise ValueError("Candidate/source mapping does not cover every OID.")
    if any(item["source_mapping_ambiguous"] for item in identity_map.values()):
        raise ValueError("Selected pilot contains an ambiguous OID-to-source mapping.")

    backend = DR24NativeFeatureBackend()
    feature_rows: list[dict[str, Any]] = []
    diagnostic_rows: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for object_id, frame in epochs.groupby("objectid", sort=True):
        identity = identity_map[int(object_id)]
        for policy in ("strict_clean", "likely_usable"):
            try:
                feature, diagnostic = feature_record(
                    backend, frame.copy(deep=True), policy, identity
                )
                feature_rows.append(feature)
                diagnostic_rows.append(diagnostic)
            except Exception as exc:
                errors.append(
                    {
                        "objectid": int(object_id),
                        "quality_policy": policy,
                        "error_type": type(exc).__name__,
                        "error": str(exc),
                    }
                )

    if errors:
        raise RuntimeError(
            f"DR24 native feature extraction failed for {len(errors)} OID/policy runs: "
            + json.dumps(errors[:10], sort_keys=True)
        )
    features = pd.DataFrame(feature_rows)
    diagnostics = pd.DataFrame(diagnostic_rows)
    if len(features) != 258 or len(diagnostics) != 258:
        raise ValueError("Expected 258 feature and diagnostic records (129 OIDs x 2 policies).")

    comparison_rows: list[dict[str, Any]] = []
    feature_columns = diagnostics_feature_names(features)
    for object_id, group in features.groupby("objectid", sort=True):
        strict = group.loc[group["quality_policy"] == "strict_clean"].iloc[0]
        likely = group.loc[group["quality_policy"] == "likely_usable"].iloc[0]
        changed = []
        for name in feature_columns:
            left, right = strict[name], likely[name]
            if pd.isna(left) and pd.isna(right):
                continue
            if pd.isna(left) != pd.isna(right) or not np.isclose(
                float(left), float(right), rtol=1e-10, atol=1e-12
            ):
                changed.append(name)
        comparison_rows.append(
            {
                "objectid": int(object_id),
                "source_id": strict["source_id"],
                "source_class": strict["source_class"],
                "filtercode": strict["filtercode"],
                "strict_selected_epochs": int(strict["selected_epoch_count"]),
                "likely_selected_epochs": int(likely["selected_epoch_count"]),
                "selected_epoch_delta": int(
                    likely["selected_epoch_count"] - strict["selected_epoch_count"]
                ),
                "strict_finite_features": int(strict["finite_feature_count"]),
                "likely_finite_features": int(likely["finite_feature_count"]),
                "finite_feature_delta": int(
                    likely["finite_feature_count"] - strict["finite_feature_count"]
                ),
                "changed_feature_count": len(changed),
                "changed_feature_names": ";".join(changed),
                "strict_periodicity_eligible": bool(strict["periodicity_features_eligible"]),
                "likely_periodicity_eligible": bool(likely["periodicity_features_eligible"]),
            }
        )
    comparison = pd.DataFrame(comparison_rows)
    class_summary = (
        features.groupby(["source_class", "quality_policy"], dropna=False)
        .agg(
            oid_count=("objectid", "nunique"),
            source_count=("source_id", "nunique"),
            median_selected_epochs=("selected_epoch_count", "median"),
            mean_selected_epochs=("selected_epoch_count", "mean"),
            periodicity_eligible_oids=("periodicity_features_eligible", "sum"),
            median_finite_features=("finite_feature_count", "median"),
        )
        .reset_index()
    )

    features_path = output_dir / "dr24_native_features.csv"
    diagnostics_path = output_dir / "dr24_native_feature_diagnostics.csv"
    comparison_path = output_dir / "dr24_native_qc_policy_comparison.csv"
    class_summary_path = output_dir / "dr24_native_feature_class_summary.csv"
    features.to_csv(features_path, index=False, float_format="%.12g")
    diagnostics.to_csv(diagnostics_path, index=False)
    comparison.to_csv(comparison_path, index=False)
    class_summary.to_csv(class_summary_path, index=False)

    manifest = {
        "status": "COMPLETE_BOUNDED_EXPERIMENTAL_FEATURE_EXTRACTION",
        "source": "IRSA ZTF DR24 Lightcurves HATS",
        "source_release": "DR24",
        "lightcurve_artifact_sha256": provenance["lightcurve_archive_sha256"],
        "candidate_artifact_sha256": provenance["source_archive_sha256"],
        "candidate_csv_sha256": provenance["candidate_csv_sha256"],
        "epochs_csv_sha256": provenance["epochs_csv_sha256"],
        "retrieval_manifest": provenance["retrieval_manifest"],
        "feature_schema_version": DR24_FEATURE_SCHEMA_VERSION,
        "feature_count": 56,
        "quality_policies": ["strict_clean", "likely_usable"],
        "quality_policy_id": "ztf-dr24-feature-eligibility-v1",
        "parameters": {
            policy: build_dr24_feature_parameters(policy)
            for policy in ("strict_clean", "likely_usable")
        },
        "object_count": int(features["objectid"].nunique()),
        "source_count": int(features["source_id"].nunique()),
        "feature_run_count": int(len(features)),
        "diagnostic_run_count": int(len(diagnostics)),
        "policy_comparison_count": int(len(comparison)),
        "source_mapping_ambiguous_count": int(
            features.loc[features["source_mapping_ambiguous"], "objectid"].nunique()
        ),
        "classification_status": "NOT_EVALUATED",
        "model_inference_performed": False,
        "physical_identity_confirmed": False,
        "grouping_applied": False,
        "raw_epochs_mutated": False,
        "raw_epochs_deleted": False,
        "feature_eligibility_summary": {
            policy: {
                "basic_eligible_oids": int(
                    features.loc[
                        features["quality_policy"] == policy,
                        "basic_features_eligible",
                    ].sum()
                ),
                "periodicity_eligible_oids": int(
                    features.loc[
                        features["quality_policy"] == policy,
                        "periodicity_features_eligible",
                    ].sum()
                ),
                "median_finite_features": float(
                    features.loc[
                        features["quality_policy"] == policy,
                        "finite_feature_count",
                    ].median()
                ),
            }
            for policy in ("strict_clean", "likely_usable")
        },
        "qc_policy_comparison_summary": {
            "oids_with_selected_epoch_change": int(
                (comparison["selected_epoch_delta"] != 0).sum()
            ),
            "oids_with_feature_value_change": int(
                (comparison["changed_feature_count"] > 0).sum()
            ),
            "median_selected_epoch_delta": float(
                comparison["selected_epoch_delta"].median()
            ),
            "max_selected_epoch_delta": int(
                comparison["selected_epoch_delta"].max()
            ),
        },
        "outputs": {},
    }
    for output_path in (
        features_path,
        diagnostics_path,
        comparison_path,
        class_summary_path,
    ):
        manifest["outputs"][output_path.name] = {
            "sha256": sha256_file(output_path),
            "bytes": output_path.stat().st_size,
        }
    manifest_path = output_dir / "dr24_native_feature_evaluation_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def diagnostics_feature_names(features: pd.DataFrame) -> list[str]:
    metadata = {
        "objectid", "source_id", "source_class", "filtercode",
        "source_mapping_ambiguous", "source_candidate_count", "fieldid",
        "rcid", "filterid", "band", "quality_policy", "raw_epoch_count",
        "selected_epoch_count", "quality_eligible_count",
        "photometry_eligible_count", "basic_features_eligible",
        "periodicity_features_eligible", "finite_feature_count", "feature_count",
        "feature_schema_version", "feature_order_sha256",
        "canonical_input_sha256", "feature_output_sha256",
        "classification_status", "model_inference_performed",
    }
    return [name for name in features.columns if name not in metadata]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lightcurve-archive", type=Path, required=True)
    parser.add_argument("--source-archive", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    manifest = evaluate(
        args.lightcurve_archive,
        args.source_archive,
        args.output_dir,
    )
    print(
        "status={status} oids={oids} feature_runs={runs} schema={schema}".format(
            status=manifest["status"],
            oids=manifest["object_count"],
            runs=manifest["feature_run_count"],
            schema=manifest["feature_schema_version"],
        )
    )


if __name__ == "__main__":
    main()
