from __future__ import annotations

import hashlib
import json

import numpy as np
from fastapi.testclient import TestClient

from ztf_classifier.api.app import create_app
from ztf_classifier.api.config import ApiSettings


class FakeDR24ObservationService:
    def __init__(self) -> None:
        self.requested: list[int] = []
        self.alerce_calls = 0

    def get_dr24_native_lightcurve(self, objectid: int) -> dict[str, object]:
        self.requested.append(objectid)
        if objectid != 12345:
            return {
                "schema_version": "ztf-dr24-native-lightcurve-v1",
                "records": [],
                "provenance": {
                    "source": "IRSA ZTF DR24 Lightcurves HATS",
                    "release": "DR24",
                    "missing_oids": [objectid],
                },
            }
        epochs = [
            {
                "hmjd": 60000.0 + index * 0.1,
                "mag": 19.0 + 0.2 * np.sin(2.0 * np.pi * index / 10.0),
                "magerr": 0.05,
                "clrcoeff": 0.1,
                "catflags": 1 if index == 0 else 0,
            }
            for index in range(40)
        ]
        return {
            "schema_version": "ztf-dr24-native-lightcurve-v1",
            "records": [
                {
                    "objectid": objectid,
                    "filterid": 1,
                    "fieldid": 123,
                    "rcid": 7,
                    "objra": 123.4,
                    "objdec": -20.5,
                    "catalog_nepochs": len(epochs),
                    "epochs": epochs,
                    "payload_sha256": "a" * 64,
                }
            ],
            "provenance": {
                "source": "IRSA ZTF DR24 Lightcurves HATS",
                "release": "DR24",
                "requested_oids": [objectid],
                "returned_oids": [objectid],
                "missing_oids": [],
                "payload_sha256": {str(objectid): "a" * 64},
                "limitations": [
                    "Raw acquisition only; no production feature normalization.",
                    "HMJD is not relabeled as MJD.",
                    "At acquisition, no catflags mask is applied; any feature-analysis quality selection is reported separately in feature diagnostics. No color correction is applied.",
                    "No physical-source identity is inferred across OIDs.",
                    "Missing OIDs are reported and are not replaced by another source.",
                ],
            },
        }

    def get_observations(self, oid: str, *, survey: str = "ztf"):
        self.alerce_calls += 1
        raise AssertionError("DR24 feature analysis must not fall back to ALeRCE")


def test_dr24_feature_endpoint_runs_source_native_analysis_without_model() -> None:
    service = FakeDR24ObservationService()
    client = TestClient(
        create_app(
            ApiSettings(),
            observation_service=service,  # type: ignore[arg-type]
        )
    )

    response = client.post(
        "/v1/dr24/objects/12345/features",
        params={"quality_policy": "strict_clean"},
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["schema_version"] == "ztf-dr24-feature-analysis-response-v2"
    assert payload["source"] == "IRSA ZTF DR24 Lightcurves HATS"
    assert payload["release"] == "DR24"
    assert payload["objectid"] == 12345
    assert payload["filterid"] == 1
    assert payload["raw_epoch_count"] == 40
    assert payload["selected_epoch_count"] == 39
    assert payload["feature_schema_version"] == "ztf-dr24-native-feature-v1"
    assert payload["features"]["g_n_obs"] == 39.0
    assert payload["features"]["r_n_obs"] is None
    assert payload["classification_status"] == "NOT_EVALUATED"
    assert payload["runtime_provenance"]["python_version"]
    assert payload["runtime_provenance"]["platform"]
    assert "processor" in payload["runtime_provenance"]
    assert payload["runtime_provenance"]["packages"]["numpy"]
    assert payload["runtime_provenance"]["packages"]["pandas"]
    assert payload["runtime_provenance"]["packages"]["scipy"]
    assert payload["runtime_provenance"]["packages"]["astropy"]
    assert payload["diagnostics"]["time_conversion_applied"] is False
    assert payload["diagnostics"]["color_correction_applied"] is False
    assert payload["diagnostics"]["quality_definition"] == "catflags == 0"
    assert payload["diagnostics"]["grouping_applied"] is False
    assert (
        "At acquisition, no catflags mask is applied"
        in payload["observation_provenance"]["limitations"][2]
    )
    assert (
        "feature-analysis quality selection is reported separately"
        in payload["observation_provenance"]["limitations"][2]
    )
    assert len(payload["feature_provenance"]["input_observation_sha256"]) == 64
    assert payload["feature_provenance"]["parameters"]["min_basic_observations"] == 10
    assert (
        payload["feature_provenance"]["parameters"]["min_periodicity_observations"]
        == 30
    )
    assert payload["feature_provenance"]["parameters"]["time_column"] == "hmjd"
    assert payload["feature_provenance"]["parameters"]["qc_policy_id"] == (
        "ztf-dr24-feature-eligibility-v1"
    )
    assert payload["feature_provenance"]["parameters"]["source"] == (
        "IRSA ZTF DR24 Lightcurves HATS"
    )
    assert payload["diagnostics"]["feature_count"] == 56
    assert len(payload["diagnostics"]["feature_order_sha256"]) == 64
    output_manifest = {
        "feature_schema_version": payload["feature_provenance"][
            "feature_schema_version"
        ],
        "input_observation_sha256": payload["feature_provenance"][
            "input_observation_sha256"
        ],
        "feature_order_sha256": payload["diagnostics"]["feature_order_sha256"],
        "parameters": payload["feature_provenance"]["parameters"],
        "features": payload["features"],
    }
    expected_output_sha256 = hashlib.sha256(
        json.dumps(
            output_manifest,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()
    assert payload["feature_provenance"]["feature_output_sha256"] == (
        expected_output_sha256
    )
    assert service.requested == [12345]
    assert service.alerce_calls == 0


def test_dr24_feature_endpoint_keeps_missing_oids_explicit() -> None:
    service = FakeDR24ObservationService()
    client = TestClient(
        create_app(
            ApiSettings(),
            observation_service=service,  # type: ignore[arg-type]
        )
    )

    response = client.post("/v1/dr24/objects/99999/features")

    assert response.status_code == 404
    assert response.json()["code"] == "dr24_object_not_found"
    assert service.alerce_calls == 0


def test_dr24_feature_endpoint_rejects_unknown_quality_policy() -> None:
    service = FakeDR24ObservationService()
    client = TestClient(
        create_app(
            ApiSettings(),
            observation_service=service,  # type: ignore[arg-type]
        )
    )

    response = client.post(
        "/v1/dr24/objects/12345/features",
        params={"quality_policy": "silent_default"},
    )

    assert response.status_code == 422
    assert response.json()["code"] == "request_validation_failed"
    assert service.alerce_calls == 0


def test_generic_alerce_analysis_routes_reject_dr24_backend_without_fallback() -> None:
    service = FakeDR24ObservationService()
    client = TestClient(
        create_app(
            ApiSettings(),
            observation_service=service,  # type: ignore[arg-type]
        )
    )

    synchronous = client.post(
        "/v1/objects/ZTF17test/analysis",
        json={"feature_backend": "dr24_native"},
    )
    queued = client.post(
        "/v1/objects/ZTF17test/jobs",
        json={"feature_backend": "dr24_native"},
    )

    assert synchronous.status_code == 422
    assert synchronous.json()["code"] == "feature_backend_source_mismatch"
    assert queued.status_code == 422
    assert queued.json()["code"] == "feature_backend_source_mismatch"
    assert service.alerce_calls == 0
    assert service.requested == []


def test_dr24_feature_endpoint_preserves_selected_quality_policy() -> None:
    service = FakeDR24ObservationService()
    client = TestClient(
        create_app(
            ApiSettings(),
            observation_service=service,  # type: ignore[arg-type]
        )
    )

    response = client.post(
        "/v1/dr24/objects/12345/features",
        params={"quality_policy": "likely_usable"},
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["diagnostics"]["quality_policy"] == "likely_usable"
    assert payload["feature_provenance"]["parameters"]["quality_policy"] == (
        "likely_usable"
    )
    assert service.requested == [12345]
    assert service.alerce_calls == 0
