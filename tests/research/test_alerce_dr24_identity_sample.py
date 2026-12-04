from __future__ import annotations

import hashlib
import json

import pytest

from scripts.audit_alerce_dr24_identity_sample import (
    CrossmatchAuditError,
    _angular_separation_arcsec,
    _candidate_record,
    _classify_candidate_distances,
    _sample_from_audit,
)


@pytest.mark.parametrize(
    ("distances", "expected"),
    [
        ([], "NO_CANDIDATE_WITHIN_10ARCSEC"),
        ([0.2], "SINGLE_WITHIN_1ARCSEC"),
        ([0.2, 0.8], "MULTIPLE_WITHIN_1ARCSEC"),
        ([2.0], "SINGLE_WITHIN_10ARCSEC_ONLY"),
        ([2.0, 8.0], "AMBIGUOUS_WITHIN_10ARCSEC"),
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
    from types import SimpleNamespace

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
        {"oid": 123456789, "ra": 120.0, "dec": 30.0, "ngoodobsrel": 12},
    )

    assert candidate["oid"] == "ZTF18abc123"
    assert candidate["dr24_oid"] == "123456789"
    assert "alerce_oid" not in candidate
    assert candidate["source"] == "TEST"
    assert candidate["id_source"] == "TEST-001"
