"""Live DR24 API smoke test; disabled in ordinary offline CI."""

from __future__ import annotations

import hashlib
import json
import math
import os
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from ztf_classifier.api.app import create_app
from ztf_classifier.api.config import ApiSettings
from ztf_classifier.application.observations import ObservationService
from ztf_classifier.io.dr24_lightcurve import DR24LightcurveBackend

# Pinned OIDs and a two-OID batch keep the live source request count deterministic.
EXPECTED = {
    264114400013085: {
        "filterid": 1,
        "fieldid": 264,
        "rcid": 55,
        "epochs": 78,
        "payload_sha256": "735ee15135670a1a28b03b76edfb394e9c0c193d528f3da56ebb593468baf2a0",
        "catflags": {"0": 71, "32768": 7},
    },
    264214400000912: {
        "filterid": 2,
        "fieldid": 264,
        "rcid": 55,
        "epochs": 123,
        "payload_sha256": "a37f6fa2ee91009805b6fab3a5563b793cba9e84f6a82ec333bae507442c70ae",
        "catflags": {"0": 115, "32768": 8},
    },
    278115200026587: {
        "filterid": 1,
        "fieldid": 278,
        "rcid": 57,
        "epochs": 216,
        "payload_sha256": "03d865e1ce0dc76c721eb09534f0441370c45d4fbb1fffb715e5433899d2ed5f",
        "catflags": {"0": 191, "32768": 25},
    },
}


BATCH_OIDS = (264114400013085, 264214400000912)


@pytest.mark.skipif(
    os.getenv("ZTF_DR24_LIVE_TEST") != "1",
    reason="Set ZTF_DR24_LIVE_TEST=1 to run the bounded live HATS integration test.",
)
def test_live_dr24_api_matches_verified_hats_payloads(tmp_path: Path) -> None:
    settings = ApiSettings(
        observation_cache_dir=tmp_path / "cache",
        job_store_path=tmp_path / "jobs.sqlite3",
        result_store_path=tmp_path / "results.sqlite3",
        application_state_path=tmp_path / "settings.json",
    )
    service = ObservationService(
        client=object(),
        cache_dir=settings.observation_cache_dir,
        dr24_backend=DR24LightcurveBackend(),
    )
    client = TestClient(create_app(settings, observation_service=service))

    objects: list[dict[str, object]] = []
    feature_objects: list[dict[str, object]] = []
    for objectid, expected in EXPECTED.items():
        response = client.get(f"/v1/dr24/objects/{objectid}/lightcurve")
        assert response.status_code == 200, response.text
        payload = response.json()
        assert payload["schema_version"] == "ztf-dr24-native-lightcurve-v1"
        assert payload["provenance"]["source"] == "IRSA ZTF DR24 Lightcurves HATS"
        assert payload["provenance"]["release"] == "DR24"
        assert payload["provenance"]["query"] == {
            "index": "objectid",
            "objectids": [objectid],
        }
        assert payload["provenance"]["missing_oids"] == []
        assert len(payload["records"]) == 1

        record = payload["records"][0]
        epochs = record["epochs"]
        assert record["objectid"] == objectid
        assert record["filterid"] == expected["filterid"]
        assert record["fieldid"] == expected["fieldid"]
        assert record["rcid"] == expected["rcid"]
        assert record["catalog_nepochs"] == expected["epochs"]
        assert len(epochs) == expected["epochs"]
        assert record["payload_sha256"] == expected["payload_sha256"]
        assert set(epochs[0]) == {"hmjd", "mag", "magerr", "clrcoeff", "catflags"}
        assert (
            dict(Counter(str(row["catflags"]) for row in epochs))
            == expected["catflags"]
        )
        assert all(row["hmjd"] is not None for row in epochs)
        assert all(row["mag"] is not None for row in epochs)
        assert all(row["magerr"] is not None and row["magerr"] > 0 for row in epochs)

        feature_response = client.post(
            f"/v1/dr24/objects/{objectid}/features",
            params={"quality_policy": "strict_clean"},
        )
        assert feature_response.status_code == 200, feature_response.text
        feature_payload = feature_response.json()
        band = "g" if expected["filterid"] == 1 else "r"
        other_band = "r" if band == "g" else "g"
        clean_epoch_count = expected["catflags"]["0"]
        assert feature_payload["feature_schema_version"] == "ztf-dr24-native-feature-v1"
        assert feature_payload["objectid"] == objectid
        assert feature_payload["classification_status"] == "NOT_EVALUATED"
        assert (
            feature_payload["diagnostics"]["policy_status"]
            == "EXPERIMENTAL_NOT_MODEL_APPROVED"
        )
        assert feature_payload["diagnostics"]["quality_definition"] == "catflags == 0"
        assert feature_payload["diagnostics"]["raw_epochs_deleted"] is False
        assert feature_payload["selected_epoch_count"] == clean_epoch_count
        assert feature_payload["features"][f"{band}_n_obs"] == float(clean_epoch_count)
        assert feature_payload["features"][f"{other_band}_n_obs"] is None

        # Independently recompute the basic photometric statistics from the
        # source-native epochs. This checks the live feature output against
        # direct NumPy calculations, not against the feature implementation.
        clean_records = [
            row
            for row in epochs
            if int(row["catflags"]) == 0
            and math.isfinite(float(row["hmjd"]))
            and math.isfinite(float(row["mag"]))
            and math.isfinite(float(row["magerr"]))
            and float(row["magerr"]) > 0
        ]
        assert len(clean_records) == clean_epoch_count
        magnitudes = np.asarray(
            [float(row["mag"]) for row in clean_records], dtype=np.float64
        )
        magnitude_errors = np.asarray(
            [float(row["magerr"]) for row in clean_records], dtype=np.float64
        )
        times = np.asarray(
            [float(row["hmjd"]) for row in clean_records], dtype=np.float64
        )
        median_magnitude = float(np.median(magnitudes))
        weights = 1.0 / np.square(magnitude_errors)
        weighted_mean = float(np.sum(weights * magnitudes) / np.sum(weights))
        residuals = magnitudes - weighted_mean
        expected_basic_features = {
            f"{band}_mean_native_mag": float(np.mean(magnitudes)),
            f"{band}_median_native_mag": median_magnitude,
            f"{band}_std_native_mag": float(np.std(magnitudes, ddof=1)),
            f"{band}_weighted_mean_native_mag": weighted_mean,
            f"{band}_mad_native_mag": float(
                np.median(np.abs(magnitudes - median_magnitude))
            ),
            f"{band}_amplitude_native_mag": float(
                np.max(magnitudes) - np.min(magnitudes)
            ),
            f"{band}_rms_native_mag": float(np.sqrt(np.mean(np.square(residuals)))),
            f"{band}_baseline_hmjd_days": float(np.max(times) - np.min(times)),
            f"{band}_n_obs": float(len(magnitudes)),
        }
        for feature_name, expected_value in expected_basic_features.items():
            assert feature_payload["features"][feature_name] == pytest.approx(
                expected_value, rel=0.0, abs=1e-10
            )
        assert feature_payload["diagnostics"]["quality_policy"] == "strict_clean"
        assert feature_payload["diagnostics"]["time_conversion_applied"] is False
        assert feature_payload["diagnostics"]["time_semantics"] == (
            "HMJD = HJD - 2400000.5; heliocentric-based exposure-midpoint time."
        )
        assert feature_payload["diagnostics"]["feature_count"] == 56
        assert feature_payload["diagnostics"]["single_oid_only"] is True
        assert feature_payload["diagnostics"]["color_correction_applied"] is False
        feature_names = feature_payload["diagnostics"]["feature_names"]
        assert len(feature_names) == 56
        assert list(feature_payload["features"]) == feature_names
        assert (
            feature_payload["diagnostics"]["feature_order_sha256"]
            == hashlib.sha256("\\n".join(feature_names).encode("utf-8")).hexdigest()
        )
        assert all(
            value is None or math.isfinite(value)
            for value in feature_payload["features"].values()
        )
        canonical_feature_manifest = {
            "feature_schema_version": feature_payload["feature_provenance"][
                "feature_schema_version"
            ],
            "input_observation_sha256": feature_payload["feature_provenance"][
                "input_observation_sha256"
            ],
            "feature_order_sha256": feature_payload["diagnostics"][
                "feature_order_sha256"
            ],
            "parameters": feature_payload["feature_provenance"]["parameters"],
            "features": feature_payload["features"],
        }
        expected_feature_hash = hashlib.sha256(
            json.dumps(
                canonical_feature_manifest,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
        ).hexdigest()
        assert (
            feature_payload["feature_provenance"]["feature_output_sha256"]
            == expected_feature_hash
        )
        assert feature_payload["diagnostics"]["grouping_applied"] is False
        assert feature_payload["diagnostics"]["raw_epochs_mutated"] is False
        feature_input_sha256 = feature_payload["feature_provenance"][
            "input_observation_sha256"
        ]
        feature_output_sha256 = feature_payload["feature_provenance"][
            "feature_output_sha256"
        ]
        assert len(feature_input_sha256) == 64
        assert len(feature_output_sha256) == 64
        assert (
            feature_payload["observation_provenance"]["payload_sha256"][str(objectid)]
            == expected["payload_sha256"]
        )
        feature_objects.append(
            {
                "objectid": objectid,
                "filterid": expected["filterid"],
                "quality_policy": "strict_clean",
                "selected_epoch_count": feature_payload["selected_epoch_count"],
                "feature_schema_version": feature_payload["feature_schema_version"],
                "feature_input_sha256": feature_input_sha256,
                "feature_output_sha256": feature_output_sha256,
                "source_payload_sha256": expected["payload_sha256"],
                "classification_status": feature_payload["classification_status"],
            }
        )

        objects.append(
            {
                "objectid": objectid,
                "filterid": record["filterid"],
                "fieldid": record["fieldid"],
                "rcid": record["rcid"],
                "catalog_nepochs": record["catalog_nepochs"],
                "returned_epochs": len(epochs),
                "payload_sha256": record["payload_sha256"],
                "expected_payload_sha256": expected["payload_sha256"],
                "payload_hash_match": True,
                "catflags_counts": expected["catflags"],
                "retrieved_at_utc": payload["provenance"]["retrieved_at_utc"],
            }
        )

    batch_oids = list(BATCH_OIDS)
    batch_response = client.post(
        "/v1/dr24/lightcurves",
        json={"objectids": batch_oids},
    )
    assert batch_response.status_code == 200, batch_response.text
    batch_payload = batch_response.json()
    assert batch_payload["provenance"]["requested_oids"] == batch_oids
    assert batch_payload["provenance"]["missing_oids"] == []
    batch_records = {
        int(record["objectid"]): record for record in batch_payload["records"]
    }
    assert set(batch_records) == set(batch_oids)
    for objectid in batch_oids:
        expected = EXPECTED[objectid]
        record = batch_records[objectid]
        assert record["payload_sha256"] == expected["payload_sha256"]
        assert len(record["epochs"]) == expected["epochs"]

    report = {
        "schema_version": "ztf-dr24-api-live-smoke-v1",
        "status": "PASS",
        "code_revision": os.getenv("GITHUB_SHA"),
        "workflow_run_id": os.getenv("GITHUB_RUN_ID"),
        "source": "IRSA ZTF DR24 Lightcurves HATS",
        "index": "objectid",
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "objects": objects,
        "feature_analysis": feature_objects,
        "batch_request": {
            "requested_oids": batch_oids,
            "returned_oids": sorted(batch_records),
            "missing_oids": batch_payload["provenance"]["missing_oids"],
            "payload_sha256_by_oid": {
                str(objectid): batch_records[objectid]["payload_sha256"]
                for objectid in sorted(batch_records)
            },
        },
        "total_epochs": sum(int(item["returned_epochs"]) for item in objects),
        "limitations": [
            "This verifies the single-object API route for three OIDs and the batch API route for two OIDs only.",
            "The source-native feature endpoint is tested with strict_clean and preserves HMJD/native photometry without conversion.",
            "Feature analysis does not group OIDs, apply color correction, invoke a model, or establish scientific performance.",
        ],
    }
    output = os.getenv("DR24_LIVE_SMOKE_OUTPUT")
    if output:
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def test_live_smoke_fixture_is_strictly_bounded() -> None:
    assert tuple(EXPECTED) == (
        264114400013085,
        264214400000912,
        278115200026587,
    )
    assert len(EXPECTED) == 3
    assert len(BATCH_OIDS) == 2
    assert set(BATCH_OIDS).issubset(EXPECTED)
