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
    """Decode the J2000 coordinate encoded in an ASASSN-V designation."""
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

    # Catalogue designations are rounded to fixed precision. A seconds
    # component of exactly 60.0 is a valid rounded boundary and must carry
    # into the next minute rather than causing the whole source to be dropped.
    if rah > 23 or ram > 59 or not 0.0 <= ras <= 60.0:
        raise ValueError(f"Invalid right ascension in {source_id!r}")
    if decd > 90 or decm > 59 or not 0.0 <= decs <= 60.0:
        raise ValueError(f"Invalid declination in {source_id!r}")

    ra_total_seconds = (rah * 3600.0 + ram * 60.0 + ras) % 86400.0
    dec_total_arcseconds = decd * 3600.0 + decm * 60.0 + decs
    if dec_total_arcseconds > 90.0 * 3600.0:
        raise ValueError(f"Invalid polar declination in {source_id!r}")

    ra_deg = 15.0 * (ra_total_seconds / 3600.0)
    dec_deg = sign * (dec_total_arcseconds / 3600.0)
    return ra_deg, dec_deg


def parse_ztfj_identifier(source_id: str) -> tuple[float, float]:
    """Decode the J2000 coordinate encoded in a ZTFJ designation."""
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

    # Catalogue designations are rounded to fixed precision. A seconds
    # component of exactly 60.0 is a valid rounded boundary and must carry
    # into the next minute rather than causing the whole source to be dropped.
    if rah > 23 or ram > 59 or not 0.0 <= ras <= 60.0:
        raise ValueError(f"Invalid right ascension in {source_id!r}")
    if decd > 90 or decm > 59 or not 0.0 <= decs <= 60.0:
        raise ValueError(f"Invalid declination in {source_id!r}")

    ra_total_seconds = (rah * 3600.0 + ram * 60.0 + ras) % 86400.0
    dec_total_arcseconds = decd * 3600.0 + decm * 60.0 + decs
    if dec_total_arcseconds > 90.0 * 3600.0:
        raise ValueError(f"Invalid polar declination in {source_id!r}")

    ra_deg = 15.0 * (ra_total_seconds / 3600.0)
    dec_deg = sign * (dec_total_arcseconds / 3600.0)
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
                "coordinate_epoch": "J2000",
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
                "coordinate_epoch",
                "label_evidence",
            ],
        )
        writer.writeheader()
        for item in sample:
            writer.writerow({**item, "bands": ";".join(item["bands"])})

    ztfj_eligible_by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
    ztfj_exclusion_records: list[dict[str, Any]] = []
    ztfj_conflict_ids = 0
    ztfj_unparseable_ids = 0
    ztfj_non_leaf_ids = 0
    ztfj_ids = [
        source_id for source_id in id_classes if source_namespace(source_id) == "ZTFJ"
    ]
    for source_id in ztfj_ids:
        labels = id_classes[source_id]
        if len(labels) != 1:
            ztfj_conflict_ids += 1
            ztfj_exclusion_records.append(
                {
                    "source_id": source_id,
                    "namespace": "ZTFJ",
                    "exclusion_reason": "CONFLICTING_CLASS_LABELS",
                    "classes": ";".join(sorted(labels)),
                    "bands": ";".join(sorted(id_bands[source_id])),
                    "source_row_count": id_row_counts[source_id],
                }
            )
            continue
        label_class = next(iter(labels))
        if label_class not in ZTFJ_LEAF_CLASSES:
            ztfj_non_leaf_ids += 1
            ztfj_exclusion_records.append(
                {
                    "source_id": source_id,
                    "namespace": "ZTFJ",
                    "exclusion_reason": "NON_LEAF_OR_NON_VARIABLE_LABEL",
                    "classes": label_class,
                    "bands": ";".join(sorted(id_bands[source_id])),
                    "source_row_count": id_row_counts[source_id],
                }
            )
            continue
        try:
            ra_deg, dec_deg = parse_ztfj_identifier(source_id)
        except ValueError:
            ztfj_unparseable_ids += 1
            ztfj_exclusion_records.append(
                {
                    "source_id": source_id,
                    "namespace": "ZTFJ",
                    "exclusion_reason": "UNPARSEABLE_COORDINATE_DESIGNATION",
                    "classes": label_class,
                    "bands": ";".join(sorted(id_bands[source_id])),
                    "source_row_count": id_row_counts[source_id],
                }
            )
            continue
        ztfj_eligible_by_class[label_class].append(
            {
                "source_id": source_id,
                "ra_deg": ra_deg,
                "dec_deg": dec_deg,
                "label_class": label_class,
                "bands": sorted(id_bands[source_id]),
                "coordinate_epoch": "J2000",
                "label_evidence": "LEAVES DR1 ZTF catalogue-derived label; not spectroscopic ground truth",
            }
        )

    ztfj_rng = random.Random(seed)
    ztfj_sample: list[dict[str, Any]] = []
    for label_class in sorted(ZTFJ_LEAF_CLASSES):
        class_items = sorted(
            ztfj_eligible_by_class.get(label_class, []),
            key=lambda item: item["source_id"],
        )
        ztfj_sample.extend(
            ztfj_rng.sample(class_items, min(samples_per_class, len(class_items)))
        )
    if len(ztfj_sample) > sample_size:
        raise SourceAuditError(
            "ZTFJ stratified sample exceeds sample_size; increase sample_size "
            "or reduce samples_per_class."
        )
    ztfj_sample.sort(key=lambda item: item["source_id"])
    ztfj_sample_class_counts = dict(
        sorted(Counter(item["label_class"] for item in ztfj_sample).items())
    )

    ztfj_sample_path = output_dir / "wks02_leaves_ztfj_sample.csv"
    with ztfj_sample_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "source_id",
                "ra_deg",
                "dec_deg",
                "label_class",
                "bands",
                "coordinate_epoch",
                "label_evidence",
            ],
        )
        writer.writeheader()
        for item in ztfj_sample:
            writer.writerow({**item, "bands": ";".join(item["bands"])})

    ztfj_exclusions_path = output_dir / "wks02_leaves_ztfj_exclusions.csv"
    with ztfj_exclusions_path.open("w", encoding="utf-8", newline="") as stream:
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
                ztfj_exclusion_records,
                key=lambda item: (item["exclusion_reason"], item["source_id"]),
            )
        )

    ztfj_sample_manifest = {
        "status": "SAMPLE_READY" if ztfj_sample else "NO_ELIGIBLE_ZTFJ_IDS",
        "namespace": "ZTFJ",
        "sample_strategy": "stratified_leaf_classes",
        "sample_seed": seed,
        "samples_per_class": samples_per_class,
        "requested_sample_size": sample_size,
        "actual_sample_size": len(ztfj_sample),
        "unique_ids": len(ztfj_ids),
        "conflict_ids": ztfj_conflict_ids,
        "unparseable_ids": ztfj_unparseable_ids,
        "non_leaf_or_non_variable_ids": ztfj_non_leaf_ids,
        "eligible_leaf_ids": sum(
            len(items) for items in ztfj_eligible_by_class.values()
        ),
        "sample_class_counts": ztfj_sample_class_counts,
        "sample_file": ztfj_sample_path.name,
        "sample_ids": [item["source_id"] for item in ztfj_sample],
        "exclusions_file": ztfj_exclusions_path.name,
        "exclusion_counts": dict(
            sorted(
                Counter(
                    item["exclusion_reason"] for item in ztfj_exclusion_records
                ).items()
            )
        ),
        "coordinate_semantics": "J2000 coordinates decoded from ZTFJ designations; no proper-motion propagation applied",
        "label_semantics": "catalogue-derived LEAVES labels; not independent spectroscopic ground truth",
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
        "sample_seed": seed,
        "sample_strategy": sample_strategy,
        "samples_per_class": samples_per_class
        if sample_strategy == "stratified"
        else None,
        "sample_class_counts": sample_class_counts,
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
            "Coordinates are decoded from J2000 source designations; no proper-motion propagation is applied.",
            "No ZTFJ/CPVS, GaiaID, or AP/non-variable rows are included in this sample.",
            "No model training or production ingestion is performed.",
        ],
    }
    return manifest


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
        "catalog_path": DR24_OBJECTS_HATS,
        "columns": list(DR24_COLUMNS),
        "limitations": [
            "A positional candidate is not a confirmed physical-source identity.",
            "The 1 arcsec radius is the primary diagnostic; 10 arcsec is a sensitivity envelope only.",
            "No proper-motion propagation was applied to J2000 source designation coordinates.",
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
    parser.add_argument("--match-ztfj-dr24", action="store_true")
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

    if args.match_ztfj_dr24:
        if not manifest["source_hash_match"]:
            ztfj_match = {
                "status": "NOT_RUN_SOURCE_HASH_MISMATCH",
                "identity_confirmed": False,
            }
        else:
            ztfj_sample_path = args.output_dir / manifest["ztfj_sample"]["sample_file"]
            ztfj_output_dir = args.output_dir / "ztfj_dr24"
            try:
                ztfj_match = run_dr24_candidate_search(
                    ztfj_sample_path, ztfj_output_dir
                )
            except Exception as exc:  # noqa: BLE001 - serialize acquisition failure
                ztfj_match = {
                    "status": "FAILED",
                    "identity_confirmed": False,
                    "error": f"{type(exc).__name__}: {exc}",
                }
        manifest["ztfj_dr24_match"] = ztfj_match
        ztfj_audit = {
            "schema_version": "wks02-leaves-ztfj-dr24-audit-v1",
            "source": manifest["source"],
            "source_file_sha256": manifest["source_file_sha256"],
            "source_hash_match": manifest["source_hash_match"],
            "ztfj_sample": manifest["ztfj_sample"],
            "dr24_match": ztfj_match,
            "identity_confirmed": False,
            "limitations": [
                "The sample contains only the nine declared LEAVES leaf classes; parent and non-variable labels are excluded.",
                "ZTFJ coordinates are decoded from J2000 designations; proper motion is not applied.",
                "A positional OID candidate is not a confirmed physical identity.",
                "No model training or production ingestion is performed.",
            ],
        }
        (args.output_dir / "wks02_leaves_ztfj_source_audit.json").write_text(
            json.dumps(ztfj_audit, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    manifest_path = args.output_dir / "wks02_leaves_source_audit.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
