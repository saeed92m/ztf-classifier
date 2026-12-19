from __future__ import annotations

import hashlib
import json
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.audit_alerce_dr24_identity_sample import (
    CrossmatchAuditError,
    _angular_separation_arcsec,
    _candidate_record,
    _classify_candidate_distances,
    _sample_from_audit,
    _sha256_json,
    run_crossmatch,
)


@pytest.mark.parametrize(
    ("distances", "expected"),
    [
        ([], "NO_DR24_OID_WITHIN_10ARCSEC"),
        ([0.2], "SINGLE_DR24_OID_WITHIN_1ARCSEC"),
        ([0.2, 0.8], "MULTIPLE_DR24_OIDS_WITHIN_1ARCSEC"),
        ([2.0], "SINGLE_DR24_OID_WITHIN_10ARCSEC_ONLY"),
        ([2.0, 8.0], "MULTIPLE_DR24_OIDS_WITHIN_10ARCSEC_ONLY"),
    ],
)
def test_candidate_distance_classification(distances, expected):
    assert _classify_candidate_distances(distances) == expected


def test_angular_separation_handles_ra_wrap_and_small_angles():
    assert _angular_separation_arcsec(0.0, 0.0, 0.0, 0.0) == 0.0
    separation = _angular_separation_arcsec(359.999, 0.0, 0.001, 0.0)
    assert separation == pytest.approx(7.2, abs=1e-6)


def _sample_payload():
    objects = [
        {
            "oid": f"ZTFJ{index:06d}",
            "classALeRCE": "AGN",
            "ra": float(index),
            "dec": 1.0,
            "source": "TEST",
            "id_source": f"TEST-{index}",
            "selection_hash": hashlib.sha256(str(index).encode()).hexdigest(),
        }
        for index in range(100)
    ]
    canonical = json.dumps(objects, sort_keys=True, separators=(",", ":")).encode()
    return {
        "labelled_set": {
            "identity_sample": {
                "status": "READY",
                "sample_sha256": hashlib.sha256(canonical).hexdigest(),
                "objects": objects,
            }
        }
    }


def test_sample_from_audit_checks_hash_and_preserves_provenance_fields():
    frame, digest = _sample_from_audit(_sample_payload())

    assert len(frame) == 100
    assert frame["oid"].is_unique
    assert {"classALeRCE", "ra", "dec", "source", "id_source"}.issubset(frame.columns)
    assert (
        digest
        == hashlib.sha256(
            json.dumps(
                _sample_payload()["labelled_set"]["identity_sample"]["objects"],
                sort_keys=True,
                separators=(",", ":"),
            ).encode()
        ).hexdigest()
    )


def test_sample_from_audit_rejects_hash_mismatch():
    payload = _sample_payload()
    payload["labelled_set"]["identity_sample"]["sample_sha256"] = "0" * 64

    with pytest.raises(CrossmatchAuditError, match="SHA-256"):
        _sample_from_audit(payload)


def test_candidate_record_preserves_both_source_identifiers():
    sample_row = SimpleNamespace(
        oid="ZTF18abc123",
        classALeRCE="AGN",
        ra=120.0,
        dec=30.0,
        source="TEST",
        id_source="TEST-001",
    )
    candidate = _candidate_record(
        sample_row,
        {
            "oid": 123456789,
            "ra": 120.0,
            "dec": 30.0,
            "filtercode": "zg",
            "fid": 1,
            "field": 123,
            "ccdid": 4,
            "ngoodobsrel": 12,
        },
    )

    assert candidate["oid"] == "ZTF18abc123"
    assert candidate["dr24_oid"] == "123456789"
    assert "alerce_oid" not in candidate
    assert candidate["source"] == "TEST"
    assert candidate["id_source"] == "TEST-001"
    assert candidate["filtercode"] == "zg"
    assert candidate["fid"] == 1
    assert candidate["field"] == 123
    assert candidate["ccdid"] == 4


def test_run_crossmatch_emits_validator_compatible_schema(tmp_path, monkeypatch):
    """Keep generator output aligned with the fail-closed evidence validator."""
    payload = _sample_payload()
    audit_path = tmp_path / "audit.json"
    output_path = tmp_path / "crossmatch.json"
    audit_path.write_text(json.dumps(payload), encoding="utf-8")

    registry_path = tmp_path / "configs" / "benchmarks"
    registry_path.mkdir(parents=True)
    (registry_path / "ztf_dr24_source_subset.json").write_text(
        json.dumps(
            {
                "input_contract": {
                    "query": {
                        "bucket": "test-bucket",
                        "objects_prefix": "test-prefix",
                        "release": "DR24",
                        "release_date": "2026-01-22",
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    class FakeCatalog:
        def cone_search(self, ra, dec, radius_arcsec, fine):
            assert radius_arcsec == 10.0
            assert fine is True
            frame = pd.DataFrame(
                [
                    {
                        "oid": 987654321,
                        "ra": ra,
                        "dec": dec,
                        "filtercode": "zg",
                        "fid": 1,
                        "field": 123,
                        "ccdid": 4,
                        "ngoodobsrel": 42,
                    }
                ]
            )
            return SimpleNamespace(compute=lambda progress_bar=False: frame)

    fake_lsdb = SimpleNamespace(open_catalog=lambda *args, **kwargs: FakeCatalog())
    monkeypatch.setitem(__import__("sys").modules, "lsdb", fake_lsdb)
    monkeypatch.setattr(
        "scripts.audit_alerce_dr24_identity_sample.version",
        lambda _name: "0.11.1",
    )

    result = run_crossmatch(
        audit_path,
        output_path,
        code_version="a" * 40,
    )

    expected_oids = {
        item["oid"] for item in payload["labelled_set"]["identity_sample"]["objects"]
    }
    assert {item["oid"] for item in result["per_object"]} == expected_oids
    assert all(
        item["identity_interpretation"]
        == "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY"
        for item in result["per_object"]
    )
    assert all(
        item["status"] == "SINGLE_DR24_OID_WITHIN_1ARCSEC"
        for item in result["per_object"]
    )
    assert all(item["oid"] in expected_oids for item in result["candidate_rows"])
    assert all(item["filtercode"] == "zg" for item in result["candidate_rows"])
    assert all(item["fid"] == 1 for item in result["candidate_rows"])
    assert all(item["field"] == 123 for item in result["candidate_rows"])
    assert all(item["ccdid"] == 4 for item in result["candidate_rows"])
    assert all(
        item["field_ccd_pairs_within_1arcsec"] == [{"field": 123, "ccdid": 4}]
        for item in result["per_object"]
    )
    assert result["matching"]["epoch_propagation_applied"] is False
    assert result["matching"]["source_level_grouping_status"].startswith(
        "NOT_ESTABLISHED"
    )
    assert all(
        item["source_level_identity_status"] == "NOT_ESTABLISHED"
        for item in result["per_object"]
    )
    assert all(
        item["candidate_oid_count_by_filter_within_1arcsec"] == {"zg": 1}
        for item in result["per_object"]
    )
    assert (
        result["matching"]["identity_interpretation"]
        == "POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY"
    )
    assert result["summary"]["objects_with_dr24_oids_within_1arcsec"] == 100
    assert result["summary"]["objects_without_dr24_oids_within_10arcsec"] == 0
    assert output_path.is_file()
    assert result["result_sha256"] == _sha256_json(
        {key: value for key, value in result.items() if key != "result_sha256"}
    )
