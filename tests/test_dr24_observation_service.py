from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from ztf_classifier.application.errors import ObservationAcquisitionError
from ztf_classifier.application.observations import ObservationService
from ztf_classifier.io.dr24_lightcurve import (
    DR24LightcurveRecord,
    DR24LightcurveResult,
    PAYLOAD_COLUMNS,
)


class FakeDR24Backend:
    def __init__(self) -> None:
        self.calls = 0

    def acquire(self, _request: object) -> DR24LightcurveResult:
        self.calls += 1
        epochs = (
            {
                "hmjd": 60000.1,
                "mag": 18.2,
                "magerr": 0.03,
                "clrcoeff": 0.1,
                "catflags": 0,
            },
            {
                "hmjd": 60000.2,
                "mag": 18.3,
                "magerr": 0.04,
                "clrcoeff": 0.1,
                "catflags": 32768,
            },
        )
        record = DR24LightcurveRecord(
            objectid=123456,
            filterid=1,
            fieldid=100,
            rcid=4,
            objra=120.0,
            objdec=-20.0,
            catalog_nepochs=2,
            epochs=epochs,
            payload_sha256=hashlib.sha256(
                json.dumps(
                    [
                        {column: epoch[column] for column in PAYLOAD_COLUMNS}
                        for epoch in epochs
                    ],
                    sort_keys=True,
                    separators=(",", ":"),
                    ensure_ascii=True,
                    allow_nan=False,
                ).encode("utf-8")
            ).hexdigest(),
        )
        return DR24LightcurveResult(
            records=(record,),
            provenance={"requested_oids": [123456], "missing_oids": []},
        )


def test_observation_service_adds_separate_qc_without_mutating_raw_epochs(
    tmp_path: Path,
) -> None:
    service = ObservationService(
        client=object(),
        cache_dir=tmp_path,
        dr24_backend=FakeDR24Backend(),  # type: ignore[arg-type]
    )

    payload = service.get_dr24_native_lightcurves([123456])

    assert payload["records"][0]["epochs"] == (
        {
            "hmjd": 60000.1,
            "mag": 18.2,
            "magerr": 0.03,
            "clrcoeff": 0.1,
            "catflags": 0,
        },
        {
            "hmjd": 60000.2,
            "mag": 18.3,
            "magerr": 0.04,
            "clrcoeff": 0.1,
            "catflags": 32768,
        },
    )
    assert payload["qc_assessments"][0]["objectid"] == 123456
    assert payload["qc_assessments"][0]["counts"]["strict_clean_epochs"] == 1
    assert payload["qc_assessments"][0]["counts"]["bit_15_flagged_epochs"] == 1
    assert payload["qc_assessments"][0]["policy_status"] == (
        "DIAGNOSTIC_NOT_PRODUCTION_APPROVED"
    )
    summary = payload["descriptive_summaries"]
    assert summary["grouping_applied"] is False
    assert summary["summaries"][0]["objectid"] == 123456
    assert summary["summaries"][0]["summary"]["finite_hmjd_mag_pair_count"] == 2
    assert summary["summaries"][0]["summary"]["catflags_used_for_selection"] is False



def test_dr24_acquisition_is_cached_and_survives_service_restart(
    tmp_path: Path,
) -> None:
    cache_dir = tmp_path / "cache"
    first_backend = FakeDR24Backend()
    first_service = ObservationService(
        client=object(),
        cache_dir=cache_dir,
        dr24_backend=first_backend,  # type: ignore[arg-type]
    )

    acquired = first_service.get_dr24_native_lightcurve(123456)
    reused = first_service.get_dr24_native_lightcurve(123456)

    assert first_backend.calls == 1
    assert acquired["records"] == reused["records"]
    assert reused["provenance"]["cache"]["hit_oids"] == [123456]
    assert reused["provenance"]["cache"]["miss_oids"] == []

    second_backend = FakeDR24Backend()
    restarted_service = ObservationService(
        client=object(),
        cache_dir=cache_dir,
        dr24_backend=second_backend,  # type: ignore[arg-type]
    )
    restored = restarted_service.get_dr24_native_lightcurve(123456)

    assert second_backend.calls == 0
    assert restored["records"] == acquired["records"]
    assert restored["provenance"]["cache"]["hit_oids"] == [123456]


def test_corrupt_dr24_cache_fails_closed_without_network_fallback(
    tmp_path: Path,
) -> None:
    cache_dir = tmp_path / "cache"
    first_service = ObservationService(
        client=object(),
        cache_dir=cache_dir,
        dr24_backend=FakeDR24Backend(),  # type: ignore[arg-type]
    )
    first_service.get_dr24_native_lightcurve(123456)

    cache_path = cache_dir / "dr24_native" / "123456.json"
    envelope = json.loads(cache_path.read_text(encoding="utf-8"))
    envelope["record"]["epochs"][0]["mag"] += 0.5
    cache_path.write_text(json.dumps(envelope), encoding="utf-8")

    fallback_backend = FakeDR24Backend()
    restarted_service = ObservationService(
        client=object(),
        cache_dir=cache_dir,
        dr24_backend=fallback_backend,  # type: ignore[arg-type]
    )
    with pytest.raises(ObservationAcquisitionError, match="integrity|SHA-256"):
        restarted_service.get_dr24_native_lightcurve(123456)

    assert fallback_backend.calls == 0


def test_explicit_dr24_refresh_reacquires_and_replaces_cache(
    tmp_path: Path,
) -> None:
    backend = FakeDR24Backend()
    service = ObservationService(
        client=object(),
        cache_dir=tmp_path / "cache",
        dr24_backend=backend,  # type: ignore[arg-type]
    )

    service.get_dr24_native_lightcurve(123456)
    refreshed = service.get_dr24_native_lightcurve(123456, refresh=True)

    assert backend.calls == 2
    assert refreshed["provenance"]["cache"]["refresh_requested"] is True
    assert refreshed["provenance"]["cache"]["hit_oids"] == []
    assert refreshed["provenance"]["cache"]["miss_oids"] == [123456]
