from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


EXPECTED_LABELLED_ROWS = 123_496
EXPECTED_CLASS_COUNT = 15
EXPECTED_FEATURE_COUNT = 152
EXPECTED_NOTEBOOK_COMMIT = "6142723aeb886d3adfeccf132c62e9c23ac75bdf"
EXPECTED_NOTEBOOK_BLOB = "defeae12ab7094c343894714222f67b51c0c8385"
EXPECTED_ARCHIVE_MD5 = "f0c8c47fb530613718a3cf0c4678a3e4"
EXPECTED_ARCHIVE_SHA256 = (
    "427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878"
)


def _sha256_json(value: object) -> str:
    payload = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def validate_reports(
    audit: dict,
    crossmatch: dict,
    numeric_id_fidelity: dict,
    *,
    code_version: str,
) -> dict:
    errors: list[str] = []
    archive = audit.get("archive", {})
    labelled = audit.get("labelled_set", {})
    sample = labelled.get("identity_sample", {})
    population = audit.get("population_overlap_interpretation", {})
    feature_schema = audit.get("published_model_feature_schema", {})
    scientific = audit.get("scientific_interpretation", {})
    source_id_pair_crosswalk = labelled.get("source_id_pair_crosswalk", {})
    numeric_id_format_audit = labelled.get("numeric_id_format_audit", {})
    source_checks = numeric_id_fidelity.get("source_checks", {})

    def require(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    require(archive.get("md5_match") is True, "frozen archive MD5 did not match")
    require(
        archive.get("actual_md5") == EXPECTED_ARCHIVE_MD5,
        "frozen archive actual MD5 differs from the pinned v1 archive",
    )
    require(
        archive.get("sha256") == EXPECTED_ARCHIVE_SHA256,
        "frozen archive actual SHA-256 differs from the pinned v1 archive",
    )
    require(
        labelled.get("row_count") == EXPECTED_LABELLED_ROWS,
        "labelled-set row count differs from the frozen 123,496-row reference",
    )
    require(
        labelled.get("unique_nonempty_object_ids") == EXPECTED_LABELLED_ROWS,
        "labelled-set unique OID count differs from the frozen reference",
    )
    require(
        labelled.get("observed_class_count") == EXPECTED_CLASS_COUNT,
        "labelled-set class count differs from the frozen 15-class reference",
    )
    require(
        sum(labelled.get("class_counts", {}).values()) == EXPECTED_LABELLED_ROWS,
        "labelled-set class counts do not sum to the frozen row count",
    )
    require(
        labelled.get("duplicate_object_id_groups") == 0,
        "labelled set contains duplicate OID groups",
    )
    require(
        labelled.get("conflicting_label_object_ids") == 0,
        "labelled set contains conflicting labels for an OID",
    )
    require(
        labelled.get("null_object_id_rows") == 0,
        "labelled set contains null OIDs",
    )
    require(
        labelled.get("null_label_rows") == 0,
        "labelled set contains null labels",
    )
    require(
        isinstance(labelled.get("source_counts"), dict)
        and isinstance(labelled.get("id_source_counts"), dict)
        and "blank_source_rows" in labelled
        and "blank_id_source_rows" in labelled,
        "source/id_source provenance distributions or blank counts are missing",
    )
    require(
        source_id_pair_crosswalk.get("namespace_field") == "source"
        and source_id_pair_crosswalk.get("identifier_field") == "id_source"
        and isinstance(
            source_id_pair_crosswalk.get("unique_nonempty_source_id_pairs"), int
        )
        and isinstance(
            source_id_pair_crosswalk.get("source_id_pairs_with_multiple_alerce_oids"),
            int,
        )
        and isinstance(
            source_id_pair_crosswalk.get("source_id_pairs_with_multiple_classes"), int
        )
        and isinstance(
            source_id_pair_crosswalk.get("alerce_oids_with_multiple_source_id_pairs"),
            int,
        )
        and "not proof" in source_id_pair_crosswalk.get("interpretation", "").lower()
        and source_id_pair_crosswalk.get("split_key_approval")
        == "NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY",
        "namespaced source/id_source identity diagnostics are missing or overclaim identity",
    )
    require(
        numeric_id_format_audit.get("schema_version") == "external-id-format-audit-v1"
        and numeric_id_format_audit.get("status") == "UNVERIFIED"
        and isinstance(numeric_id_format_audit.get("row_counts_by_format"), dict)
        and isinstance(numeric_id_format_audit.get("unique_tokens_by_format"), dict)
        and isinstance(numeric_id_format_audit.get("rows_by_source"), dict)
        and isinstance(
            numeric_id_format_audit.get(
                "potential_binary64_precision_risk_rows_by_source"
            ),
            dict,
        )
        and numeric_id_format_audit.get("precision_loss_confirmed") is False
        and numeric_id_format_audit.get("source_native_fidelity_verified") is False
        and "does not prove" in numeric_id_format_audit.get("interpretation", "").lower(),
        "numeric identifier fidelity risk is missing or overclaimed",
    )
    require(
        numeric_id_fidelity.get("schema_version")
        == "alerce-numeric-source-id-fidelity-v1"
        and numeric_id_fidelity.get("source_native_numeric_id_value_fidelity")
        in {"VERIFIED", "NOT_VERIFIED"}
        and numeric_id_fidelity.get("physical_source_identity") == "NOT_ESTABLISHED"
        and numeric_id_fidelity.get("training_cohort_approval") == "NOT_GRANTED"
        and isinstance(source_checks.get("Oh2015"), dict)
        and isinstance(source_checks.get("GAIADR2VS"), dict)
        and all(
            source_checks[name].get("status")
            in {"MATCHED_ALL", "MISSING_OR_UNPARSEABLE_IDS", "MISSING_SOURCE_IDS", "QUERY_ERROR"}
            for name in ("Oh2015", "GAIADR2VS")
        ),
        "source-native numeric ID verification report is missing, malformed or overclaims identity",
    )
    require(
        population.get("status")
        == "FULL_LABELLED_ID_COVERAGE_IN_BOTH_COMPANION_TABLES",
        "labelled OID crosswalk is not complete in both companion tables",
    )
    require(
        population.get("labelled_coverage_in_feature_table") == 1.0
        and population.get("labelled_coverage_in_classifier_output") == 1.0,
        "labelled OID coverage is not 100 percent in both companion tables",
    )
    require(
        feature_schema.get("status") == "RECONSTRUCTED_SOURCE_LEVEL",
        "published model feature schema could not be reconstructed from pinned source",
    )
    require(
        feature_schema.get("model_input_feature_count") == EXPECTED_FEATURE_COUNT,
        "reconstructed model input feature count is not 152",
    )
    require(
        feature_schema.get("exact_name_overlap_count") == 0,
        "unexpected exact-name overlap with the frozen v0.2 feature schema",
    )
    require(
        feature_schema.get("source_csv_column_count") == 184
        and feature_schema.get("source_non_oid_column_count") == 183
        and feature_schema.get("excluded_column_count") == 29,
        "ALeRCE feature CSV column/exclusion counts differ from the pinned schema",
    )
    feature_hash = feature_schema.get("model_input_feature_list_sha256", "")
    require(
        len(feature_hash) == 64
        and all(character in "0123456789abcdef" for character in feature_hash),
        "reconstructed model feature list hash is missing or malformed",
    )
    grouping = feature_schema.get("feature_grouping", {})
    require(
        grouping.get("published_ztf_feature_count") == 142
        and grouping.get("inferred_external_or_metadata_feature_count") == 10
        and grouping.get("inferred_external_features_present") is True
        and grouping.get("published_ztf_feature_count")
        + grouping.get("inferred_external_or_metadata_feature_count")
        == EXPECTED_FEATURE_COUNT,
        "published 142+10 feature grouping is incomplete or inconsistent",
    )
    require(
        feature_schema.get("notebook_execution_reproduced") is False,
        "source-level reconstruction must not be misreported as notebook execution",
    )
    require(
        len(feature_schema.get("notebook_reporting_label_order", []))
        == EXPECTED_CLASS_COUNT,
        "pinned notebook reporting label order is incomplete",
    )
    require(
        feature_schema.get("model_probability_order_source") is not None,
        "model probability order source is not documented",
    )
    require(
        feature_schema.get("training_algorithm")
        == "imbalanced-learn BalancedRandomForestClassifier",
        "pinned notebook training algorithm differs from the recorded source",
    )
    require(
        feature_schema.get("split_policy", {}).get("random_state") is None,
        "historical notebook split reproducibility limitation was not recorded",
    )
    require(
        feature_schema.get("training_approval") == "NOT_GRANTED",
        "ALeRCE training approval must remain NOT_GRANTED",
    )
    source_notebook = feature_schema.get("source_notebook", {})
    require(
        source_notebook.get("repository_commit_sha") == EXPECTED_NOTEBOOK_COMMIT,
        "ALeRCE training notebook commit is not the pinned commit",
    )
    require(
        source_notebook.get("notebook_git_blob_sha") == EXPECTED_NOTEBOOK_BLOB,
        "ALeRCE training notebook blob is not the pinned blob",
    )
    require(
        scientific.get("training_approval") == "NOT_GRANTED",
        "scientific interpretation must retain NOT_GRANTED training status",
    )

    sample_objects = sample.get("objects", [])
    sample_hash = _sha256_json(sample_objects)
    require(sample.get("status") == "READY", "fixed 100-object sample is not READY")
    require(sample.get("sample_size") == 100, "fixed sample does not contain 100 objects")
    require(len(sample_objects) == 100, "sample object list does not contain 100 objects")
    require(
        sample.get("sample_sha256") == sample_hash,
        "fixed sample hash does not match its ordered object records",
    )
    sample_class_counts = sample.get("sample_class_counts", {})
    require(
        len(sample_class_counts) == EXPECTED_CLASS_COUNT,
        "fixed sample does not represent all 15 observed classes",
    )
    require(
        sum(sample_class_counts.values()) == 100,
        "fixed sample class counts do not sum to 100",
    )
    require(
        set(sample_class_counts) == set(labelled.get("class_counts", {})),
        "fixed sample class names differ from the labelled reference taxonomy",
    )
    require(
        len({item.get("oid") for item in sample_objects}) == 100,
        "fixed sample contains duplicate or missing OIDs",
    )
    required_sample_fields = {
        "oid",
        "classALeRCE",
        "ra",
        "dec",
        "source",
        "id_source",
    }
    for index, item in enumerate(sample_objects):
        require(
            required_sample_fields.issubset(item),
            f"sample object {index} is missing required identity/provenance fields",
        )
        ra, dec = item.get("ra"), item.get("dec")
        require(
            isinstance(ra, (int, float)) and 0 <= ra < 360,
            f"sample object {index} has invalid RA",
        )
        require(
            isinstance(dec, (int, float)) and -90 <= dec <= 90,
            f"sample object {index} has invalid Dec",
        )

    require(
        crossmatch.get("status") == "REVIEW_REQUIRED",
        "DR24 positional audit must remain REVIEW_REQUIRED, not an identity approval",
    )
    require(
        crossmatch.get("code_version") == code_version,
        "DR24 positional audit code version differs from the workflow commit",
    )
    matching = crossmatch.get("matching", {})
    require(
        matching.get("primary_review_radius_arcsec") == 1.0,
        "DR24 primary review radius is not 1 arcsec",
    )
    require(
        matching.get("sensitivity_radius_arcsec") == 10.0,
        "DR24 sensitivity radius is not 10 arcsec",
    )
    require(
        matching.get("identity_interpretation")
        == "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY",
        "DR24 matches are not explicitly marked as positional candidates only",
    )
    require(
        matching.get("epoch_propagation_applied") is False,
        "coordinate epoch/proper-motion limitation is not recorded",
    )
    require(
        "retain all candidates" in matching.get("neighbor_policy", "").lower(),
        "DR24 audit does not declare its all-candidate retention policy",
    )
    require(
        "per filter, field, and quadrant" in matching.get(
            "dr24_object_granularity", ""
        ).lower(),
        "DR24 per-filter/field/quadrant object granularity is not recorded",
    )
    require(
        matching.get("source_level_grouping_status", "").startswith("NOT_ESTABLISHED"),
        "DR24 OID records are being treated as established astrophysical-source groups",
    )
    per_object = crossmatch.get("per_object", [])
    candidate_rows = crossmatch.get("candidate_rows", [])
    summary = crossmatch.get("summary", {})
    require(
        crossmatch.get("sample_sha256") == sample_hash,
        "DR24 crossmatch sample hash differs from the frozen ALeRCE sample",
    )
    require(len(per_object) == 100, "DR24 per-object results do not cover 100 objects")
    require(
        summary.get("sample_objects") == 100,
        "DR24 summary does not report 100 sample objects",
    )
    require(
        summary.get("source_level_identity_status") == "NOT_ESTABLISHED",
        "DR24 summary implies source-level identity has been established",
    )
    require(
        summary.get("candidate_rows_within_10arcsec") == len(candidate_rows),
        "DR24 candidate row count does not match retained candidate records",
    )
    require(
        crossmatch.get("training_approval") == "NOT_GRANTED",
        "DR24 positional audit must not grant training approval",
    )
    sample_oids = {item.get("oid") for item in sample_objects}
    result_oids = {item.get("oid") for item in per_object}
    require(
        result_oids == sample_oids,
        "DR24 per-object OID set differs from the frozen ALeRCE sample",
    )
    allowed_statuses = {
        "SINGLE_DR24_OID_WITHIN_1ARCSEC",
        "MULTIPLE_DR24_OIDS_WITHIN_1ARCSEC",
        "SINGLE_DR24_OID_WITHIN_10ARCSEC_ONLY",
        "MULTIPLE_DR24_OIDS_WITHIN_10ARCSEC_ONLY",
        "NO_DR24_OID_WITHIN_10ARCSEC",
    }
    for index, item in enumerate(per_object):
        require(
            item.get("identity_interpretation")
            == "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY",
            f"DR24 result {index} does not preserve positional-only interpretation",
        )
        require(
            item.get("status") in allowed_statuses,
            f"DR24 result {index} has an unknown DR24 OID-count status",
        )
        require(
            item.get("source_level_identity_status") == "NOT_ESTABLISHED",
            f"DR24 result {index} implies an unverified source-level identity",
        )
        require(
            isinstance(item.get("candidate_oid_count_by_filter_within_1arcsec"), dict)
            and isinstance(item.get("candidate_oid_count_by_filter_within_10arcsec"), dict),
            f"DR24 result {index} is missing per-filter OID counts",
        )
        require(
            isinstance(item.get("field_ccd_pairs_within_1arcsec"), list)
            and isinstance(item.get("field_ccd_pairs_within_10arcsec"), list),
            f"DR24 result {index} is missing field/quadrant grouping metadata",
        )
        require(
            all(field in item for field in required_sample_fields),
            f"DR24 result {index} is missing ALeRCE provenance fields",
        )
    for index, candidate in enumerate(candidate_rows):
        separation = candidate.get("separation_arcsec")
        require(
            isinstance(separation, (int, float)) and 0 <= separation <= 10.0,
            f"DR24 candidate row {index} has invalid separation",
        )
        require(
            candidate.get("oid") in sample_oids
            and candidate.get("dr24_oid") is not None,
            f"DR24 candidate row {index} is missing source identifiers",
        )
        require(
            all(field in candidate for field in ("filtercode", "fid", "field", "ccdid")),
            f"DR24 candidate row {index} is missing filter/field/quadrant metadata",
        )

    reported_hash = crossmatch.get("result_sha256")
    crossmatch_payload = dict(crossmatch)
    crossmatch_payload.pop("result_sha256", None)
    require(
        reported_hash == _sha256_json(crossmatch_payload),
        "DR24 positional audit result hash is invalid",
    )

    if errors:
        raise ValueError("WKS-02 evidence validation failed: " + "; ".join(errors))

    return {
        "status": "STRUCTURE_VALID_REVIEW_REQUIRED",
        "training_approval": "NOT_GRANTED",
        "labelled_objects": EXPECTED_LABELLED_ROWS,
        "observed_classes": EXPECTED_CLASS_COUNT,
        "reconstructed_model_features": EXPECTED_FEATURE_COUNT,
        "exact_name_overlap_with_v0_2": 0,
        "identity_sample_objects": 100,
        "source_blank_rows": labelled.get("blank_source_rows"),
        "id_source_blank_rows": labelled.get("blank_id_source_rows"),
        "source_id_pair_crosswalk": source_id_pair_crosswalk,
        "numeric_id_format_audit": {
            "status": numeric_id_format_audit.get("status"),
            "row_counts_by_format": numeric_id_format_audit.get("row_counts_by_format"),
            "potential_binary64_precision_risk_rows_by_source": numeric_id_format_audit.get(
                "potential_binary64_precision_risk_rows_by_source"
            ),
            "source_native_fidelity_verified": numeric_id_format_audit.get(
                "source_native_fidelity_verified"
            ),
            "precision_loss_confirmed": numeric_id_format_audit.get(
                "precision_loss_confirmed"
            ),
        },
        "numeric_source_id_fidelity": {
            "source_native_numeric_id_value_fidelity": numeric_id_fidelity.get(
                "source_native_numeric_id_value_fidelity"
            ),
            "Oh2015": {
                "status": source_checks["Oh2015"].get("status"),
                "matched_unique_tokens": source_checks["Oh2015"].get(
                    "matched_unique_tokens"
                ),
                "missing_unique_tokens": source_checks["Oh2015"].get(
                    "missing_unique_tokens"
                ),
            },
            "GAIADR2VS": {
                "status": source_checks["GAIADR2VS"].get("status"),
                "matched_unique_tokens": source_checks["GAIADR2VS"].get(
                    "matched_unique_tokens"
                ),
                "missing_unique_tokens": source_checks["GAIADR2VS"].get(
                    "missing_unique_tokens"
                ),
                "failed_batches": source_checks["GAIADR2VS"].get("failed_batches"),
            },
            "physical_source_identity": "NOT_ESTABLISHED",
        },
        "dr24_candidate_rows_within_10arcsec": len(candidate_rows),
        "dr24_sample_objects_with_dr24_oids_within_1arcsec": summary.get(
            "objects_with_dr24_oids_within_1arcsec"
        ),
        "dr24_sample_objects_without_dr24_oids_within_10arcsec": summary.get(
            "objects_without_dr24_oids_within_10arcsec"
        ),
        "code_version": code_version,
        "limitations": [
            "The 100-object DR24 positional audit is diagnostic only.",
            "DR24 OIDs are defined per filter, field and quadrant; multiple OIDs may represent one astrophysical source.",
            "The current positional pilot does not group OIDs into astrophysical-source identities.",
            "External source/id_source pairs are catalogue-level identity diagnostics, not proof of physical identity.",
            "No positional match is treated as confirmed physical-source identity.",
            "No training approval is granted by this validator.",
            "The pinned ALeRCE training notebook was not executed.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--crossmatch", required=True, type=Path)
    parser.add_argument("--numeric-id-fidelity", required=True, type=Path)
    parser.add_argument("--code-version", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    crossmatch = json.loads(args.crossmatch.read_text(encoding="utf-8"))
    numeric_id_fidelity = json.loads(
        args.numeric_id_fidelity.read_text(encoding="utf-8")
    )
    result = validate_reports(
        audit,
        crossmatch,
        numeric_id_fidelity,
        code_version=args.code_version,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
