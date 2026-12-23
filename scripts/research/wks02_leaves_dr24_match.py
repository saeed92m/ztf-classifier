"""Bounded WKS-02 LEAVES source audit and DR24 candidate association.

This is a research utility. It does not confirm astrophysical identity, train a
model, or admit any row to the production dataset.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

NADC_RECORD = "https://nadc.china-vo.org/res/r100962/?lang=en"
NADC_CSV = "https://nadc.china-vo.org/res/file_upload/download?id=47413"
NADC_DOI = "10.12149/100962"
NADC_LICENSE = "CC BY 4.0"
NADC_LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
NADC_CITATION = "Yu, C. (2024). An Expandable Light Curve Dataset for Automatic Classification of Variable Stars (LEAVES), DR1. National Astronomical Data Center. https://doi.org/10.12149/100962"
EXPECTED_SUPPLIED_CSV_SHA256 = (
    "ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8"
)
DR24_OBJECTS_HATS = (
    "s3://ipac-irsa-ztf/ztf/enhanced/dr24/objects/hats/ztf_dr24_objects-hats"
)
DR24_COLUMNS = ("oid", "ra", "dec", "ngoodobsrel", "filtercode")
PRIMARY_RADIUS_ARCSEC = 1.0
SENSITIVITY_RADIUS_ARCSEC = 10.0
KNOWN_CLASSES = {
    "EA",
    "EB",
    "EW",
    "ROT",
    "RRAB",
    "RRC",
    "CEP",
    "SR",
    "M",
    "DSCT",
    "Nonvar",
    "Non-var",
    "LPV",
    "RR",
}
ASASSN_PATTERN = re.compile(
    r"^ASASSN-V\s+J"
    r"(?P<rah>\d{2})(?P<ram>\d{2})(?P<ras>\d{2}(?:\.\d+)?)"
    r"(?P<sign>[+-])"
    r"(?P<decd>\d{2})(?P<decm>\d{2})(?P<decs>\d{2}(?:\.\d+)?)$",
    re.IGNORECASE,
)


ZTFJ_PATTERN = re.compile(
    r"^ZTFJ"
    r"(?P<rah>\d{2})(?P<ram>\d{2})(?P<ras>\d{2}(?:\.\d+)?)"
    r"(?P<sign>[+-])"
    r"(?P<decd>\d{2})(?P<decm>\d{2})(?P<decs>\d{2}(?:\.\d+)?)$",
    re.IGNORECASE,
)
ZTFJ_LEAF_CLASSES = {"EA", "EW", "RRAB", "RRC", "M", "SR", "ROT", "CEP", "DSCT"}


class SourceAuditError(RuntimeError):
    """Raised when the supplied source file cannot be audited safely."""


def source_namespace(source_id: str) -> str:
    value = source_id.strip()
    upper = value.upper()
    if upper.startswith("ASASSN-V"):
        return "ASASSN-V"
    if upper.startswith("ZTFJ"):
        return "ZTFJ"
    if upper.startswith("GAIAID"):
        return "GaiaID"
    if upper.startswith("AP"):
        return "AP"
    return "OTHER"


def parse_asassn_v_identifier(source_id: str) -> tuple[float, float]:
    """Decode designation coordinates at J2000 equinox; reference epoch remains unknown."""
    value = re.sub(
        r"^ASASSN-V[_\s]+", "ASASSN-V ", source_id.strip(), flags=re.IGNORECASE
    )
    match = ASASSN_PATTERN.fullmatch(value)
    if match is None:
        raise ValueError(f"Invalid ASASSN-V coordinate identifier: {source_id!r}")

    rah = int(match.group("rah"))
    ram = int(match.group("ram"))
    ras = float(match.group("ras"))
    decd = int(match.group("decd"))
    decm = int(match.group("decm"))
    decs = float(match.group("decs"))
    sign = -1.0 if match.group("sign") == "-" else 1.0

    if rah > 23 or ram > 59 or not 0.0 <= ras < 60.0:
        raise ValueError(f"Invalid right ascension in {source_id!r}")
    if decd > 90 or decm > 59 or not 0.0 <= decs < 60.0:
        raise ValueError(f"Invalid declination in {source_id!r}")
    if decd == 90 and (decm != 0 or decs != 0.0):
        raise ValueError(f"Invalid polar declination in {source_id!r}")

    ra_deg = 15.0 * (rah + ram / 60.0 + ras / 3600.0)
    dec_deg = sign * (decd + decm / 60.0 + decs / 3600.0)
    return ra_deg, dec_deg


def parse_ztfj_identifier(source_id: str) -> tuple[float, float]:
    """Decode designation coordinates at J2000 equinox; reference epoch remains unknown."""
    match = ZTFJ_PATTERN.fullmatch(source_id.strip())
    if match is None:
        raise ValueError(f"Invalid ZTFJ coordinate identifier: {source_id!r}")

    rah = int(match.group("rah"))
    ram = int(match.group("ram"))
    ras = float(match.group("ras"))
    decd = int(match.group("decd"))
    decm = int(match.group("decm"))
    decs = float(match.group("decs"))
    sign = -1.0 if match.group("sign") == "-" else 1.0

    if rah > 23 or ram > 59 or not 0.0 <= ras < 60.0:
        raise ValueError(f"Invalid right ascension in {source_id!r}")
    if decd > 90 or decm > 59 or not 0.0 <= decs < 60.0:
        raise ValueError(f"Invalid declination in {source_id!r}")
    if decd == 90 and (decm != 0 or decs != 0.0):
        raise ValueError(f"Invalid polar declination in {source_id!r}")

    ra_deg = 15.0 * (rah + ram / 60.0 + ras / 3600.0)
    dec_deg = sign * (decd + decm / 60.0 + decs / 3600.0)
    return ra_deg, dec_deg


def angular_separation_arcsec(
    ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float
) -> float:
    """Return great-circle separation using the haversine formula."""
    ra1, dec1, ra2, dec2 = map(math.radians, (ra1_deg, dec1_deg, ra2_deg, dec2_deg))
    delta_ra = ra2 - ra1
    delta_dec = dec2 - dec1
    hav = (
        math.sin(delta_dec / 2.0) ** 2
        + math.cos(dec1) * math.cos(dec2) * math.sin(delta_ra / 2.0) ** 2
    )
    hav = min(1.0, max(0.0, hav))
    return math.degrees(2.0 * math.asin(math.sqrt(hav))) * 3600.0


def classify_candidate_counts(within_1_arcsec: int, within_10_arcsec: int) -> str:
    """Describe candidate multiplicity; never assert a confirmed match."""
    if within_10_arcsec == 0:
        return "NO_CANDIDATE_WITHIN_10_ARCSEC"
    if within_1_arcsec > 1:
        return "MULTIPLE_CANDIDATES_WITHIN_1_ARCSEC"
    if within_1_arcsec == 1 and within_10_arcsec == 1:
        return "SINGLE_CANDIDATE_WITHIN_1_ARCSEC"
    if within_1_arcsec == 1:
        return "ONE_WITHIN_1_PLUS_OTHERS_WITHIN_10_ARCSEC"
    if within_10_arcsec == 1:
        return "SINGLE_CANDIDATE_1_TO_10_ARCSEC"
    return "MULTIPLE_CANDIDATES_1_TO_10_ARCSEC"


def _infer_columns(
    fieldnames: list[str], sample: list[dict[str, str]]
) -> dict[str, str]:
    if len(fieldnames) != 3:
        raise SourceAuditError(
            f"Expected the audited three-column label file; found {fieldnames!r}"
        )

    def normalized(name: str) -> str:
        return name.strip().casefold().replace("-", "_").replace(" ", "_")

    id_col = next(
        (
            name
            for name in fieldnames
            if normalized(name)
            in {"id", "source_id", "sourceid", "object_id", "objectid"}
        ),
        None,
    )
    if id_col is None:
        scores = {
            name: sum(
                source_namespace((row.get(name) or "").strip()) != "OTHER"
                for row in sample
            )
            for name in fieldnames
        }
        id_col = max(scores, key=scores.get)
        if scores[id_col] < max(1, int(len(sample) * 0.5)):
            raise SourceAuditError("Could not identify the source-ID column safely.")

    class_col = next(
        (
            name
            for name in fieldnames
            if normalized(name) in {"class", "label", "type", "class_name"}
        ),
        None,
    )
    if class_col is None:
        scores = {
            name: sum((row.get(name) or "").strip() in KNOWN_CLASSES for row in sample)
            for name in fieldnames
            if name != id_col
        }
        if not scores:
            raise SourceAuditError("Could not identify the class column.")
        class_col = max(scores, key=scores.get)
        if scores[class_col] < max(1, int(len(sample) * 0.5)):
            raise SourceAuditError("Could not identify the class column safely.")

    band_col = next(
        (
            name
            for name in fieldnames
            if name not in {id_col, class_col}
            and normalized(name) in {"band", "filter", "filtercode", "filter_id"}
        ),
        None,
    )
    if band_col is None:
        remaining = [name for name in fieldnames if name not in {id_col, class_col}]
        if len(remaining) != 1:
            raise SourceAuditError("Could not identify the band/filter column.")
        band_col = remaining[0]

    return {"id": id_col, "class": class_col, "band": band_col}


def _sha256_file(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    return digest.hexdigest(), size


def audit_source_csv(
    input_csv: Path,
    output_dir: Path,
    *,
    sample_size: int,
    seed: int,
    expected_sha256: str,
    sample_strategy: str = "random",
    samples_per_class: int = 10,
) -> dict[str, Any]:
    source_hash, file_size = _sha256_file(input_csv)
    hash_match = source_hash == expected_sha256.lower()

    with input_csv.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fieldnames = reader.fieldnames or []
        preview = []
        for _ in range(1000):
            try:
                preview.append(next(reader))
            except StopIteration:
                break
        columns = _infer_columns(fieldnames, preview)
        rows_iter = iter(preview)
        # Continue from the existing DictReader without rereading the file.
        rows = list(rows_iter)

        id_classes: dict[str, set[str]] = defaultdict(set)
        id_bands: dict[str, set[str]] = defaultdict(set)
        id_row_counts: Counter[str] = Counter()
        seen_rows: set[tuple[str, ...]] = set()
        exact_duplicate_rows = 0
        null_cell_count = 0
        row_count = 0
        all_classes: set[str] = set()

        def consume(row: dict[str, str]) -> None:
            nonlocal exact_duplicate_rows, null_cell_count, row_count
            if None in row:
                raise SourceAuditError("CSV row contains more fields than its header.")
            normalized_row = tuple((row.get(name) or "").strip() for name in fieldnames)
            if normalized_row in seen_rows:
                exact_duplicate_rows += 1
            else:
                seen_rows.add(normalized_row)
            null_cell_count += sum(value == "" for value in normalized_row)
            source_id = (row.get(columns["id"]) or "").strip()
            label = (row.get(columns["class"]) or "").strip()
            band = (row.get(columns["band"]) or "").strip()
            if not source_id or not label or not band:
                raise SourceAuditError("CSV contains a blank ID, class or band value.")
            id_classes[source_id].add(label)
            id_bands[source_id].add(band)
            id_row_counts[source_id] += 1
            all_classes.add(label)
            row_count += 1

        for row in rows:
            consume(row)
        for row in reader:
            consume(row)

    namespaces = Counter(source_namespace(source_id) for source_id in id_classes)
    conflict_ids = [
        source_id for source_id, labels in id_classes.items() if len(labels) > 1
    ]
    conflict_namespaces = Counter(
        source_namespace(source_id) for source_id in conflict_ids
    )

    asassn_ids = [
        source_id
        for source_id in id_classes
        if source_namespace(source_id) == "ASASSN-V"
    ]
    asassn_conflicts = [
        source_id for source_id in asassn_ids if len(id_classes[source_id]) > 1
    ]

    eligible: list[dict[str, Any]] = []
    exclusion_records: list[dict[str, Any]] = []
    unparseable_asassn_ids = 0
    for source_id in asassn_ids:
        labels = id_classes[source_id]
        if len(labels) != 1:
            exclusion_records.append(
                {
                    "source_id": source_id,
                    "namespace": "ASASSN-V",
                    "exclusion_reason": "CONFLICTING_CLASS_LABELS",
                    "classes": ";".join(sorted(labels)),
                    "bands": ";".join(sorted(id_bands[source_id])),
                    "source_row_count": id_row_counts[source_id],
                }
            )
            continue
        try:
            ra_deg, dec_deg = parse_asassn_v_identifier(source_id)
        except ValueError:
            unparseable_asassn_ids += 1
            exclusion_records.append(
                {
                    "source_id": source_id,
                    "namespace": "ASASSN-V",
                    "exclusion_reason": "UNPARSEABLE_COORDINATE_DESIGNATION",
                    "classes": ";".join(sorted(labels)),
                    "bands": ";".join(sorted(id_bands[source_id])),
                    "source_row_count": id_row_counts[source_id],
                }
            )
            continue
        eligible.append(
            {
                "source_id": source_id,
                "ra_deg": ra_deg,
                "dec_deg": dec_deg,
                "label_class": next(iter(labels)),
                "bands": sorted(id_bands[source_id]),
                "candidate_cohort_eligible": next(iter(labels)) in ASASSN_V_TARGET_MAP,
                "coordinate_equinox": "J2000.0",
                "coordinate_reference_epoch_jyear": "",
                "coordinate_reference_epoch_status": "UNKNOWN_NOT_PROVIDED",
                "label_evidence": "ASAS-SN catalogue-derived; not spectroscopic ground truth",
            }
        )

    eligible.sort(key=lambda item: item["source_id"])
    if sample_strategy == "random":
        sample_count = min(sample_size, len(eligible))
        sample = (
            random.Random(seed).sample(eligible, sample_count) if sample_count else []
        )
    elif sample_strategy == "stratified":
        if samples_per_class < 1:
            raise SourceAuditError("samples_per_class must be at least 1.")
        eligible_by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in eligible:
            eligible_by_class[item["label_class"]].append(item)
        rng = random.Random(seed)
        sample = []
        for label_class in sorted(eligible_by_class):
            class_items = eligible_by_class[label_class]
            sample.extend(
                rng.sample(class_items, min(samples_per_class, len(class_items)))
            )
        if len(sample) > sample_size:
            raise SourceAuditError(
                "Stratified sample exceeds sample_size; reduce samples_per_class "
                "or increase the permitted sample_size."
            )
        sample_count = len(sample)
    else:
        raise SourceAuditError(f"Unsupported sample strategy: {sample_strategy!r}")
    sample.sort(key=lambda item: item["source_id"])
    sample_class_counts = dict(
        sorted(Counter(item["label_class"] for item in sample).items())
    )

    asassn_v_class_counts = dict(
        sorted(Counter(item["label_class"] for item in eligible).items())
    )
    asassn_v_eligible_row_count = sum(
        id_row_counts[item["source_id"]] for item in eligible
    )
    asassn_v_total_row_count = sum(id_row_counts[source_id] for source_id in asassn_ids)

    output_dir.mkdir(parents=True, exist_ok=True)
    sample_path = output_dir / "wks02_leaves_asassn_sample.csv"
    with sample_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "source_id",
                "ra_deg",
                "dec_deg",
                "label_class",
                "bands",
                "candidate_cohort_eligible",
                "coordinate_equinox",
                "coordinate_reference_epoch_jyear",
                "coordinate_reference_epoch_status",
                "label_evidence",
            ],
        )
        writer.writeheader()
        for item in sample:
            writer.writerow({**item, "bands": ";".join(item["bands"])})

    # ZTFJ is outside the active Preview 6 WKS-02 cohort scope.
    # Keep namespace counts in the source audit, but do not build a ZTFJ sample.
    ztfj_sample_manifest = {
        "status": "OUT_OF_SCOPE_NOT_PROCESSED",
        "namespace": "ZTFJ",
        "reason": "The ZTF component is excluded from the active Preview 6 WKS-02 label cohort.",
        "sample_size": 0,
    }

    exclusions_path = output_dir / "wks02_leaves_source_exclusions.csv"
    with exclusions_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "source_id",
                "namespace",
                "exclusion_reason",
                "classes",
                "bands",
                "source_row_count",
            ],
        )
        writer.writeheader()
        writer.writerows(
            sorted(
                exclusion_records,
                key=lambda item: (item["exclusion_reason"], item["source_id"]),
            )
        )

    manifest: dict[str, Any] = {
        "schema_version": "wks02-leaves-source-audit-v1",
        "status": "SOURCE_HASH_MATCH" if hash_match else "SOURCE_HASH_MISMATCH",
        "audited_at_utc": datetime.now(UTC).isoformat(),
        "source": "LEAVES DR1",
        "source_record_url": NADC_RECORD,
        "source_csv_url": NADC_CSV,
        "source_doi": NADC_DOI,
        "source_license": NADC_LICENSE,
        "source_license_url": NADC_LICENSE_URL,
        "source_citation": NADC_CITATION,
        "source_file_size_bytes": file_size,
        "source_file_sha256": source_hash,
        "previous_supplied_file_sha256": expected_sha256,
        "source_hash_match": hash_match,
        "csv_columns": fieldnames,
        "column_map": columns,
        "row_count": row_count,
        "unique_id_count": len(id_classes),
        "unique_ids_by_namespace": dict(sorted(namespaces.items())),
        "distinct_classes": sorted(all_classes),
        "distinct_class_count": len(all_classes),
        "null_cell_count": null_cell_count,
        "exact_duplicate_rows": exact_duplicate_rows,
        "ids_with_multiple_classes": len(conflict_ids),
        "conflict_ids_by_namespace": dict(sorted(conflict_namespaces.items())),
        "asassn_v_unique_ids": len(asassn_ids),
        "asassn_v_conflict_ids": len(asassn_conflicts),
        "asassn_v_unparseable_ids": unparseable_asassn_ids,
        "asassn_v_eligible_ids": len(eligible),
        "asassn_v_class_counts": asassn_v_class_counts,
        "asassn_v_eligible_row_count": asassn_v_eligible_row_count,
        "asassn_v_total_row_count": asassn_v_total_row_count,
        "sample_seed": seed,
        "sample_strategy": sample_strategy,
        "samples_per_class": samples_per_class
        if sample_strategy == "stratified"
        else None,
        "sample_class_counts": sample_class_counts,
        "sample_purpose": "DIAGNOSTIC_CANDIDATE_SEARCH_ONLY_NOT_TRAINING_COHORT",
        "candidate_cohort_eligible_count": sum(
            bool(item["candidate_cohort_eligible"]) for item in sample
        ),
        "candidate_cohort_ineligible_count": sum(
            not bool(item["candidate_cohort_eligible"]) for item in sample
        ),
        "diagnostic_only_sample_classes": sorted(
            {
                item["label_class"]
                for item in sample
                if not item["candidate_cohort_eligible"]
            }
        ),
        "coordinate_metadata": {
            "designation_coordinate_equinox": "J2000.0",
            "astrometric_reference_epoch_jyear": None,
            "astrometric_reference_epoch_status": "UNKNOWN_NOT_PROVIDED",
            "proper_motion_propagation": False,
        },
        "requested_sample_size": sample_size,
        "actual_sample_size": sample_count,
        "sample_file": sample_path.name,
        "sample_ids": [item["source_id"] for item in sample],
        "exclusions_file": exclusions_path.name,
        "ztfj_sample": ztfj_sample_manifest,
        "asassn_v_exclusion_records": len(exclusion_records),
        "asassn_v_exclusion_counts": dict(
            sorted(
                Counter(item["exclusion_reason"] for item in exclusion_records).items()
            )
        ),
        "limitations": [
            "The sample uses only ASASSN-V IDs with one consistent source label.",
            "All 81 previously reported ASASSN-V cross-band conflicts must remain excluded unless source provenance resolves them.",
            "ASAS-SN labels are catalogue-derived and are not uniform spectroscopic ground truth.",
            "J2000 in the source designation identifies coordinate equinox, not the astrometric reference epoch. The reference epoch is not supplied; no proper-motion propagation is applied.",
            "No ZTFJ/CPVS, GaiaID, or AP/non-variable rows are included in this sample.",
            "No model training or production ingestion is performed.",
        ],
    }
    return manifest


ASASSN_V_TARGET_MAP: dict[str, dict[str, str]] = {
    "EA": {"target_class": "E", "mapping_status": "NARROWER_THAN_TARGET"},
    "EW": {"target_class": "E", "mapping_status": "NARROWER_THAN_TARGET"},
    "RRAB": {"target_class": "RRL", "mapping_status": "NARROWER_THAN_TARGET"},
    "RRC": {"target_class": "RRL", "mapping_status": "NARROWER_THAN_TARGET"},
    "CEP": {"target_class": "CEP", "mapping_status": "EXACT"},
    "SR": {"target_class": "LPV", "mapping_status": "NARROWER_THAN_TARGET"},
    "M": {"target_class": "LPV", "mapping_status": "NARROWER_THAN_TARGET"},
    "DSCT": {"target_class": "DSCT", "mapping_status": "EXACT"},
}
ROT_CANDIDATE_MAPPING = {
    "target_class": "Periodic-Other",
    "mapping_status": "NARROWER_THAN_TARGET",
    "approval": "PENDING_ASTROPHYSICS_REVIEW",
}
CONTROL_LABELS = {"nonvar"}


def _source_id_sha256(source_id: str) -> str:
    return hashlib.sha256(source_id.encode("utf-8")).hexdigest()


def build_asassn_v_cohort(
    input_csv: Path,
    output_dir: Path,
    audit_manifest: dict[str, Any],
    *,
    seed: int = 20261220,
    train_fraction: float = 0.8,
    validation_fraction: float = 0.1,
) -> dict[str, Any]:
    """Build a reproducible ASASSN-V-only label cohort and source-native split."""
    if not audit_manifest.get("source_hash_match"):
        raise SourceAuditError("Cannot build a cohort from a source hash mismatch.")
    if not 0 < train_fraction < 1 or not 0 < validation_fraction < 1:
        raise SourceAuditError("Split fractions must be between zero and one.")
    if train_fraction + validation_fraction >= 1:
        raise SourceAuditError(
            "Train and validation fractions must sum to less than one."
        )

    source_hash, file_size = _sha256_file(input_csv)
    if source_hash != audit_manifest.get("source_file_sha256"):
        raise SourceAuditError("Source file changed after the initial audit.")

    with input_csv.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fieldnames = reader.fieldnames or []
        preview: list[dict[str, str]] = []
        for _ in range(1000):
            try:
                preview.append(next(reader))
            except StopIteration:
                break
        columns = _infer_columns(fieldnames, preview)

        id_classes: dict[str, set[str]] = defaultdict(set)
        id_bands: dict[str, set[str]] = defaultdict(set)
        id_row_counts: Counter[str] = Counter()

        def consume(row: dict[str, str]) -> None:
            if None in row:
                raise SourceAuditError("CSV row contains more fields than its header.")
            source_id = (row.get(columns["id"]) or "").strip()
            label_class = (row.get(columns["class"]) or "").strip()
            band = (row.get(columns["band"]) or "").strip()
            if not source_id or not label_class:
                raise SourceAuditError("Source ID or class label is empty.")
            id_classes[source_id].add(label_class)
            if band:
                id_bands[source_id].add(band)
            id_row_counts[source_id] += 1

        for row in preview:
            consume(row)
        for row in reader:
            consume(row)

    namespaces = Counter(source_namespace(source_id) for source_id in id_classes)
    asassn_ids = sorted(
        source_id
        for source_id in id_classes
        if source_namespace(source_id) == "ASASSN-V"
    )
    conflict_ids: set[str] = set()
    unparseable_ids: set[str] = set()
    parseable_single_label_ids = 0
    source_class_counts: Counter[str] = Counter()
    cohort_records: list[dict[str, Any]] = []
    exclusion_records: list[dict[str, Any]] = []
    rot_candidate_ids = 0
    control_only_ids = 0
    unmapped_ids = 0

    def add_exclusion(source_id: str, reason: str, label_class: str) -> None:
        exclusion_records.append(
            {
                "source_id_sha256": _source_id_sha256(source_id),
                "namespace": "ASASSN-V",
                "source_class": label_class,
                "exclusion_reason": reason,
                "source_row_count": id_row_counts[source_id],
                "bands": ";".join(sorted(id_bands[source_id])),
            }
        )

    for source_id in asassn_ids:
        labels = id_classes[source_id]
        if len(labels) != 1:
            conflict_ids.add(source_id)
            add_exclusion(
                source_id,
                "CONFLICTING_CLASS_LABELS",
                ";".join(sorted(labels)),
            )
            continue

        label_class = next(iter(labels))
        try:
            parse_asassn_v_identifier(source_id)
        except ValueError:
            unparseable_ids.add(source_id)
            add_exclusion(
                source_id,
                "UNPARSEABLE_COORDINATE_DESIGNATION",
                label_class,
            )
            continue

        parseable_single_label_ids += 1
        source_class_counts[label_class] += 1
        normalized_label = label_class.casefold().replace("-", "").replace("_", "")

        if normalized_label in CONTROL_LABELS:
            control_only_ids += 1
            add_exclusion(
                source_id,
                "NON_VARIABLE_CONTROL_NOT_A_TARGET_CLASS",
                label_class,
            )
            continue

        if label_class == "ROT":
            rot_candidate_ids += 1
            add_exclusion(
                source_id,
                "ROT_MAPPING_PENDING_ASTROPHYSICS_REVIEW",
                label_class,
            )
            continue

        mapping = ASASSN_V_TARGET_MAP.get(label_class)
        if mapping is None:
            unmapped_ids += 1
            add_exclusion(
                source_id,
                "UNMAPPED_OR_UNEXPECTED_ASASSN_V_LABEL",
                label_class,
            )
            continue

        cohort_records.append(
            {
                "source_id": source_id,
                "source_id_sha256": _source_id_sha256(source_id),
                "source_class": label_class,
                "target_class": mapping["target_class"],
                "mapping_status": mapping["mapping_status"],
                "bands": sorted(id_bands[source_id]),
                "source_row_count": id_row_counts[source_id],
            }
        )

    expected_counts = {
        "asassn_v_unique_ids": len(asassn_ids),
        "asassn_v_conflict_ids": len(conflict_ids),
        "asassn_v_unparseable_ids": len(unparseable_ids),
        "asassn_v_eligible_ids": parseable_single_label_ids,
    }
    for key, actual in expected_counts.items():
        expected = audit_manifest.get(key)
        if expected != actual:
            raise SourceAuditError(
                f"Independent cohort pass disagrees with source audit for {key}: "
                f"audit={expected}, cohort={actual}"
            )

    if not cohort_records:
        raise SourceAuditError("No ASASSN-V source IDs passed the cohort filters.")

    assignment_rows: list[dict[str, Any]] = []
    split_class_counts: dict[str, dict[str, int]] = {
        "train": {},
        "validation": {},
        "test": {},
    }
    split_counts = {"train": 0, "validation": 0, "test": 0}
    records_by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in cohort_records:
        records_by_class[record["source_class"]].append(record)

    for source_class in sorted(records_by_class):
        class_records = sorted(
            records_by_class[source_class],
            key=lambda item: hashlib.sha256(
                f"{seed}|{item['source_id']}".encode()
            ).hexdigest(),
        )
        count = len(class_records)
        train_count = int(count * train_fraction)
        validation_count = int(count * validation_fraction)
        split_boundaries = {
            "train": train_count,
            "validation": train_count + validation_count,
        }
        for index, record in enumerate(class_records):
            if index < split_boundaries["train"]:
                split = "train"
            elif index < split_boundaries["validation"]:
                split = "validation"
            else:
                split = "test"
            assignment_rows.append(
                {
                    "source_id_sha256": record["source_id_sha256"],
                    "source_class": record["source_class"],
                    "target_class": record["target_class"],
                    "mapping_status": record["mapping_status"],
                    "split": split,
                    "source_row_count": record["source_row_count"],
                    "bands": ";".join(record["bands"]),
                }
            )
            split_counts[split] += 1
            split_class_counts[split][source_class] = (
                split_class_counts[split].get(source_class, 0) + 1
            )

    assignment_rows.sort(
        key=lambda item: (item["source_class"], item["source_id_sha256"])
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    assignment_path = output_dir / "wks02_leaves_asassn_v_group_split_assignments.csv"
    with assignment_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "source_id_sha256",
                "source_class",
                "target_class",
                "mapping_status",
                "split",
                "source_row_count",
                "bands",
            ],
        )
        writer.writeheader()
        writer.writerows(assignment_rows)

    exclusion_path = output_dir / "wks02_leaves_asassn_v_exclusion_ledger.csv"
    with exclusion_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "source_id_sha256",
                "namespace",
                "source_class",
                "exclusion_reason",
                "source_row_count",
                "bands",
            ],
        )
        writer.writeheader()
        writer.writerows(
            sorted(
                exclusion_records,
                key=lambda item: (item["exclusion_reason"], item["source_id_sha256"]),
            )
        )

    group_splits: dict[str, set[str]] = defaultdict(set)
    for item in assignment_rows:
        group_splits[item["source_id_sha256"]].add(item["split"])
    cross_split_overlap = sum(len(splits) > 1 for splits in group_splits.values())
    if cross_split_overlap:
        raise SourceAuditError("A source-ID group appears in more than one split.")

    split_hashes = {}
    for split in ("train", "validation", "test"):
        id_hashes = sorted(
            item["source_id_sha256"]
            for item in assignment_rows
            if item["split"] == split
        )
        split_hashes[split] = hashlib.sha256(
            ("\n".join(id_hashes) + ("\n" if id_hashes else "")).encode("utf-8")
        ).hexdigest()

    assignment_hash, assignment_size = _sha256_file(assignment_path)
    exclusion_hash, exclusion_size = _sha256_file(exclusion_path)
    cohort_class_counts = dict(
        sorted(Counter(item["source_class"] for item in cohort_records).items())
    )
    target_class_counts = dict(
        sorted(Counter(item["target_class"] for item in cohort_records).items())
    )
    excluded_namespace_counts = {
        key: value for key, value in sorted(namespaces.items()) if key != "ASASSN-V"
    }
    split_manifest = {
        "schema_version": "wks02-leaves-asassn-v-group-split-v1",
        "status": "GROUP_SPLIT_GENERATED_SOURCE_NATIVE_ONLY",
        "source_file_sha256": source_hash,
        "source_id_group_key": "exact ASASSN-V source ID; all bands for one ID remain together",
        "split_method": "deterministic SHA-256 rank within each source class",
        "seed": seed,
        "fractions": {
            "train": train_fraction,
            "validation": validation_fraction,
            "test": 1.0 - train_fraction - validation_fraction,
        },
        "group_count": len(assignment_rows),
        "split_counts": split_counts,
        "split_class_counts": split_class_counts,
        "split_source_id_hashes": split_hashes,
        "cross_split_group_overlap_count": cross_split_overlap,
        "assignment_file": assignment_path.name,
        "assignment_file_sha256": assignment_hash,
        "assignment_file_size_bytes": assignment_size,
        "source_native_identity_only": True,
        "cross_survey_identity_status": "CANDIDATE_ONLY_NOT_CONFIRMED",
        "independent_evaluation_approval": "NOT_GRANTED",
        "training_approval": "NOT_GRANTED",
    }
    split_manifest_path = output_dir / "wks02_leaves_asassn_v_group_split_manifest.json"
    split_manifest_path.write_text(
        json.dumps(split_manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    split_manifest_hash, split_manifest_size = _sha256_file(split_manifest_path)

    cohort_manifest = {
        "schema_version": "wks02-leaves-asassn-v-cohort-v1",
        "status": "CANDIDATE_COHORT_BUILT_PENDING_OWNER_APPROVAL",
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "source": {
            "name": "LEAVES DR1",
            "record_url": NADC_RECORD,
            "doi": NADC_DOI,
            "citation": NADC_CITATION,
            "file": input_csv.name,
            "file_size_bytes": file_size,
            "file_sha256": source_hash,
            "license": NADC_LICENSE,
            "license_url": NADC_LICENSE_URL,
            "paper_doi": "10.3847/1538-4365/ad33c6",
        },
        "active_wks02_subset": "ASASSN-V namespace only",
        "included_namespaces": ["ASASSN-V"],
        "excluded_namespace_unique_ids": excluded_namespace_counts,
        "counts": {
            "source_rows": audit_manifest["row_count"],
            "source_unique_ids": audit_manifest["unique_id_count"],
            "asassn_v_unique_ids": len(asassn_ids),
            "asassn_v_conflict_ids": len(conflict_ids),
            "asassn_v_unparseable_ids": len(unparseable_ids),
            "asassn_v_parseable_single_label_ids": parseable_single_label_ids,
            "candidate_cohort_groups": len(cohort_records),
            "candidate_rot_holdout_ids": rot_candidate_ids,
            "control_only_ids": control_only_ids,
            "unmapped_asassn_v_ids": unmapped_ids,
            "candidate_cohort_rows": sum(
                item["source_row_count"] for item in cohort_records
            ),
        },
        "asassn_v_source_class_counts": dict(sorted(source_class_counts.items())),
        "candidate_cohort_source_class_counts": cohort_class_counts,
        "candidate_cohort_target_class_counts": target_class_counts,
        "candidate_target_classes_covered": sorted(target_class_counts),
        "candidate_target_classes_not_covered": [
            item
            for item in [
                "SNIa",
                "SNIbc",
                "SNII",
                "SLSN",
                "QSO",
                "AGN",
                "Blazar",
                "CV/Nova",
                "YSO",
                "Periodic-Other",
            ]
            if item not in target_class_counts
        ],
        "label_crosswalk": {
            "EA": {"target_class": "E", "mapping_status": "NARROWER_THAN_TARGET"},
            "EW": {"target_class": "E", "mapping_status": "NARROWER_THAN_TARGET"},
            "RRAB": {"target_class": "RRL", "mapping_status": "NARROWER_THAN_TARGET"},
            "RRC": {"target_class": "RRL", "mapping_status": "NARROWER_THAN_TARGET"},
            "CEP": {"target_class": "CEP", "mapping_status": "EXACT"},
            "SR": {"target_class": "LPV", "mapping_status": "NARROWER_THAN_TARGET"},
            "M": {"target_class": "LPV", "mapping_status": "NARROWER_THAN_TARGET"},
            "DSCT": {"target_class": "DSCT", "mapping_status": "EXACT"},
            "ROT": ROT_CANDIDATE_MAPPING,
            "Non-var": {"target_class": None, "mapping_status": "CONTROL_ONLY"},
        },
        "label_provenance": {
            "origin": "ASAS-SN Catalog of Variable Stars X",
            "label_type": "catalogue-derived",
            "selection_threshold": "ASAS-SN classification probability >= 0.99",
            "independent_spectroscopic_truth": False,
            "non_variable_control": "Excluded; not a confirmed negative-truth class.",
        },
        "rights": {
            "nadc_record_license": "CC BY 4.0",
            "gaia_component": "Excluded; upstream CC BY-NC 3.0 IGO terms apply.",
            "ztf_component": "Excluded from the active Preview 6 WKS-02 cohort by scope decision.",
            "asassn_v_subset": "Candidate subset under the NADC CC BY 4.0 record; attribution required; explicit owner scope/rights approval remains pending.",
        },
        "identity_policy": {
            "canonical_group_key": "exact ASASSN-V source ID string",
            "all_bands_in_one_group": True,
            "coordinate_equinox": "J2000.0",
            "coordinate_reference_epoch_jyear": None,
            "coordinate_reference_epoch_status": "UNKNOWN_NOT_PROVIDED",
            "proper_motion_applied": False,
            "dr24_association": "Bounded 100-object and 90-object stratified candidate searches only; no physical identity confirmed.",
            "cross_survey_aliases": "Not merged; unmatched and ambiguous candidate links remain separate.",
        },
        "photometry": {
            "label_csv_contains_light_curves": False,
            "light_curve_archives_downloaded": False,
            "reason": "The 100k-lightcurve target is deferred until after Preview 6.",
        },
        "group_split": {
            "manifest_file": split_manifest_path.name,
            "manifest_sha256": split_manifest_hash,
            "manifest_size_bytes": split_manifest_size,
            "assignment_file": assignment_path.name,
            "assignment_sha256": assignment_hash,
            "assignment_size_bytes": assignment_size,
            "exclusion_ledger_file": exclusion_path.name,
            "exclusion_ledger_sha256": exclusion_hash,
            "exclusion_ledger_size_bytes": exclusion_size,
            "cross_split_group_overlap_count": cross_split_overlap,
            "source_native_identity_only": True,
        },
        "gates": {
            "exact_source_hash": "PASS",
            "source_row_and_namespace_audit": "PASS",
            "source_native_group_split": "PASS",
            "cross_survey_identity": "PARTIAL_CANDIDATE_ONLY",
            "taxonomy_review": "PENDING_ASTROPHYSICS_REVIEW",
            "rights_and_scope": "PENDING_OWNER_APPROVAL",
            "training_approval": "NOT_GRANTED",
            "independent_evaluation_approval": "NOT_GRANTED",
        },
        "owner_decision_required": True,
        "training_approval": "NOT_GRANTED",
        "independent_evaluation_approval": "NOT_GRANTED",
        "limitations": [
            "This is a label-source cohort manifest; it does not contain photometry or model features.",
            "Only the ASASSN-V namespace is included. GaiaID, ZTFJ and AP/non-variable controls are excluded.",
            "The 81 conflicting ASASSN-V IDs and 409 unparseable ASASSN-V IDs are excluded in full.",
            "ROT is retained as a candidate mapping to Periodic-Other but excluded from the split pending astrophysics review.",
            "The split is source-native by exact ASASSN-V ID. It does not claim cross-survey physical identity resolution.",
            "LEAVES labels are catalogue-derived and are not independent astrophysical ground truth.",
        ],
    }
    cohort_manifest_path = output_dir / "wks02_leaves_asassn_v_cohort_manifest.json"
    cohort_manifest_path.write_text(
        json.dumps(cohort_manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return {
        "status": cohort_manifest["status"],
        "cohort_group_count": len(cohort_records),
        "source_class_counts": cohort_class_counts,
        "target_class_counts": target_class_counts,
        "rot_candidate_ids": rot_candidate_ids,
        "control_only_ids": control_only_ids,
        "unmapped_ids": unmapped_ids,
        "cross_split_group_overlap_count": cross_split_overlap,
        "cohort_manifest": cohort_manifest_path.name,
        "group_split_manifest": split_manifest_path.name,
        "group_split_assignments": assignment_path.name,
        "exclusion_ledger": exclusion_path.name,
    }


def run_dr24_candidate_search(sample_path: Path, output_dir: Path) -> dict[str, Any]:
    """Search DR24 Objects Table within 10 arcsec; preserve all candidates."""
    try:
        import lsdb
    except ImportError as exc:
        raise RuntimeError("DR24 matching requires lsdb==0.10.4 and s3fs.") from exc

    with sample_path.open("r", encoding="utf-8", newline="") as stream:
        sample = list(csv.DictReader(stream))

    catalog = lsdb.open_catalog(DR24_OBJECTS_HATS, columns=list(DR24_COLUMNS))
    candidate_rows: list[dict[str, Any]] = []
    per_source: list[dict[str, Any]] = []
    query_errors: list[dict[str, str]] = []

    for item in sample:
        source_id = item["source_id"]
        ra_deg = float(item["ra_deg"])
        dec_deg = float(item["dec_deg"])
        try:
            frame = catalog.cone_search(
                ra=ra_deg,
                dec=dec_deg,
                radius_arcsec=SENSITIVITY_RADIUS_ARCSEC,
            ).compute()
            if "oid" not in frame.columns:
                frame = frame.reset_index()
            if "oid" not in frame.columns:
                raise RuntimeError("DR24 Objects Table result has no OID column.")

            source_candidates: list[dict[str, Any]] = []
            for row in frame.to_dict(orient="records"):
                if row.get("oid") is None:
                    continue
                dr24_ra = float(row["ra"])
                dr24_dec = float(row["dec"])
                separation = angular_separation_arcsec(
                    ra_deg, dec_deg, dr24_ra, dr24_dec
                )
                if separation > SENSITIVITY_RADIUS_ARCSEC:
                    continue
                candidate = {
                    "source_id": source_id,
                    "source_class": item["label_class"],
                    "source_bands": ";".join(item["bands"]),
                    "source_ra_j2000_deg": ra_deg,
                    "source_dec_j2000_deg": dec_deg,
                    "dr24_oid": int(row["oid"]),
                    "dr24_ra_deg": dr24_ra,
                    "dr24_dec_deg": dr24_dec,
                    "ngoodobsrel": (
                        int(row["ngoodobsrel"])
                        if row.get("ngoodobsrel") is not None
                        else None
                    ),
                    "filtercode": str(row["filtercode"]),
                    "separation_arcsec": separation,
                    "within_1_arcsec": separation <= PRIMARY_RADIUS_ARCSEC,
                }
                source_candidates.append(candidate)
                candidate_rows.append(candidate)

            within_1 = sum(c["within_1_arcsec"] for c in source_candidates)
            within_10 = len(source_candidates)
            per_source.append(
                {
                    "source_id": source_id,
                    "label_class": item["label_class"],
                    "candidate_count_within_1_arcsec": within_1,
                    "candidate_count_within_10_arcsec": within_10,
                    "candidate_status": classify_candidate_counts(within_1, within_10),
                    "candidate_oids": sorted(
                        {c["dr24_oid"] for c in source_candidates}
                    ),
                }
            )
        except Exception as exc:  # noqa: BLE001 - retain each source-specific query failure
            query_errors.append(
                {"source_id": source_id, "error": f"{type(exc).__name__}: {exc}"}
            )
            per_source.append(
                {
                    "source_id": source_id,
                    "label_class": item["label_class"],
                    "candidate_count_within_1_arcsec": None,
                    "candidate_count_within_10_arcsec": None,
                    "candidate_status": "QUERY_ERROR",
                    "candidate_oids": [],
                }
            )

    oid_sources: dict[int, set[str]] = defaultdict(set)
    for candidate in candidate_rows:
        oid_sources[candidate["dr24_oid"]].add(candidate["source_id"])
    shared_oids = {
        oid for oid, source_ids in oid_sources.items() if len(source_ids) > 1
    }
    for candidate in candidate_rows:
        candidate["shared_oid_candidate"] = candidate["dr24_oid"] in shared_oids
        candidate["source_candidate_count_for_oid"] = len(
            oid_sources[candidate["dr24_oid"]]
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    candidates_path = output_dir / "wks02_leaves_dr24_oid_candidates.csv"
    with candidates_path.open("w", encoding="utf-8", newline="") as stream:
        fieldnames = [
            "source_id",
            "source_class",
            "source_bands",
            "source_ra_j2000_deg",
            "source_dec_j2000_deg",
            "dr24_oid",
            "dr24_ra_deg",
            "dr24_dec_deg",
            "ngoodobsrel",
            "filtercode",
            "separation_arcsec",
            "within_1_arcsec",
            "shared_oid_candidate",
            "source_candidate_count_for_oid",
        ]
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(candidate_rows)

    status_counts = Counter(item["candidate_status"] for item in per_source)
    result = {
        "status": (
            "CANDIDATE_SEARCH_COMPLETED" if not query_errors else "PARTIAL_QUERY_ERRORS"
        ),
        "identity_confirmed": False,
        "source_count": len(sample),
        "source_rows_with_candidates": sum(
            int(item["candidate_count_within_10_arcsec"] or 0) > 0
            for item in per_source
        ),
        "unique_dr24_oids": len(oid_sources),
        "shared_oid_candidates": len(shared_oids),
        "candidate_status_counts": dict(sorted(status_counts.items())),
        "query_error_count": len(query_errors),
        "query_errors": query_errors,
        "per_source": per_source,
        "candidate_file": candidates_path.name,
        "primary_radius_arcsec": PRIMARY_RADIUS_ARCSEC,
        "sensitivity_radius_arcsec": SENSITIVITY_RADIUS_ARCSEC,
        "catalog": "IRSA ZTF DR24 Objects Table HATS",
        "coordinate_metadata": {
            "designation_coordinate_equinox": "J2000.0",
            "astrometric_reference_epoch_jyear": None,
            "astrometric_reference_epoch_status": "UNKNOWN_NOT_PROVIDED",
            "proper_motion_applied": False,
        },
        "catalog_path": DR24_OBJECTS_HATS,
        "columns": list(DR24_COLUMNS),
        "limitations": [
            "A positional candidate is not a confirmed physical-source identity.",
            "The 1 arcsec radius is the primary diagnostic; 10 arcsec is a sensitivity envelope only.",
            "J2000 in the source designation is the coordinate equinox, not a known position epoch; no proper-motion propagation was applied.",
            "ZTF OIDs are defined per filter, field and quadrant; multiple OIDs may represent one astrophysical source.",
            "All candidate OIDs, separations and shared-OID cases are retained; no nearest-only join is performed.",
            "The Objects Table search does not prove that a corresponding light curve exists.",
            "No model training, calibration, anomaly detection or production ingestion is performed.",
        ],
    }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-csv", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--expected-sha256", default=EXPECTED_SUPPLIED_CSV_SHA256)
    parser.add_argument("--sample-size", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261130)
    parser.add_argument(
        "--sample-strategy", choices=("random", "stratified"), default="random"
    )
    parser.add_argument("--samples-per-class", type=int, default=10)
    parser.add_argument("--match-dr24", action="store_true")
    parser.add_argument("--build-asassn-v-cohort", action="store_true")
    parser.add_argument("--split-seed", type=int, default=20261220)
    parser.add_argument("--train-fraction", type=float, default=0.8)
    parser.add_argument("--validation-fraction", type=float, default=0.1)
    args = parser.parse_args()

    if args.sample_size < 1 or args.sample_size > 100:
        parser.error("--sample-size must be between 1 and 100")
    if len(args.expected_sha256) != 64:
        parser.error("--expected-sha256 must be a 64-character SHA-256 digest")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = audit_source_csv(
        args.input_csv,
        args.output_dir,
        sample_size=args.sample_size,
        seed=args.seed,
        expected_sha256=args.expected_sha256,
        sample_strategy=args.sample_strategy,
        samples_per_class=args.samples_per_class,
    )

    if args.build_asassn_v_cohort:
        manifest["asassn_v_cohort"] = build_asassn_v_cohort(
            args.input_csv,
            args.output_dir,
            manifest,
            seed=args.split_seed,
            train_fraction=args.train_fraction,
            validation_fraction=args.validation_fraction,
        )

    if args.match_dr24:
        if not manifest["source_hash_match"]:
            manifest["dr24_match"] = {
                "status": "NOT_RUN_SOURCE_HASH_MISMATCH",
                "identity_confirmed": False,
            }
        else:
            sample_path = args.output_dir / manifest["sample_file"]
            try:
                manifest["dr24_match"] = run_dr24_candidate_search(
                    sample_path, args.output_dir
                )
            except Exception as exc:  # noqa: BLE001 - serialize acquisition failure
                manifest["dr24_match"] = {
                    "status": "FAILED",
                    "identity_confirmed": False,
                    "error": f"{type(exc).__name__}: {exc}",
                }

    manifest_path = args.output_dir / "wks02_leaves_source_audit.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
