"""Source-backed benchmark adapter contracts."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ztf_classifier.validation.manifest import BenchmarkManifest
from ztf_classifier.validation.sources import ValidationSource, get_source


class AdapterContractError(ValueError):
    """Raised when a benchmark cannot satisfy its canonical adapter contract."""


@dataclass(frozen=True)
class AdapterPlan:
    """Deterministic acquisition/derivation plan for one benchmark."""

    benchmark_id: str
    source_id: str
    source_version: str
    role: str
    urls: tuple[str, ...]
    destination_name: str
    query_manifest: dict[str, Any] | None = None
    parent_benchmark_id: str | None = None
    artifact_names: tuple[str, ...] = ()
    expected_sha256: tuple[str, ...] = ()

    def validate(self) -> None:
        if not self.urls and self.parent_benchmark_id is None:
            raise AdapterContractError(
                "adapter plan must contain at least one source URL"
            )
        if any(
            not isinstance(url, str) or not url.startswith(("http://", "https://"))
            for url in self.urls
        ):
            raise AdapterContractError("adapter plan contains an invalid source URL")
        if (
            not self.destination_name
            or Path(self.destination_name).name != self.destination_name
        ):
            raise AdapterContractError("destination_name must be a plain file name")
        if self.artifact_names and len(self.artifact_names) != len(self.urls):
            raise AdapterContractError(
                "artifact_names must align one-to-one with source URLs"
            )
        if self.expected_sha256 and len(self.expected_sha256) != len(self.urls):
            raise AdapterContractError(
                "expected_sha256 must align one-to-one with source URLs"
            )


AdapterBuilder = Callable[[BenchmarkManifest], AdapterPlan]


def _source_plan(manifest: BenchmarkManifest, source: ValidationSource) -> AdapterPlan:
    if manifest.input_contract.get("adapter") != source.source_id:
        raise AdapterContractError(
            f"manifest adapter {manifest.input_contract.get('adapter')!r} "
            f"does not match canonical source {source.source_id!r}"
        )
    if source.source_id != "ztf_periodic_730k" and manifest.version != source.version:
        raise AdapterContractError(
            f"benchmark/source version drift: benchmark={manifest.version!r}, source={source.version!r}"
        )
    plan = AdapterPlan(
        benchmark_id=manifest.benchmark_id,
        source_id=source.source_id,
        source_version=source.version,
        role=manifest.evaluation_role,
        urls=(source.acquisition_url or source.url,),
        destination_name=f"{manifest.benchmark_id}.snapshot",
    )
    plan.validate()
    return plan


def _star_embed_plan(manifest: BenchmarkManifest) -> AdapterPlan:
    source = get_source("star_embed_ztf_40k")
    if manifest.input_contract.get("adapter") != source.source_id:
        raise AdapterContractError(
            "StarEmbed manifest is not bound to the canonical adapter"
        )
    if manifest.version != source.version:
        raise AdapterContractError(
            f"benchmark/source version drift: benchmark={manifest.version!r}, source={source.version!r}"
        )
    revision = manifest.input_contract.get("revision")
    if not (
        isinstance(revision, str)
        and len(revision) == 40
        and all(ch in "0123456789abcdef" for ch in revision.lower())
    ):
        raise AdapterContractError(
            "StarEmbed adapter requires input_contract.revision to be a verified 40-character "
            "Hugging Face commit SHA; resolve_at_acquisition is not allowed"
        )
    resolved_revision = revision.lower()
    base = f"https://huggingface.co/datasets/StarEmbed/ZTF_40k/resolve/{resolved_revision}/data"
    artifact_names = (
        "train-00000-of-00002.parquet",
        "train-00001-of-00002.parquet",
        "validation-00000-of-00001.parquet",
        "test-00000-of-00001.parquet",
        "anom-00000-of-00001.parquet",
    )
    declared_hashes = manifest.hashes or {}
    missing_hashes = [name for name in artifact_names if name not in declared_hashes]
    if missing_hashes:
        raise AdapterContractError(
            "StarEmbed manifest is missing pinned SHA-256 values for: "
            + ", ".join(missing_hashes)
        )
    expected_sha256 = tuple(
        str(declared_hashes[name]).lower() for name in artifact_names
    )
    invalid_hashes = [
        name
        for name, digest in zip(artifact_names, expected_sha256, strict=True)
        if len(digest) != 64
        or any(character not in "0123456789abcdef" for character in digest)
    ]
    if invalid_hashes:
        raise AdapterContractError(
            "StarEmbed manifest contains invalid SHA-256 values for: "
            + ", ".join(invalid_hashes)
        )
    plan = AdapterPlan(
        benchmark_id=manifest.benchmark_id,
        source_id=source.source_id,
        source_version=source.version,
        role=manifest.evaluation_role,
        urls=tuple(f"{base}/{name}" for name in artifact_names),
        destination_name=f"{manifest.benchmark_id}.snapshot",
        artifact_names=artifact_names,
        expected_sha256=expected_sha256,
        query_manifest={
            "provider": "huggingface",
            "dataset": "StarEmbed/ZTF_40k",
            "revision": resolved_revision,
            "splits": ["train", "validation", "test", "anom"],
        },
    )
    plan.validate()
    return plan


def _derived_730k_plan(manifest: BenchmarkManifest) -> AdapterPlan:
    source = get_source("ztf_periodic_730k")
    if manifest.input_contract.get("adapter") != source.source_id:
        raise AdapterContractError(
            "730k manifest is not bound to the canonical 730k adapter"
        )
    parent = manifest.ground_truth_provenance.get("parent_benchmark")
    if parent != "ztf_periodic_781k":
        raise AdapterContractError(
            "730k adapter requires parent_benchmark=ztf_periodic_781k"
        )
    plan = AdapterPlan(
        benchmark_id=manifest.benchmark_id,
        source_id=source.source_id,
        source_version=source.version,
        role=manifest.evaluation_role,
        urls=(),
        destination_name=f"{manifest.benchmark_id}.derived",
        query_manifest={
            "operation": "deterministic_quality_selection",
            "parent_benchmark_id": "ztf_periodic_781k",
            "selection": "published g/r detection-quality criteria; implementation must be pinned before derivation",
        },
        parent_benchmark_id="ztf_periodic_781k",
    )
    plan.validate()
    return plan


def _dr24_plan(manifest: BenchmarkManifest) -> AdapterPlan:
    plan = _source_plan(manifest, get_source("ztf_dr24_source_subset"))
    query = manifest.input_contract.get("query")
    if not isinstance(query, dict) or not query:
        raise AdapterContractError(
            "DR24 adapter requires input_contract.query for a pinned source subset"
        )
    required = {
        "provider",
        "release",
        "release_date",
        "bucket",
        "objects_prefix",
        "object_id_column",
        "selection",
        "observation_cutoff",
        "expected_columns",
    }
    missing = sorted(required - set(query))
    if missing:
        raise AdapterContractError(
            "DR24 query contract is incomplete: " + ", ".join(missing)
        )
    selection = query["selection"]
    if not isinstance(selection, dict):
        raise AdapterContractError("DR24 selection contract must be an object")
    if selection.get("method") != "deterministic_lexicographic":
        raise AdapterContractError("DR24 selection must be deterministic_lexicographic")
    if selection.get("order_by") != ["oid"]:
        raise AdapterContractError("DR24 selection must order by oid")
    if selection.get("limit") != 150:
        raise AdapterContractError(
            "DR24 benchmark subset must contain exactly 150 requested objects"
        )
    if query["object_id_column"] != "oid":
        raise AdapterContractError("DR24 object_id_column must be oid")
    if (
        not isinstance(query["expected_columns"], list)
        or "oid" not in query["expected_columns"]
    ):
        raise AdapterContractError("DR24 expected_columns must include oid")
    return AdapterPlan(**{**plan.__dict__, "query_manifest": dict(query)})


def _alerce_plan(manifest: BenchmarkManifest) -> AdapterPlan:
    plan = _source_plan(manifest, get_source("alerce_reference"))
    query = manifest.input_contract.get("query")
    query_manifest = manifest.input_contract.get("query_manifest")
    if not isinstance(query, str) or not query.strip():
        raise AdapterContractError("ALeRCE adapter requires a non-empty TAP query")
    if not isinstance(query_manifest, dict) or not query_manifest:
        raise AdapterContractError(
            "ALeRCE adapter requires a structured query_manifest"
        )
    required = {
        "provider",
        "endpoint",
        "schema",
        "object_table",
        "probability_table",
        "classifier_table",
        "taxonomy_table",
        "survey",
        "survey_id",
        "selection",
        "classifier_name",
        "classifier_version",
        "classifier_id",
        "classifier_version_id",
        "source_id_namespace",
        "identity_mapping_to_dr24",
        "max_rows",
        "expected_columns",
        "reference_only",
    }
    missing = sorted(required - set(query_manifest))
    if missing:
        raise AdapterContractError(
            "ALeRCE TAP query contract is incomplete: " + ", ".join(missing)
        )
    if query_manifest["endpoint"] != "https://tap.alerce.online/tap":
        raise AdapterContractError("ALeRCE TAP endpoint is not canonical")
    if query_manifest["schema"] != "alerce_tap":
        raise AdapterContractError("ALeRCE TAP schema must be alerce_tap")
    expected_tables = {
        "object_table": "alerce_tap.object",
        "probability_table": "alerce_tap.probability",
        "classifier_table": "alerce_tap.classifier",
        "taxonomy_table": "alerce_tap.taxonomy",
    }
    for field, expected_value in expected_tables.items():
        if query_manifest[field] != expected_value:
            raise AdapterContractError(
                f"ALeRCE {field} must be {expected_value}"
            )
    if query_manifest["survey_id"] != 0 or query_manifest["survey"] != "ZTF (sid=0)":
        raise AdapterContractError("ALeRCE source must be restricted to ZTF (sid=0)")
    if (
        query_manifest["classifier_id"] != 5
        or query_manifest["classifier_name"] != "lc_classifier_BHRF_forced_phot"
        or query_manifest["classifier_version"] != "2.2.0"
        or query_manifest["classifier_version_id"] != 220
    ):
        raise AdapterContractError(
            "ALeRCE reference classifier must be pinned to lc_classifier_BHRF_forced_phot v2.2.0"
        )
    if not str(query_manifest["source_id_namespace"]).startswith(
        "ALeRCE multi-survey internal numeric OID"
    ):
        raise AdapterContractError("ALeRCE OID namespace must be explicit")
    if not str(query_manifest["identity_mapping_to_dr24"]).startswith(
        "NOT_ESTABLISHED"
    ):
        raise AdapterContractError(
            "ALeRCE-to-DR24 identity mapping must remain explicitly unverified"
        )
    normalized_query = " ".join(query.lower().split())
    required_query_fragments = (
        "from alerce_tap.probability as p",
        "join alerce_tap.classifier as c",
        "join alerce_tap.taxonomy as t",
        "p.sid = 0",
        "p.classifier_id = 5",
        "p.ranking = 1",
        "order by p.oid",
    )
    missing_query_fragments = [
        fragment for fragment in required_query_fragments
        if fragment not in normalized_query
    ]
    if missing_query_fragments:
        raise AdapterContractError(
            "ALeRCE TAP query is missing required schema/selection clauses: "
            + ", ".join(missing_query_fragments)
        )
    if query_manifest["max_rows"] != 150:
        raise AdapterContractError("ALeRCE reference subset must cap at 150 rows")
    if query_manifest["reference_only"] is not True:
        raise AdapterContractError("ALeRCE output must remain reference-only")
    if (
        not isinstance(query_manifest["expected_columns"], list)
        or "oid" not in query_manifest["expected_columns"]
    ):
        raise AdapterContractError("ALeRCE expected_columns must include oid")
    return AdapterPlan(
        **{**plan.__dict__, "query_manifest": {"tap_query": query, **query_manifest}}
    )


def build_adapter_plan(manifest: BenchmarkManifest) -> AdapterPlan:
    """Build the canonical plan without acquiring or fabricating external data."""
    builders: dict[str, AdapterBuilder] = {
        "star_embed_ztf_40k": _star_embed_plan,
        "ztf_periodic_781k": lambda m: _source_plan(m, get_source("ztf_periodic_781k")),
        "ztf_periodic_730k": _derived_730k_plan,
        "ztf_dr24_source_subset": _dr24_plan,
        "alerce_reference": _alerce_plan,
    }
    try:
        builder = builders[manifest.benchmark_id]
    except KeyError as exc:
        raise AdapterContractError(
            f"no canonical adapter for {manifest.benchmark_id!r}"
        ) from exc
    return builder(manifest)
