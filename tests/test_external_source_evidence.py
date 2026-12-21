import pandas as pd
import pytest

from scripts.acquire_external_source_evidence import (
    SourceQueryError,
    _prepare_alerce_frame,
    _tap_query,
    _validate,
)


def test_external_source_validation_accepts_exact_sorted_subset():
    frame = pd.DataFrame(
        {
            "objectid": ["ZTF1", "ZTF2", "ZTF3"],
            "objra": [1.0, 2.0, 3.0],
            "objdec": [0.0, 1.0, 2.0],
            "nepochs": [10, 11, 12],
        }
    )
    _validate(frame, ["objectid", "objra", "objdec", "nepochs"], "objectid", 3)


@pytest.mark.parametrize(
    "frame, message",
    [
        (pd.DataFrame({"objectid": ["ZTF1", "ZTF1"]}), "duplicate"),
        (pd.DataFrame({"objectid": ["ZTF2", "ZTF1"]}), "not deterministically sorted"),
        (pd.DataFrame({"objectid": ["ZTF1"]}), "expected exactly"),
    ],
)
def test_external_source_validation_fails_closed(frame, message):
    with pytest.raises(SourceQueryError, match=message):
        _validate(frame, ["objectid"], "objectid", 2)


def test_alerce_preparation_deduplicates_versions_before_truncation():
    rows = [
        {
            "oid": "ZTF0002",
            "classifier_version": "2.0",
            "class_name": "A",
            "probability": 0.9,
            "classifier_name": "lc_classifier",
        },
        {
            "oid": "ZTF0001",
            "classifier_version": "2.0",
            "class_name": "B",
            "probability": 0.8,
            "classifier_name": "lc_classifier",
        },
        {
            "oid": "ZTF0001",
            "classifier_version": "1.0",
            "class_name": "B",
            "probability": 0.7,
            "classifier_name": "lc_classifier",
        },
        {
            "oid": "ZTF0003",
            "classifier_version": "1.0",
            "class_name": "C",
            "probability": 0.6,
            "classifier_name": "lc_classifier",
        },
    ]
    frame = pd.DataFrame(rows)
    expected = [
        "oid",
        "class_name",
        "probability",
        "classifier_name",
        "classifier_version",
    ]

    prepared = _prepare_alerce_frame(frame, expected, "oid", 3)

    assert prepared["oid"].tolist() == ["ZTF0001", "ZTF0002", "ZTF0003"]
    assert prepared.loc[0, "classifier_version"] == "2.0"



def test_alerce_internal_oid_is_preserved_as_string():
    frame = pd.DataFrame(
        {
            "oid": [36028933559736972, 36028933559736971],
            "class_name": ["CEP", "RSCVn"],
            "probability": [0.3, 0.4],
            "classifier_name": [
                "lc_classifier_BHRF_forced_phot",
                "lc_classifier_BHRF_forced_phot",
            ],
            "classifier_version": ["2.2.0", "2.2.0"],
        }
    )
    expected = [
        "oid",
        "class_name",
        "probability",
        "classifier_name",
        "classifier_version",
    ]

    prepared = _prepare_alerce_frame(frame, expected, "oid", 2)

    assert prepared["oid"].tolist() == [
        "36028933559736971",
        "36028933559736972",
    ]
    assert str(prepared["oid"].dtype) == "string"


def test_tap_query_persists_response_before_votable_validation(tmp_path, monkeypatch):
    class Response:
        status_code = 200
        content = b"not-a-votable"
        text = "not-a-votable"

    monkeypatch.setattr(
        "scripts.acquire_external_source_evidence.requests.post",
        lambda *args, **kwargs: Response(),
    )
    response_path = tmp_path / "evidence" / "response.vot"

    with pytest.raises(SourceQueryError, match="not a VOTable"):
        _tap_query(
            "https://tap.example.invalid/tap",
            "SELECT TOP 1 oid FROM alerce_tap.object",
            5.0,
            response_path=response_path,
        )

    assert response_path.read_bytes() == b"not-a-votable"


def test_alerce_registry_query_uses_current_ztf_multi_survey_schema():
    import json
    from pathlib import Path

    config = json.loads(
        Path("configs/benchmarks/alerce_reference.json").read_text(encoding="utf-8")
    )
    query = " ".join(config["input_contract"]["query"].lower().split())
    query_manifest = config["input_contract"]["query_manifest"]

    assert "from alerce_tap.probability as p" in query
    assert "join alerce_tap.classifier as c" in query
    assert "join alerce_tap.taxonomy as t" in query
    assert "p.sid = 0" in query
    assert "p.classifier_id = 5" in query
    assert "p.ranking = 1" in query
    assert query_manifest["classifier_name"] == "lc_classifier_BHRF_forced_phot"
    assert query_manifest["classifier_version"] == "2.2.0"
    assert query_manifest["source_id_namespace"].startswith(
        "ALeRCE multi-survey internal"
    )
    assert query_manifest["identity_mapping_to_dr24"].startswith("NOT_ESTABLISHED")
