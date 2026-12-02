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


def _sha256_json(value: object) -> str:
    payload = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def validate_reports(
    audit: dict,
    crossmatch: dict,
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

    def require(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    require(archive.get("md5_match") is True, "frozen archive MD5 did not match")
    require(
        archive.get("actual_md5") == EXPECTED_ARCHIVE_MD5,
        "frozen archive actual MD5 differs from the pinned v1 archive",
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
        population.get("status")
        == "FULL_LABELLED_ID_COVERAGE_IN_BOTH_COMPANION_TABLES",
        "labelled OID crosswalk is not complete in both companion tables",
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
        feature_schema.get("notebook_execution_reproduced") is False,
        "source-level reconstruction must not be misreported as notebook execution",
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
    require(
        len(sample.get("sample_class_counts", {})) == EXPECTED_CLASS_COUNT,
        "fixed sample does not represent all 15 observed classes",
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
        summary.get("candidate_rows_within_10arcsec") == len(candidate_rows),
        "DR24 candidate row count does not match retained candidate records",
    )
    require(
        crossmatch.get("training_approval") == "NOT_GRANTED",
        "DR24 positional audit must not grant training approval",
    )
    for index, item in enumerate(per_object):
        require(
            item.get("identity_interpretation")
            == "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY",
            f"DR24 result {index} does not preserve positional-only interpretation",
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
        "dr24_candidate_rows_within_10arcsec": len(candidate_rows),
        "dr24_matched_objects_within_1arcsec": summary.get(
            "objects_with_candidates_within_1arcsec"
        ),
        "dr24_unmatched_objects_within_10arcsec": summary.get(
            "objects_without_candidates_within_10arcsec"
        ),
        "code_version": code_version,
        "limitations": [
            "The 100-object DR24 positional audit is diagnostic only.",
            "No positional match is treated as confirmed physical-source identity.",
            "No training approval is granted by this validator.",
            "The pinned ALeRCE training notebook was not executed.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit", required=True, type=Path)
    parser.add_argument("--crossmatch", required=True, type=Path)
    parser.add_argument("--code-version", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    crossmatch = json.loads(args.crossmatch.read_text(encoding="utf-8"))
    result = validate_reports(audit, crossmatch, code_version=args.code_version)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
