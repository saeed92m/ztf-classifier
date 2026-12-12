from __future__ import annotations

import hashlib
import io
import json
import tarfile
from pathlib import Path

import pytest

from scripts.audit_alerce_reference_dataset import (
    EXPECTED_MEMBERS,
    _build_identity_sample,
    audit_archive,
    audit_rows,
    classify_external_identifier,
    reconstruct_model_input_features,
)


def test_external_identifier_format_audit_flags_only_potential_binary64_risk():
    scientific = classify_external_identifier("4.3025732407413586e+18")
    decimal = classify_external_identifier("1138071060852.0")
    text_identifier = classify_external_identifier("SN 2019abc")
    large_integer = classify_external_identifier("1001188972989743616")
    blank = classify_external_identifier("")

    assert scientific["format"] == "scientific_notation"
    assert scientific["potential_binary64_precision_risk"] is True
    assert decimal["format"] == "decimal_notation"
    assert decimal["potential_binary64_precision_risk"] is False
    assert text_identifier["format"] == "non_numeric"
    assert text_identifier["potential_binary64_precision_risk"] is False
    assert large_integer["format"] == "integer_notation"
    assert large_integer["potential_binary64_precision_risk"] is True
    assert blank["format"] == "blank"


def test_audit_rows_preserves_numeric_identifier_tokens_and_reports_source_risk():
    rows = [
        {
            "oid": "1001",
            "classALeRCE": "AGN",
            "source": "GAIA",
            "id_source": "4.3025732407413586e+18",
        },
        {
            "oid": "1002",
            "classALeRCE": "AGN",
            "source": "GAIA",
            "id_source": "4.3025732407413586e+18",
        },
        {
            "oid": "1003",
            "classALeRCE": "AGN",
            "source": "CRTS",
            "id_source": "1138071060852.0",
        },
        {
            "oid": "1004",
            "classALeRCE": "AGN",
            "source": "TNS",
            "id_source": "SN 2019abc",
        },
    ]
    result = audit_rows(
        rows,
        ["oid", "classALeRCE", "source", "id_source"],
    )

    risk = result["numeric_id_format_audit"]
    assert risk["status"] == "UNVERIFIED"
    assert risk["row_counts_by_format"] == {
        "decimal_notation": 1,
        "non_numeric": 1,
        "scientific_notation": 2,
    }
    assert risk["potential_binary64_precision_risk_rows_by_source"] == {
        "GAIA": 2,
    }
    assert risk["precision_loss_confirmed"] is False
    assert risk["source_native_fidelity_verified"] is False
    assert result["id_source_counts"]["4.3025732407413586e+18"] == 2
    assert (
        result["source_id_pair_crosswalk"]["split_key_approval"]
        == "NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY"
    )


def test_audit_rows_counts_unique_ids_and_duplicate_label_conflicts():
    rows = [
        {"oid": "1001", "class": "AGN", "catalog": "SIMBAD"},
        {"oid": "1002", "class": "SNIa", "catalog": "TNS"},
        {"oid": "1002", "class": "SNII", "catalog": "TNS"},
        {"oid": "", "class": "AGN", "catalog": ""},
    ]
    result = audit_rows(rows, ["oid", "class", "catalog"])

    assert result["row_count"] == 4
    assert result["unique_nonempty_object_ids"] == 2
    assert result["null_object_id_rows"] == 1
    assert result["duplicate_object_id_groups"] == 1
    assert result["duplicate_object_id_excess_rows"] == 1
    assert result["conflicting_label_object_ids"] == 1
    assert result["null_label_rows"] == 0
    assert result["class_counts"] == {"AGN": 2, "SNIa": 1, "SNII": 1}
    assert result["non_numeric_object_id_rows"] == 0


def test_audit_rows_preserves_source_native_taxonomy_without_mapping():
    result = audit_rows(
        [{"oid": "123", "class": "SOURCE_NATIVE_LABEL"}],
        ["oid", "class"],
    )

    assert result["observed_class_count"] == 1
    assert result["class_counts"] == {"SOURCE_NATIVE_LABEL": 1}


def test_audit_rows_reads_published_alerce_label_column():
    result = audit_rows(
        [
            {"oid": "123", "classALeRCE": "AGN"},
            {"oid": "456", "classALeRCE": "SNIa"},
        ],
        ["oid", "classALeRCE"],
    )

    assert result["label_column"] == "classALeRCE"
    assert result["class_counts"] == {"AGN": 1, "SNIa": 1}


def test_identity_sample_is_deterministic_and_stratified():
    candidates = {}
    for class_index in range(15):
        class_name = f"CLASS_{class_index:02d}"
        candidates[class_name] = []
        for object_index in range(8):
            oid = f"ZTFJ{class_index:02d}{object_index:03d}"
            candidates[class_name].append(
                {
                    "oid": oid,
                    "classALeRCE": class_name,
                    "ra": float(class_index * 10 + object_index),
                    "dec": float(object_index),
                    "source": "TEST",
                    "id_source": f"source-{class_index}",
                    "selection_hash": hashlib.sha256(
                        f"20261202|{oid}".encode()
                    ).hexdigest(),
                }
            )

    kwargs = {
        "valid_coordinate_rows": 120,
        "invalid_coordinate_rows": 0,
        "invalid_coordinates_by_class": {},
    }
    first = _build_identity_sample(candidates, **kwargs)
    second = _build_identity_sample(candidates, **kwargs)

    assert first["status"] == "READY"
    assert first["sample_size"] == 100
    assert first["sample_sha256"] == second["sample_sha256"]
    assert len({item["oid"] for item in first["objects"]}) == 100
    assert sorted(first["sample_class_counts"].values()) == [6] * 5 + [7] * 10
    assert all(item["source"] and item["id_source"] for item in first["objects"])


def test_identity_sample_fails_closed_when_a_class_has_too_few_valid_rows():
    candidates = {
        "CLASS_A": [
            {
                "oid": f"A{index}",
                "classALeRCE": "CLASS_A",
                "ra": 1.0,
                "dec": 1.0,
                "source": "TEST",
                "id_source": "TEST",
                "selection_hash": f"{index:064x}",
            }
            for index in range(5)
        ]
    }
    result = _build_identity_sample(
        candidates,
        valid_coordinate_rows=5,
        invalid_coordinate_rows=0,
        invalid_coordinates_by_class={},
    )
    assert result["status"] == "NOT_POSSIBLE"
    assert result["insufficient_valid_rows_by_class"] == {"CLASS_A": 5}


def test_audit_rows_builds_fixed_stratified_identity_sample():
    rows = []
    for class_index in range(15):
        for object_index in range(8):
            oid = f"ZTFJ{class_index:02d}{object_index:03d}"
            rows.append(
                {
                    "oid": oid,
                    "classALeRCE": f"CLASS_{class_index:02d}",
                    "ra": str(class_index * 10 + object_index),
                    "dec": str(object_index),
                    "source": "TEST",
                    "id_source": f"CAT-{class_index}",
                }
            )

    result = audit_rows(
        rows,
        ["oid", "classALeRCE", "ra", "dec", "source", "id_source"],
    )
    sample = result["identity_sample"]

    assert sample["status"] == "READY"
    assert sample["sample_size"] == 100
    assert sample["coordinate_unit"] == "degrees"
    assert sample["sample_role"].startswith("diagnostic positional-association pilot")
    assert sorted(sample["sample_class_counts"].values()) == [6] * 5 + [7] * 10
    assert len({item["oid"] for item in sample["objects"]}) == 100
    assert result["source_counts"] == {"TEST": 120}
    assert result["blank_source_rows"] == 0
    assert result["blank_id_source_rows"] == 0
    assert result["id_source_counts"] == {
        f"CAT-{class_index}": 8 for class_index in range(15)
    }


def test_source_native_string_oid_is_preserved_not_rejected():
    result = audit_rows(
        [{"oid": "ZTFJ123456", "classALeRCE": "AGN"}],
        ["oid", "classALeRCE"],
    )

    assert result["unique_nonempty_object_ids"] == 1
    assert result["non_numeric_object_id_rows"] == 1
    assert result["class_counts"] == {"AGN": 1}


def test_audit_rows_fails_closed_when_required_columns_are_missing():
    with pytest.raises(ValueError, match="Required columns missing"):
        audit_rows([{"source_id": "1", "label": "AGN"}], ["source_id", "label"])


def _write_member(archive: tarfile.TarFile, name: str, payload: bytes) -> None:
    info = tarfile.TarInfo(name)
    info.size = len(payload)
    archive.addfile(info, io.BytesIO(payload))


def test_alerce_training_source_config_is_pinned_and_not_approved_for_training():
    root = Path(__file__).resolve().parents[2]
    config_path = root / "configs/benchmarks/alerce_reference_frozen_20200609.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    training_code = config["training_code"]

    assert training_code["repository_commit_sha"] == (
        "6142723aeb886d3adfeccf132c62e9c23ac75bdf"
    )
    assert training_code["notebook_git_blob_sha"] == (
        "defeae12ab7094c343894714222f67b51c0c8385"
    )
    assert len(training_code["excluded_columns"]) == 29
    assert training_code["additional_dropped_columns"] == ["Mean_1", "Mean_2"]
    assert training_code["paper_feature_count"] == 152
    assert (
        training_code["algorithm"] == "imbalanced-learn BalancedRandomForestClassifier"
    )
    assert training_code["split_policy"]["random_state"] is None
    assert training_code["training_approval"] == "NOT_GRANTED"


def test_reconstructs_published_model_features_from_pinned_selection_rules():
    training_code = {
        "repository": "https://github.com/alercebroker/light_curve_classifier_SanchezSaez_2020",
        "repository_commit_sha": "a" * 40,
        "notebook_path": "training.ipynb",
        "notebook_git_blob_sha": "b" * 40,
        "license": "MIT",
        "paper_reference": "arXiv:2008.03311",
        "paper_feature_count": 2,
        "excluded_columns": ["drop_a"],
        "additional_dropped_columns": ["Mean_1", "Mean_2"],
        "baseline_feature_manifest": "baseline.json",
        "notebook_execution_reproduced": False,
        "training_approval": "NOT_GRANTED",
        "algorithm": "BalancedRandomForestClassifier",
        "estimators_per_hierarchical_component": 500,
        "hierarchical_model_components": [
            "root",
            "Periodic",
            "Stochastic",
            "Transient",
        ],
        "notebook_reporting_label_order": ["A", "B"],
        "model_probability_order_source": "estimator.classes_",
        "split_policy": {"test_size": 0.2, "random_state": None},
        "feature_grouping": {
            "published_ztf_feature_count": 1,
            "inferred_external_or_metadata_feature_names": ["keep_b"],
            "basis": "test fixture",
            "validation_status": "SOURCE_NAME_INFERRED_NOT_INDEPENDENTLY_VALIDATED",
        },
    }
    result = reconstruct_model_input_features(
        ["oid", "drop_a", "Mean_1", "Mean_2", "keep_a", "keep_b"],
        training_code,
        ["keep_a", "baseline_only"],
    )

    assert result["status"] == "RECONSTRUCTED_SOURCE_LEVEL"
    assert result["model_input_feature_count"] == 2
    assert result["model_input_feature_columns"] == ["keep_a", "keep_b"]
    assert result["exact_name_overlap_with_v0_2"] == ["keep_a"]
    assert result["feature_grouping"]["inferred_external_features_present"] is True
    assert (
        result["feature_grouping"]["inferred_external_or_metadata_feature_count"] == 1
    )
    assert result["notebook_execution_reproduced"] is False
    assert result["training_approval"] == "NOT_GRANTED"
    assert result["training_algorithm"] == "BalancedRandomForestClassifier"
    assert result["split_policy"]["random_state"] is None
    assert result["notebook_reporting_label_order"] == ["A", "B"]
    assert result["model_probability_order_source"] == "estimator.classes_"


def test_model_feature_reconstruction_fails_closed_when_exclusion_columns_are_missing():
    result = reconstruct_model_input_features(
        ["oid", "keep"],
        {
            "paper_feature_count": 1,
            "excluded_columns": ["required_but_missing"],
            "additional_dropped_columns": [],
        },
    )

    assert result["status"] == "NOT_POSSIBLE"
    assert result["missing_columns"] == ["required_but_missing"]


def test_audit_archive_streams_labelled_csv_and_records_hash(tmp_path: Path):
    archive_path = tmp_path / "fixture.tar.gz"
    labelled = b"oid,class,catalog\n123,AGN,SIMBAD\n456,SNIa,TNS\n"
    with tarfile.open(archive_path, "w:gz") as archive:
        _write_member(
            archive,
            "dataset/labeled_set_lc_classifier_SanchezSaez_2020.csv",
            labelled,
        )
        _write_member(
            archive,
            "dataset/features_for_lc_classifier_20200609.csv",
            b"oid,feature\n123,0.1\n789,0.2\n",
        )
        _write_member(
            archive,
            "dataset/ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv",
            b"oid,prediction\n999,AGN\n",
        )

    result = audit_archive(archive_path)

    assert set(result["archive_members"]) == EXPECTED_MEMBERS
    assert result["labelled_set"]["row_count"] == 2
    assert result["labelled_set"]["unique_nonempty_object_ids"] == 2
    assert (
        result["other_archive_csvs"]["features_for_lc_classifier_20200609.csv"][
            "row_count"
        ]
        == 2
    )
    assert (
        result["identifier_crosswalks"]["labelled_to_features"]["intersection_ids"] == 1
    )
    assert (
        result["identifier_crosswalks"]["labelled_to_features"][
            "left_ids_missing_from_right"
        ]
        == 1
    )
    assert (
        result["identifier_crosswalks"]["labelled_to_unlabeled_outputs"][
            "intersection_ids"
        ]
        == 0
    )
    assert result["archive"]["actual_md5"]
    assert result["archive"]["sha256"]
    assert result["archive"]["md5_match"] is False
    assert result["disposition"] == "FAIL_ARCHIVE_HASH"
    assert result["scientific_interpretation"]["training_approval"] == "NOT_GRANTED"
    assert result["published_model_feature_schema"]["status"] == "NOT_POSSIBLE"
    assert (
        result["population_overlap_interpretation"]["status"]
        == "PARTIAL_OR_UNAVAILABLE_CROSSWALK"
    )
    assert result["license"] == "CC BY 4.0"
    assert result["license_url"] == "https://creativecommons.org/licenses/by/4.0/"
    assert result["license_evidence"]["record_version"] == "v1"
    assert "not invalid" in result["object_id_format_note"]


def test_audit_rows_tracks_namespaced_source_id_pairs_and_conflicts():
    rows = [
        {"oid": "1001", "classALeRCE": "AGN", "source": "SIMBAD", "id_source": "A"},
        {"oid": "1002", "classALeRCE": "AGN", "source": "SIMBAD", "id_source": "A"},
        {"oid": "1003", "classALeRCE": "SNIa", "source": "TNS", "id_source": "A"},
        {"oid": "1004", "classALeRCE": "SNII", "source": "SIMBAD", "id_source": "B"},
        {"oid": "1004", "classALeRCE": "SNII", "source": "TNS", "id_source": "C"},
        {"oid": "1005", "classALeRCE": "SNIa", "source": "SIMBAD", "id_source": "B"},
        {"oid": "1006", "classALeRCE": "AGN", "source": "", "id_source": "D"},
        {"oid": "1007", "classALeRCE": "AGN", "source": "SIMBAD", "id_source": ""},
    ]
    result = audit_rows(
        rows,
        ["oid", "classALeRCE", "source", "id_source"],
    )
    crosswalk = result["source_id_pair_crosswalk"]

    assert crosswalk["namespace_field"] == "source"
    assert crosswalk["identifier_field"] == "id_source"
    assert crosswalk["unique_nonempty_source_id_pairs"] == 4
    assert crosswalk["source_id_pairs_with_multiple_alerce_oids"] == 2
    assert crosswalk["source_id_pairs_with_multiple_classes"] == 1
    assert crosswalk["alerce_oids_with_multiple_source_id_pairs"] == 1
    assert "not proof" in crosswalk["interpretation"]


def test_textual_identifier_candidate_excludes_numeric_tokens_and_stays_unapproved():
    rows = [
        {
            "oid": "1001",
            "classALeRCE": "CLASS_A",
            "source": "ASASSN",
            "id_source": "ASASSN-V J000100.39+602645.5",
        },
        {
            "oid": "1002",
            "classALeRCE": "CLASS_A",
            "source": "ASASSN",
            "id_source": "ASASSN-V J000100.39+602645.5",
        },
        {
            "oid": "1003",
            "classALeRCE": "CLASS_A",
            "source": "GAIADR2VS",
            "id_source": "1.0011889729897435e+18",
        },
        {
            "oid": "2001",
            "classALeRCE": "CLASS_B",
            "source": "TNS",
            "id_source": "SN 2020abc",
        },
        {
            "oid": "2002",
            "classALeRCE": "CLASS_B",
            "source": "Oh2015",
            "id_source": "5.8772830963210657e+17",
        },
    ]
    result = audit_rows(
        rows,
        ["oid", "classALeRCE", "source", "id_source"],
    )

    candidate = result["textual_identifier_candidate"]

    assert candidate["row_count"] == 3
    assert candidate["unique_oids"] == 3
    assert candidate["unique_source_id_pairs"] == 2
    assert candidate["rows_by_class"] == {"CLASS_A": 2, "CLASS_B": 1}
    assert candidate["groups_by_class"] == {"CLASS_A": 1, "CLASS_B": 1}
    assert candidate["groups_with_multiple_oids"] == 1
    assert candidate["observed_class_count"] == 2
    assert candidate["source_native_fidelity_verified"] is False
    assert candidate["physical_identity_verified"] is False
    assert candidate["split_key_approval"] == "NOT_APPROVED"
    assert candidate["cohort_approval"] == "NOT_APPROVED"
    assert result["identifier_format_by_class"] == {
        "CLASS_A": {"non_numeric": 2, "scientific_notation": 1},
        "CLASS_B": {"non_numeric": 1, "scientific_notation": 1},
    }


def test_source_group_diagnostics_support_group_split_planning_without_identity_claims():
    rows = [
        {"oid": "1001", "classALeRCE": "RR", "source": "ASASSN", "id_source": "x"},
        {"oid": "1002", "classALeRCE": "RR", "source": "ASASSN", "id_source": "x"},
        {"oid": "1003", "classALeRCE": "RR", "source": "ASASSN", "id_source": "y"},
        {"oid": "2001", "classALeRCE": "SN", "source": "TNS", "id_source": "z"},
        {"oid": "2002", "classALeRCE": "SN", "source": "TNS", "id_source": "z"},
        {"oid": "2003", "classALeRCE": "SN", "source": "TNS", "id_source": "w"},
    ]
    result = audit_rows(
        rows,
        ["oid", "classALeRCE", "source", "id_source"],
    )

    grouping = result["source_grouping_diagnostics"]

    assert grouping["group_key"] == ["source", "id_source"]
    assert grouping["unique_groups"] == 4
    assert grouping["groups_by_class"] == {"RR": 2, "SN": 2}
    assert grouping["group_size_distribution_oids_per_group"] == {"1": 2, "2": 2}
    assert grouping["groups_with_multiple_oids"] == 2
    assert grouping["groups_with_conflicting_labels"] == 0
    assert grouping["oids_with_multiple_groups"] == 0
    assert grouping["minimum_groups_per_class"] == 2
    assert grouping["max_folds_by_group_count_only"] == 2
    assert "not proof of physical-source identity" in grouping["interpretation"]
    assert "not approved as a split key" in grouping["interpretation"]
