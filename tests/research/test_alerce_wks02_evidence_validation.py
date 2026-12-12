from __future__ import annotations

import hashlib
import json

import pytest

from scripts.validate_alerce_wks02_evidence import validate_reports


def _sha256_json(value: object) -> str:
    payload = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _valid_numeric_id_fidelity() -> dict:
    return {
        "schema_version": "alerce-numeric-source-id-fidelity-v1",
        "source_native_numeric_id_value_fidelity": "NOT_VERIFIED",
        "physical_source_identity": "NOT_ESTABLISHED",
        "training_cohort_approval": "NOT_GRANTED",
        "source_checks": {
            "Oh2015": {
                "status": "MISSING_OR_UNPARSEABLE_IDS",
                "matched_unique_tokens": 0,
                "missing_unique_tokens": 1,
                "unparseable_rows": 0,
            },
            "GAIADR2VS": {
                "status": "QUERY_ERROR",
                "matched_unique_tokens": 0,
                "missing_unique_tokens": 1,
                "failed_batches": [{"batch_index": 1, "error": "fixture"}],
                "unparseable_rows": 0,
            },
        },
    }


def _valid_reports() -> tuple[dict, dict, str]:
    code_version = "a" * 40
    classes = [f"CLASS_{index:02d}" for index in range(15)]
    sample_objects = [
        {
            "oid": f"ZTFJ{index:06d}",
            "classALeRCE": classes[index % 15],
            "ra": float(index + 1),
            "dec": float(index % 30),
            "source": "TEST",
            "id_source": f"CAT-{index % 15}",
        }
        for index in range(100)
    ]
    sample_counts = {
        name: sum(item["classALeRCE"] == name for item in sample_objects)
        for name in classes
    }
    sample_sha = _sha256_json(sample_objects)
    audit = {
        "archive": {
            "md5_match": True,
            "actual_md5": "f0c8c47fb530613718a3cf0c4678a3e4",
            "sha256": (
                "427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878"
            ),
        },
        "labelled_set": {
            "row_count": 123496,
            "unique_nonempty_object_ids": 123496,
            "observed_class_count": 15,
            "duplicate_object_id_groups": 0,
            "conflicting_label_object_ids": 0,
            "null_object_id_rows": 0,
            "null_label_rows": 0,
            "source_counts": {"TEST": 100},
            "id_source_counts": {"CAT": 100},
            "source_id_pair_crosswalk": {
                "namespace_field": "source",
                "identifier_field": "id_source",
                "unique_nonempty_source_id_pairs": 100,
                "source_id_pairs_with_multiple_alerce_oids": 0,
                "source_id_pairs_with_multiple_classes": 0,
                "alerce_oids_with_multiple_source_id_pairs": 0,
                "split_key_approval": "NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY",
                "multiple_oid_pair_examples": [],
                "conflicting_class_pair_examples": [],
                "multi_source_oid_examples": [],
                "interpretation": (
                    "External-catalog namespace/id pair diagnostics only; "
                    "this is not proof of physical-source identity."
                ),
            },
            "numeric_id_format_audit": {
                "schema_version": "external-id-format-audit-v1",
                "status": "UNVERIFIED",
                "row_counts_by_format": {"non_numeric": 100},
                "unique_tokens_by_format": {"non_numeric": 100},
                "rows_by_source": {"TEST": {"non_numeric": 100}},
                "unique_tokens_by_source": {"TEST": {"non_numeric": 100}},
                "potential_binary64_precision_risk_rows_by_source": {},
                "potential_binary64_precision_risk_unique_tokens_by_source": {},
                "precision_loss_confirmed": False,
                "source_native_fidelity_verified": False,
                "interpretation": (
                    "This does not prove that precision was lost. Source-native "
                    "identifier fidelity remains unverified."
                ),
            },
            "blank_source_rows": 0,
            "blank_id_source_rows": 0,
            "class_counts": {
                name: 8234 if index == 0 else 8233 for index, name in enumerate(classes)
            },
            "identity_sample": {
                "status": "READY",
                "sample_size": 100,
                "sample_sha256": sample_sha,
                "sample_class_counts": sample_counts,
                "objects": sample_objects,
            },
        },
        "population_overlap_interpretation": {
            "status": "FULL_LABELLED_ID_COVERAGE_IN_BOTH_COMPANION_TABLES",
            "labelled_coverage_in_feature_table": 1.0,
            "labelled_coverage_in_classifier_output": 1.0,
        },
        "published_model_feature_schema": {
            "status": "RECONSTRUCTED_SOURCE_LEVEL",
            "model_input_feature_count": 152,
            "source_csv_column_count": 184,
            "source_non_oid_column_count": 183,
            "excluded_column_count": 29,
            "model_input_feature_list_sha256": "c" * 64,
            "feature_grouping": {
                "published_ztf_feature_count": 142,
                "inferred_external_or_metadata_feature_count": 10,
                "inferred_external_features_present": True,
            },
            "exact_name_overlap_count": 0,
            "notebook_execution_reproduced": False,
            "notebook_reporting_label_order": classes,
            "model_probability_order_source": "estimator.classes_",
            "training_algorithm": "imbalanced-learn BalancedRandomForestClassifier",
            "split_policy": {"random_state": None},
            "training_approval": "NOT_GRANTED",
            "source_notebook": {
                "repository_commit_sha": ("6142723aeb886d3adfeccf132c62e9c23ac75bdf"),
                "notebook_git_blob_sha": ("defeae12ab7094c343894714222f67b51c0c8385"),
            },
        },
        "scientific_interpretation": {"training_approval": "NOT_GRANTED"},
    }
    per_object = [
        {
            **item,
            "status": (
                "SINGLE_DR24_OID_WITHIN_1ARCSEC"
                if index == 0
                else "NO_DR24_OID_WITHIN_10ARCSEC"
            ),
            "identity_interpretation": (
                "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY"
            ),
            "source_level_identity_status": "NOT_ESTABLISHED",
            "dr24_oid_count_within_1arcsec": 1 if index == 0 else 0,
            "dr24_oid_count_within_10arcsec": 1 if index == 0 else 0,
            "candidate_oid_count_by_filter_within_1arcsec": (
                {"zg": 1} if index == 0 else {}
            ),
            "candidate_oid_count_by_filter_within_10arcsec": (
                {"zg": 1} if index == 0 else {}
            ),
            "field_ccd_pairs_within_1arcsec": (
                [{"field": 123, "ccdid": 4}] if index == 0 else []
            ),
            "field_ccd_pairs_within_10arcsec": (
                [{"field": 123, "ccdid": 4}] if index == 0 else []
            ),
        }
        for index, item in enumerate(sample_objects)
    ]
    candidate_rows = [
        {
            "oid": sample_objects[0]["oid"],
            "dr24_oid": "123456789",
            "separation_arcsec": 0.42,
            "filtercode": "zg",
            "fid": 1,
            "field": 123,
            "ccdid": 4,
        }
    ]
    crossmatch = {
        "status": "REVIEW_REQUIRED",
        "code_version": code_version,
        "sample_sha256": sample_sha,
        "matching": {
            "primary_review_radius_arcsec": 1.0,
            "sensitivity_radius_arcsec": 10.0,
            "identity_interpretation": (
                "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY"
            ),
            "epoch_propagation_applied": False,
            "dr24_object_granularity": (
                "One ZTF DR24 object OID is defined per filter, field, and quadrant."
            ),
            "source_level_grouping_status": (
                "NOT_ESTABLISHED; OID counts are not astrophysical-source counts."
            ),
            "neighbor_policy": (
                "retain all candidates within 10 arcsec; no nearest-only truncation"
            ),
        },
        "summary": {
            "sample_objects": 100,
            "candidate_rows_within_10arcsec": 1,
            "objects_with_dr24_oids_within_1arcsec": 1,
            "objects_without_dr24_oids_within_10arcsec": 99,
            "source_level_identity_status": "NOT_ESTABLISHED",
        },
        "per_object": per_object,
        "candidate_rows": candidate_rows,
        "training_approval": "NOT_GRANTED",
    }
    crossmatch["result_sha256"] = _sha256_json(crossmatch)
    return audit, crossmatch, code_version


def test_wks02_evidence_validator_accepts_complete_review_only_reports():
    audit, crossmatch, code_version = _valid_reports()

    result = validate_reports(
        audit,
        crossmatch,
        _valid_numeric_id_fidelity(),
        code_version=code_version,
    )

    assert result["status"] == "STRUCTURE_VALID_REVIEW_REQUIRED"
    assert result["training_approval"] == "NOT_GRANTED"
    assert result["identity_sample_objects"] == 100


def test_wks02_evidence_validator_rejects_incomplete_or_relabelled_evidence():
    audit, crossmatch, code_version = _valid_reports()
    audit["published_model_feature_schema"]["model_input_feature_count"] = 151

    with pytest.raises(ValueError, match="model input feature count is not 152"):
        validate_reports(
            audit,
            crossmatch,
            _valid_numeric_id_fidelity(),
            code_version=code_version,
        )


def test_wks02_evidence_validator_rejects_confirmed_identity_claim():
    audit, crossmatch, code_version = _valid_reports()
    crossmatch["per_object"][0]["identity_interpretation"] = "CONFIRMED"

    crossmatch.pop("result_sha256")
    crossmatch["result_sha256"] = _sha256_json(crossmatch)

    with pytest.raises(ValueError, match="positional-only interpretation"):
        validate_reports(
            audit,
            crossmatch,
            _valid_numeric_id_fidelity(),
            code_version=code_version,
        )


def test_wks02_validator_rejects_claimed_source_native_identifier_fidelity():
    audit, crossmatch, code_version = _valid_reports()
    audit["labelled_set"]["numeric_id_format_audit"][
        "source_native_fidelity_verified"
    ] = True

    with pytest.raises(ValueError, match="numeric identifier fidelity risk"):
        validate_reports(
            audit,
            crossmatch,
            _valid_numeric_id_fidelity(),
            code_version=code_version,
        )


def test_wks02_validator_rejects_approved_split_key_before_identifier_fidelity():
    audit, crossmatch, code_version = _valid_reports()
    audit["labelled_set"]["source_id_pair_crosswalk"]["split_key_approval"] = "APPROVED"

    with pytest.raises(ValueError, match="namespaced source/id_source"):
        validate_reports(
            audit,
            crossmatch,
            _valid_numeric_id_fidelity(),
            code_version=code_version,
        )


def test_wks02_numeric_id_value_fidelity_does_not_claim_physical_identity():
    audit, crossmatch, code_version = _valid_reports()
    numeric = _valid_numeric_id_fidelity()
    numeric["source_native_numeric_id_value_fidelity"] = "VERIFIED"
    numeric["source_checks"]["Oh2015"]["status"] = "MATCHED_ALL"
    numeric["source_checks"]["Oh2015"]["missing_unique_tokens"] = 0
    numeric["source_checks"]["GAIADR2VS"]["status"] = "MATCHED_ALL"
    numeric["source_checks"]["GAIADR2VS"]["missing_unique_tokens"] = 0
    numeric["source_checks"]["GAIADR2VS"]["failed_batches"] = []

    result = validate_reports(
        audit,
        crossmatch,
        numeric,
        code_version=code_version,
    )

    assert result["status"] == "STRUCTURE_VALID_REVIEW_REQUIRED"
    assert (
        result["numeric_source_id_fidelity"]["source_native_numeric_id_value_fidelity"]
        == "VERIFIED"
    )
    assert result["numeric_source_id_fidelity"]["physical_source_identity"] == (
        "NOT_ESTABLISHED"
    )
    assert result["training_approval"] == "NOT_GRANTED"


def test_wks02_validator_rejects_numeric_id_report_that_overclaims_identity():
    audit, crossmatch, code_version = _valid_reports()
    numeric = _valid_numeric_id_fidelity()
    numeric["physical_source_identity"] = "CONFIRMED"

    with pytest.raises(
        ValueError, match="source-native numeric ID verification report"
    ):
        validate_reports(
            audit,
            crossmatch,
            numeric,
            code_version=code_version,
        )
