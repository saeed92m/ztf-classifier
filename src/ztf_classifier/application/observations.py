"""Application service for scientific observation retrieval."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from threading import RLock

import pandas as pd

from ztf_classifier.application.errors import ObservationAcquisitionError
from ztf_classifier.domain.observations import (
    ObjectObservationSummary,
    Observation,
    ObservationProvenance,
)
from ztf_classifier.io.alerce import alerce_to_internal_lc_robust
from ztf_classifier.io.alerce_detection import AlerceDetectionBackend
from ztf_classifier.io.detection_acquisition import DetectionAcquisitionRequest
from ztf_classifier.io.dr24_lightcurve import (
    DR24_RELEASE,
    PAYLOAD_COLUMNS,
    DR24LightcurveBackend,
    DR24LightcurveRequest,
)
from ztf_classifier.io.parquet_detection_store import ParquetDetectionStore
from ztf_classifier.validation.dr24_descriptive import summarize_dr24_records
from ztf_classifier.validation.dr24_quality import assess_dr24_epochs


class ObservationService:
    """Retrieve and normalize ZTF observations through a source adapter."""

    def __init__(
        self,
        client: object,
        cache_dir: Path,
        *,
        dr24_backend: DR24LightcurveBackend | None = None,
    ) -> None:
        self._backend = AlerceDetectionBackend(
            client=client,
            store=ParquetDetectionStore(cache_dir),
        )
        self._dr24_backend = dr24_backend or DR24LightcurveBackend()
        # DR24 is a versioned public release. Keep raw source records in a
        # separate durable cache so feature analysis can reuse the acquisition.
        self._dr24_cache_dir = cache_dir / "dr24_native"
        self._dr24_cache_lock = RLock()

    @staticmethod
    def _dr24_epoch_payload_sha256(record: dict[str, object]) -> str:
        """Recompute the canonical source-payload hash for one cached OID."""
        epochs = record.get("epochs")
        if not isinstance(epochs, (list, tuple)):
            raise ObservationAcquisitionError(
                "Cached DR24 light curve has no valid epoch payload."
            )
        canonical_epochs: list[dict[str, object]] = []
        for epoch in epochs:
            if not isinstance(epoch, dict):
                raise ObservationAcquisitionError(
                    "Cached DR24 light curve contains an invalid epoch."
                )
            canonical_epochs.append(
                {column: epoch.get(column) for column in PAYLOAD_COLUMNS}
            )
        encoded = json.dumps(
            canonical_epochs,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    @staticmethod
    def _dr24_cache_file_sha256(envelope: dict[str, object]) -> str:
        """Hash a cache envelope without its checksum field."""
        content = {
            key: value for key, value in envelope.items() if key != "cache_file_sha256"
        }
        encoded = json.dumps(
            content,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def _read_dr24_cache(self, objectid: int) -> dict[str, object] | None:
        """Read and verify one persisted DR24 record; never hide corruption."""
        path = self._dr24_cache_dir / f"{objectid}.json"
        if not path.is_file():
            return None
        try:
            envelope = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ObservationAcquisitionError(
                f"Cached DR24 light curve for OID {objectid} cannot be read."
            ) from exc
        if not isinstance(envelope, dict):
            raise ObservationAcquisitionError(
                f"Cached DR24 light curve for OID {objectid} is invalid."
            )
        if (
            envelope.get("cache_schema_version") != "ztf-dr24-native-cache-v1"
            or envelope.get("release") != DR24_RELEASE
            or envelope.get("objectid") != objectid
            or not isinstance(envelope.get("record"), dict)
            or not isinstance(envelope.get("acquisition_provenance"), dict)
            or envelope.get("cache_file_sha256")
            != self._dr24_cache_file_sha256(envelope)
        ):
            raise ObservationAcquisitionError(
                f"Cached DR24 light curve for OID {objectid} failed cache integrity checks."
            )
        record = envelope["record"]
        if record.get("objectid") != objectid or record.get(
            "payload_sha256"
        ) != self._dr24_epoch_payload_sha256(record):
            raise ObservationAcquisitionError(
                f"Cached DR24 source payload for OID {objectid} failed SHA-256 validation."
            )
        return envelope

    def _write_dr24_cache(
        self,
        objectid: int,
        record: dict[str, object],
        acquisition_provenance: dict[str, object],
    ) -> dict[str, object]:
        """Atomically persist one verified raw DR24 source record."""
        if record.get("objectid") != objectid or record.get(
            "payload_sha256"
        ) != self._dr24_epoch_payload_sha256(record):
            raise ObservationAcquisitionError(
                f"New DR24 source payload for OID {objectid} failed SHA-256 validation."
            )
        envelope: dict[str, object] = {
            "cache_schema_version": "ztf-dr24-native-cache-v1",
            "source": "IRSA ZTF DR24 Lightcurves HATS",
            "release": DR24_RELEASE,
            "objectid": objectid,
            "stored_at_utc": datetime.now(UTC).isoformat(),
            "record": record,
            "acquisition_provenance": acquisition_provenance,
        }
        envelope["cache_file_sha256"] = self._dr24_cache_file_sha256(envelope)
        encoded = (
            json.dumps(
                envelope,
                ensure_ascii=False,
                allow_nan=False,
                indent=2,
                sort_keys=True,
            )
            + "\n"
        ).encode("utf-8")
        self._dr24_cache_dir.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{objectid}-",
            suffix=".tmp",
            dir=self._dr24_cache_dir,
        )
        temporary_path = Path(temporary_name)
        try:
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(encoded)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_path, self._dr24_cache_dir / f"{objectid}.json")
        except Exception:
            temporary_path.unlink(missing_ok=True)
            raise
        return envelope

    def get_dr24_native_lightcurve(
        self,
        objectid: int,
        *,
        refresh: bool = False,
    ) -> dict[str, object]:
        """Return one source-native DR24 light curve, reusing verified cache."""
        return self.get_dr24_native_lightcurves((objectid,), refresh=refresh)

    def get_dr24_native_lightcurves(
        self,
        objectids: tuple[int, ...] | list[int],
        *,
        refresh: bool = False,
    ) -> dict[str, object]:
        """Return bounded DR24 OIDs from verified local cache or source acquisition.

        A successful acquisition is persisted by OID. Feature analysis and later
        requests reuse those exact raw epochs. Cache corruption fails closed.
        Pass refresh=True only when a new source acquisition is explicitly wanted.

        This method deliberately does not convert HMJD to MJD, apply a
        catflags mask, perform color correction, or merge survey OIDs.
        Missing OIDs remain explicit in the returned provenance.
        """
        request = DR24LightcurveRequest(tuple(objectids))
        requested_oids = request.objectids
        with self._dr24_cache_lock:
            cached: dict[int, dict[str, object]] = {}
            acquisition_provenance: dict[int, dict[str, object]] = {}
            cache_hit_oids: list[int] = []
            cache_miss_oids: list[int] = []

            if not refresh:
                for objectid in requested_oids:
                    envelope = self._read_dr24_cache(objectid)
                    if envelope is not None:
                        cached_record = envelope["record"]
                        cached[objectid] = {
                            **cached_record,
                            "epochs": tuple(cached_record["epochs"]),
                        }
                        acquisition_provenance[objectid] = envelope[
                            "acquisition_provenance"
                        ]
                        cache_hit_oids.append(objectid)

            missing_from_cache = [
                objectid for objectid in requested_oids if objectid not in cached
            ]
            cache_miss_oids.extend(missing_from_cache)
            acquired_provenance: dict[str, object] = {}
            if missing_from_cache:
                result = self._dr24_backend.acquire(
                    DR24LightcurveRequest(tuple(missing_from_cache))
                )
                acquired_payload = result.to_dict()
                raw_provenance = acquired_payload.get("provenance", {})
                if isinstance(raw_provenance, dict):
                    acquired_provenance = raw_provenance
                for record in acquired_payload.get("records", []):
                    if not isinstance(record, dict):
                        raise ObservationAcquisitionError(
                            "DR24 backend returned an invalid source record."
                        )
                    objectid = record.get("objectid")
                    if type(objectid) is not int or objectid not in missing_from_cache:
                        raise ObservationAcquisitionError(
                            "DR24 backend returned an unexpected object identifier."
                        )
                    envelope = self._write_dr24_cache(
                        objectid,
                        record,
                        acquired_provenance,
                    )
                    cached[objectid] = envelope["record"]
                    acquisition_provenance[objectid] = envelope[
                        "acquisition_provenance"
                    ]

            records = [
                cached[objectid] for objectid in requested_oids if objectid in cached
            ]
            returned_oids = [int(record["objectid"]) for record in records]
            missing_oids = [
                objectid for objectid in requested_oids if objectid not in cached
            ]
            if acquired_provenance:
                provenance = dict(acquired_provenance)
            elif acquisition_provenance:
                provenance = dict(
                    acquisition_provenance[next(iter(acquisition_provenance))]
                )
            else:
                provenance = {}
            provenance.update(
                {
                    "source": provenance.get(
                        "source", "IRSA ZTF DR24 Lightcurves HATS"
                    ),
                    "release": DR24_RELEASE,
                    "requested_oids": list(requested_oids),
                    "returned_oids": returned_oids,
                    "missing_oids": missing_oids,
                    "payload_sha256": {
                        str(record["objectid"]): record["payload_sha256"]
                        for record in records
                    },
                    "cache": {
                        "hit_oids": cache_hit_oids,
                        "miss_oids": cache_miss_oids,
                        "refresh_requested": refresh,
                        "persistent": True,
                    },
                    "acquisition_provenance_by_oid": {
                        str(objectid): acquisition_provenance[objectid]
                        for objectid in returned_oids
                    },
                }
            )
            payload: dict[str, object] = {
                "schema_version": "ztf-dr24-native-lightcurve-v1",
                "records": records,
                "provenance": provenance,
            }
            payload["qc_assessments"] = [
                {
                    "objectid": record["objectid"],
                    **assess_dr24_epochs(record["epochs"]),
                }
                for record in records
            ]
            payload["descriptive_summaries"] = summarize_dr24_records(records)
            return payload

    def get_observations(
        self,
        oid: str,
        *,
        survey: str = "ztf",
    ) -> tuple[list[Observation], ObservationProvenance]:
        """Fetch one object's detections and normalize them."""
        try:
            result = self._backend.acquire(
                DetectionAcquisitionRequest(oid=oid, survey=survey)
            )
        except Exception as exc:
            raise ObservationAcquisitionError(
                "Observation acquisition failed."
            ) from exc
        normalized, diagnostics = alerce_to_internal_lc_robust(
            result.detections,
            return_diagnostics=True,
        )
        provenance = ObservationProvenance(
            source="ALeRCE",
            survey=survey,
            cache_hit=result.cache_hit,
            diagnostics=diagnostics.to_dict(),
        )
        observations = [
            Observation(
                mjd=float(row.mjd),
                fid=int(row.fid),
                mag=float(row.mag),
                magerr=float(row.magerr),
                mag_raw=None if pd.isna(row.mag_raw) else float(row.mag_raw),
                magerr_raw=(None if pd.isna(row.magerr_raw) else float(row.magerr_raw)),
                mag_corr=None if pd.isna(row.mag_corr) else float(row.mag_corr),
                magerr_corr=(
                    None if pd.isna(row.magerr_corr) else float(row.magerr_corr)
                ),
                photometry_source=str(row.photometry_source),
                ra=float(row.ra),
                dec=float(row.dec),
                dubious=bool(row.dubious),
                corrected=bool(row.corrected),
            )
            for row in normalized.itertuples(index=False)
        ]
        return observations, provenance

    def get_object_summary(
        self,
        oid: str,
        *,
        survey: str = "ztf",
    ) -> ObjectObservationSummary:
        """Build an object summary from normalized observations."""
        observations, provenance = self.get_observations(oid, survey=survey)
        if not observations:
            raise ValueError(f"No valid observations available for object: {oid}")
        return ObjectObservationSummary(
            oid=oid,
            observation_count=len(observations),
            mjd_min=min(item.mjd for item in observations),
            mjd_max=max(item.mjd for item in observations),
            filters=tuple(sorted({item.fid for item in observations})),
            ra=observations[0].ra,
            dec=observations[0].dec,
            provenance=provenance,
        )


__all__ = ["ObservationService"]
