"""Reproduce DR24 feature-output hashes across pinned runtime environments.

This diagnostic performs bounded reads for two fixed OIDs. It does not change
source data, production QC, model artifacts, feature definitions, or baselines.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import scipy

from ztf_classifier.features import ScientificFeatureEngine, build_dr24_feature_parameters
from ztf_classifier.io.dr24_lightcurve import (
    DR24LightcurveBackend,
    DR24LightcurveRequest,
)

EXPECTED: dict[int, dict[str, str]] = {
    264114400013085: {
        "payload_sha256": "735ee15135670a1a28b03b76edfb394e9c0c193d528f3da56ebb593468baf2a0",
        "input_observation_sha256": "1e016a9b914667659ff761c592f16e56050bce09a63ae7891ce287ff629cb8a6",
        "owner_preview6_feature_output_sha256": "48a422083c4e7bde842b94216ba5f04263683cc0c7367477c4aff9357f80e39d",
        "linux_live_smoke_feature_output_sha256": "ca18ce2a2f32e986d0f1697d2e8405c738dc504639bb7936379d62550939c002",
    },
    264214400000912: {
        "payload_sha256": "a37f6fa2ee91009805b6fab3a5563b793cba9e84f6a82ec333bae507442c70ae",
        "input_observation_sha256": "34d0c654ce0594cacb1200afd7146e77d8c43960dc5e60144493b8f1936c8097",
        "owner_preview6_feature_output_sha256": "f17ed4356e02a06455e12e8daf9a649c9783f82981f29aa6e6d213c8f536212b",
        "linux_live_smoke_feature_output_sha256": "f17ed4356e02a06455e12e8daf9a649c9783f82981f29aa6e6d213c8f536212b",
    },
}


def _version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "NOT_INSTALLED"


def _processor_description() -> str:
    if platform.system() == "Linux":
        try:
            for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
                if line.lower().startswith("model name"):
                    return line.split(":", maxsplit=1)[1].strip()
        except OSError:
            pass
    return platform.processor() or platform.uname().processor or "UNKNOWN"


def _json_safe_features(values: dict[str, Any]) -> dict[str, float | None]:
    return {
        name: None if pd.isna(value) else float(value)
        for name, value in values.items()
    }


def main() -> None:
    output_path = Path(
        os.environ.get(
            "DR24_FEATURE_REPRO_OUTPUT",
            "artifacts/dr24-feature-repro-diagnostic.json",
        )
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)

    parameters = build_dr24_feature_parameters("strict_clean")
    engine = ScientificFeatureEngine()
    feature_backend = engine.get_backend("dr24_native")
    acquisition_backend = DR24LightcurveBackend()
    objects: list[dict[str, Any]] = []

    for objectid, expected in EXPECTED.items():
        acquired = acquisition_backend.acquire(
            DR24LightcurveRequest((objectid,))
        )
        if len(acquired.records) != 1:
            raise RuntimeError(
                f"Expected exactly one DR24 record for OID {objectid}; "
                f"received {len(acquired.records)}."
            )

        record = acquired.records[0]
        if record.payload_sha256 != expected["payload_sha256"]:
            raise RuntimeError(
                f"Source payload hash mismatch for OID {objectid}: "
                f"expected {expected['payload_sha256']}, "
                f"received {record.payload_sha256}."
            )

        frame = pd.DataFrame.from_records(record.epochs)
        frame["objectid"] = int(record.objectid)
        frame["filterid"] = int(record.filterid)
        frame["fieldid"] = int(record.fieldid)
        frame["rcid"] = int(record.rcid)

        result = engine.compute(
            frame,
            backend="dr24_native",
            parameters=parameters,
        )
        diagnostics = feature_backend.diagnose(
            frame,
            parameters=parameters,
        )
        features = _json_safe_features(result.values)
        feature_provenance = result.provenance.to_dict()
        input_hash = feature_provenance["input_observation_sha256"]
        if input_hash != expected["input_observation_sha256"]:
            raise RuntimeError(
                f"Input observation hash mismatch for OID {objectid}: "
                f"expected {expected['input_observation_sha256']}, "
                f"received {input_hash}."
            )

        canonical_manifest = {
            "feature_schema_version": feature_provenance["feature_schema_version"],
            "input_observation_sha256": input_hash,
            "feature_order_sha256": diagnostics["feature_order_sha256"],
            "parameters": feature_provenance["parameters"],
            "features": features,
        }
        feature_output_hash = hashlib.sha256(
            json.dumps(
                canonical_manifest,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            ).encode("utf-8")
        ).hexdigest()

        objects.append(
            {
                "objectid": objectid,
                "filterid": record.filterid,
                "fieldid": record.fieldid,
                "rcid": record.rcid,
                "raw_epoch_count": len(record.epochs),
                "selected_epoch_count": sum(
                    int(item["selected_epoch_count"])
                    for item in diagnostics["bands"].values()
                ),
                "source_payload_sha256": record.payload_sha256,
                "input_observation_sha256": input_hash,
                "feature_order_sha256": diagnostics["feature_order_sha256"],
                "feature_output_sha256": feature_output_hash,
                "historical_hash_references": {
                    "owner_preview6": expected["owner_preview6_feature_output_sha256"],
                    "linux_live_smoke": expected["linux_live_smoke_feature_output_sha256"],
                },
                "feature_values_full_precision": features,
                "feature_parameters": feature_provenance["parameters"],
                "feature_diagnostics": diagnostics,
                "classification_status": "NOT_EVALUATED",
            }
        )

    report = {
        "schema_version": "ztf-dr24-feature-repro-diagnostic-v1",
        "status": "PASS",
        "code_revision": os.environ.get("GITHUB_SHA", "LOCAL_UNPINNED"),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
            "machine": platform.machine(),
            "processor": _processor_description(),
            "os_name": os.name,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "astropy": _version("astropy"),
            "astropy_iers_data": _version("astropy-iers-data"),
            "lsdb": _version("lsdb"),
            "hats": _version("hats"),
            "s3fs": _version("s3fs"),
        },
        "source": "IRSA ZTF DR24 Lightcurves HATS",
        "source_index": "objectid",
        "quality_policy": "strict_clean",
        "objects": objects,
        "limitations": [
            "This is a bounded two-OID runtime comparison, not a catalogue-wide validation.",
            "The live HATS reads are separate reads and do not form one atomic catalogue snapshot.",
            "Feature outputs remain experimental and classification_status is NOT_EVALUATED.",
            "Matching source and input hashes establish identical serialized inputs, not astrophysical identity.",
        ],
    }
    output_path.write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": report["status"],
        "runtime": report["runtime"],
        "objects": [
            {
                "objectid": item["objectid"],
                "source_payload_sha256": item["source_payload_sha256"],
                "input_observation_sha256": item["input_observation_sha256"],
                "feature_output_sha256": item["feature_output_sha256"],
                "historical_hash_references": item["historical_hash_references"],
            }
            for item in objects
        ],
        "output_path": str(output_path),
    }, indent=2))


if __name__ == "__main__":
    main()
