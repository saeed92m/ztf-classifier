"""ASASSN-V-only labelled-source audit and bounded DR24 candidate association.

This research utility processes only ASASSN-V label rows from the LEAVES CSV.
Other source rows are discarded before class, band, coordinate or identifier
analysis. It does not retrieve light curves, train a model or confirm identity.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import re
import tempfile
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import requests

NADC_CSV = "https://nadc.china-vo.org/res/file_upload/download?id=47413"
NADC_DOI = "10.12149/100962"
NADC_LICENSE = "CC BY 4.0"
EXPECTED_SOURCE_SHA256 = (
    "ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8"
)
MAX_SOURCE_BYTES = 50 * 1024 * 1024
DR24_OBJECTS_HATS = (
    "s3://ipac-irsa-ztf/ztf/enhanced/dr24/objects/hats/ztf_dr24_objects-hats"
)
DR24_COLUMNS = ("oid", "ra", "dec", "ngoodobsrel", "filtercode")
PRIMARY_RADIUS_ARCSEC = 1.0
SENSITIVITY_RADIUS_ARCSEC = 10.0
ASASSN_V_LEAF_CLASSES = {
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
}
ASASSN_PATTERN = re.compile(
    r"^ASASSN-V\s+J"
    r"(?P<rah>\d{2})(?P<ram>\d{2})(?P<ras>\d{2}(?:\.\d+)?)"
    r"(?P<sign>[+-])"
    r"(?P<decd>\d{2})(?P<decm>\d{2})(?P<decs>\d{2}(?:\.\d+)?)$",
    re.IGNORECASE,
)


class SourceAuditError(RuntimeError):
    """Raised when source data cannot be processed safely."""


def parse_asassn_v_identifier(source_id: str) -> tuple[float, float]:
    """Decode an ASASSN-V J2000 designation, including rounded 60.0 seconds."""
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

    if rah > 23 or ram > 59 or not 0.0 <= ras <= 60.0:
        raise ValueError(f"Invalid right ascension in {source_id!r}")
    if decd > 90 or decm > 59 or not 0.0 <= decs <= 60.0:
        raise ValueError(f"Invalid declination in {source_id!r}")

    ra_deg = 15.0 * (rah + ram / 60.0 + ras / 3600.0)
    ra_deg %= 360.0
    dec_abs = decd + decm / 60.0 + decs / 3600.0
    if dec_abs > 90.0:
        raise ValueError(f"Invalid polar declination in {source_id!r}")
    dec_deg = sign * dec_abs
    return ra_deg, dec_deg


def angular_separation_arcsec(
    ra1_deg: float, dec1_deg: float, ra2_deg: float, dec2_deg: float
) -> float:
    """Return a numerically stable great-circle separation in arcseconds.

    The haversine form avoids the loss of precision that occurs when applying
    acos to a cosine rounded close to one for very small angular separations.
    """
    ra1 = math.radians(ra1_deg)
    dec1 = math.radians(dec1_deg)
    ra2 = math.radians(ra2_deg)
    dec2 = math.radians(dec2_deg)
    delta_ra = (ra2 - ra1 + math.pi) % (2.0 * math.pi) - math.pi
    delta_dec = dec2 - dec1
    haversine = (
        math.sin(delta_dec / 2.0) ** 2
        + math.cos(dec1) * math.cos(dec2) * math.sin(delta_ra / 2.0) ** 2
    )
    haversine = max(0.0, min(1.0, haversine))
    central_angle = 2.0 * math.atan2(
        math.sqrt(haversine), math.sqrt(1.0 - haversine)
    )
    return math.degrees(central_angle) * 3600.0


def _normalized_column(name: str) -> str:
    return name.strip().casefold().replace("-", "_").replace(" ", "_")


def infer_asassn_columns(
    fieldnames: list[str], preview: list[dict[str, str]]
) -> dict[str, str]:
    """Infer the three CSV columns using only ASASSN-V rows."""
    if len(fieldnames) != 3:
        raise SourceAuditError("Expected the three-column published label CSV.")

    id_col = next(
        (
            name
            for name in fieldnames
            if _normalized_column(name)
            in {"id", "source_id", "sourceid", "object_id", "objectid"}
        ),
        None,
    )
    if id_col is None:
        scores = {
            name: sum(
                (row.get(name) or "").strip().upper().startswith("ASASSN-V")
                for row in preview
            )
            for name in fieldnames
        }
        id_col = max(scores, key=scores.get)
        if scores[id_col] == 0:
            raise SourceAuditError("Could not identify the ASASSN-V identifier column.")

    class_col = next(
        (
            name
            for name in fieldnames
            if _normalized_column(name) in {"class", "label", "type", "class_name"}
        ),
        None,
    )
    if class_col is None:
        class_scores = {
            name: sum(
                (row.get(id_col) or "").strip().upper().startswith("ASASSN-V")
                and (row.get(name) or "").strip() in ASASSN_V_LEAF_CLASSES
                for row in preview
            )
            for name in fieldnames
            if name != id_col
        }
        if not class_scores:
            raise SourceAuditError("Could not identify the ASASSN-V class column.")
        class_col = max(class_scores, key=class_scores.get)
        if class_scores[class_col] == 0:
            raise SourceAuditError(
                "Could not identify the ASASSN-V class column safely."
            )

    remaining = [name for name in fieldnames if name not in {id_col, class_col}]
    if len(remaining) != 1:
        raise SourceAuditError("Could not identify the ASASSN-V band column.")
    return {"id": id_col, "class": class_col, "band": remaining[0]}


def download_source_csv(path: Path) -> dict[str, Any]:
    """Download and hash-pin the official CSV with a strict size cap."""
    path.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    byte_count = 0
    with requests.get(NADC_CSV, stream=True, timeout=(20, 120)) as response:
        response.raise_for_status()
        with path.open("wb") as stream:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if not chunk:
                    continue
                byte_count += len(chunk)
                if byte_count > MAX_SOURCE_BYTES:
                    raise SourceAuditError(
                        "Source CSV exceeded the 50 MiB download cap."
                    )
                digest.update(chunk)
                stream.write(chunk)

    source_sha256 = digest.hexdigest()
    if source_sha256 != EXPECTED_SOURCE_SHA256:
        raise SourceAuditError(
            f"Official source hash mismatch: expected {EXPECTED_SOURCE_SHA256}, "
            f"received {source_sha256}."
        )
    return {
        "url": NADC_CSV,
        "doi": NADC_DOI,
        "license": NADC_LICENSE,
        "sha256": source_sha256,
        "size_bytes": byte_count,
        "hash_match": True,
    }


def read_asassn_v_labels(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Read only ASASSN-V rows; discard every other row before label parsing."""
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fieldnames = reader.fieldnames or []
        preview = list(itertools.islice(reader, 1000))
        columns = infer_asassn_columns(fieldnames, preview)

        id_classes: dict[str, set[str]] = defaultdict(set)
        id_bands: dict[str, set[str]] = defaultdict(set)
        id_rows: Counter[str] = Counter()
        invalid_ids: set[str] = set()
        seen_rows: set[tuple[str, str, str]] = set()
        exact_duplicate_rows = 0
        asassn_row_count = 0
        blank_rows = 0

        for row in itertools.chain(preview, reader):
            source_id = (row.get(columns["id"]) or "").strip()
            if not source_id.upper().startswith("ASASSN-V"):
                continue

            asassn_row_count += 1
            if None in row:
                raise SourceAuditError("An ASASSN-V row contains extra CSV fields.")

            label = (row.get(columns["class"]) or "").strip()
            band = (row.get(columns["band"]) or "").strip()
            if not label or not band:
                blank_rows += 1
                invalid_ids.add(source_id)
                continue

            normalized = (source_id, label, band)
            if normalized in seen_rows:
                exact_duplicate_rows += 1
            seen_rows.add(normalized)
            id_classes[source_id].add(label)
            id_bands[source_id].add(band)
            id_rows[source_id] += 1

    conflicts = []
    unsupported = []
    unparseable = []
    invalid = []
    eligible = []
    for source_id in sorted(id_classes):
        labels = id_classes[source_id]
        if source_id in invalid_ids:
            invalid.append(source_id)
            continue
        if len(labels) != 1:
            conflicts.append(source_id)
            continue
        label = next(iter(labels))
        if label not in ASASSN_V_LEAF_CLASSES:
            unsupported.append(source_id)
            continue
        try:
            ra_deg, dec_deg = parse_asassn_v_identifier(source_id)
        except ValueError:
            unparseable.append(source_id)
            continue
        eligible.append(
            {
                "source_id": source_id,
                "label_class": label,
                "ra_deg": ra_deg,
                "dec_deg": dec_deg,
                "bands": sorted(id_bands[source_id]),
                "source_row_count": id_rows[source_id],
                "coordinate_epoch": "J2000",
                "label_semantics": "ASAS-SN catalogue-derived; not spectroscopic ground truth",
            }
        )

    class_counts = dict(
        sorted(Counter(item["label_class"] for item in eligible).items())
    )
    stats = {
        "scope": "ASASSN-V rows only",
        "non_target_rows": "discarded after a prefix check; no coordinate parsing or class/band analysis",
        "asassn_v_row_count": asassn_row_count,
        "unique_asassn_v_ids": len(id_classes),
        "eligible_ids": len(eligible),
        "class_conflict_ids_excluded": len(conflicts),
        "unsupported_or_parent_label_ids_excluded": len(unsupported),
        "unparseable_coordinate_ids_excluded": len(unparseable),
        "blank_label_or_band_ids_excluded": len(invalid),
        "blank_asassn_v_rows": blank_rows,
        "exact_duplicate_asassn_v_rows": exact_duplicate_rows,
        "eligible_class_counts": class_counts,
        "excluded_id_samples": {
            "conflicts": conflicts[:20],
            "unsupported_or_parent_labels": unsupported[:20],
            "unparseable": unparseable[:20],
            "invalid": invalid[:20],
        },
    }
    return eligible, stats


def build_stratified_sample(
    eligible: list[dict[str, Any]], *, per_class: int, max_objects: int, seed: int
) -> list[dict[str, Any]]:
    """Build a deterministic class-stratified sample from eligible ASASSN-V IDs."""
    if per_class < 1 or max_objects < 1 or max_objects > 300:
        raise ValueError("Sample limits are outside the allowed bounds.")
    by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in eligible:
        by_class[item["label_class"]].append(item)

    rng = random.Random(seed)
    sample = []
    for label in sorted(by_class):
        values = by_class[label]
        sample.extend(rng.sample(values, min(per_class, len(values))))
    if not sample:
        raise SourceAuditError("No eligible ASASSN-V records remain for sampling.")
    if len(sample) > max_objects:
        raise ValueError(
            "Class-stratified sample exceeds max_objects; reduce per_class."
        )
    return sorted(sample, key=lambda item: item["source_id"])


def _normalized_filter(value: object) -> str:
    code = str(value).strip().lower()
    if code in {"zg", "g"}:
        return "g"
    if code in {"zr", "r"}:
        return "r"
    return "other"


def select_best_oids(
    sample: list[dict[str, Any]], candidates: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Select one nearest g/r OID per source; flag OIDs shared across sources."""
    oid_sources: dict[int, set[str]] = defaultdict(set)
    for candidate in candidates:
        if candidate["separation_arcsec"] <= PRIMARY_RADIUS_ARCSEC:
            oid_sources[int(candidate["dr24_oid"])].add(str(candidate["source_id"]))
    shared_oids = {
        oid for oid, source_ids in oid_sources.items() if len(source_ids) > 1
    }

    selected = []
    per_source = []
    for source in sample:
        source_id = source["source_id"]
        primary = [
            candidate
            for candidate in candidates
            if candidate["source_id"] == source_id
            and candidate["separation_arcsec"] <= PRIMARY_RADIUS_ARCSEC
        ]
        if any(int(item["dr24_oid"]) in shared_oids for item in primary):
            per_source.append(
                {
                    "source_id": source_id,
                    "label_class": source["label_class"],
                    "match_status": "SHARED_OID_CANDIDATE",
                    "g_oid": None,
                    "r_oid": None,
                    "g_separation_arcsec": None,
                    "r_separation_arcsec": None,
                }
            )
            continue

        best_by_band = {}
        for band in ("g", "r"):
            band_candidates = [
                item for item in primary if item["normalized_filter"] == band
            ]
            if band_candidates:
                best_by_band[band] = min(
                    band_candidates,
                    key=lambda item: (
                        float(item["separation_arcsec"]),
                        -int(item["ngoodobsrel"] or 0),
                        int(item["dr24_oid"]),
                    ),
                )

        status = (
            "BOTH_BANDS"
            if set(best_by_band) == {"g", "r"}
            else "G_ONLY"
            if "g" in best_by_band
            else "R_ONLY"
            if "r" in best_by_band
            else "NO_1ARCSEC_MATCH"
        )
        per_source.append(
            {
                "source_id": source_id,
                "label_class": source["label_class"],
                "match_status": status,
                "g_oid": (
                    int(best_by_band["g"]["dr24_oid"]) if "g" in best_by_band else None
                ),
                "r_oid": (
                    int(best_by_band["r"]["dr24_oid"]) if "r" in best_by_band else None
                ),
                "g_separation_arcsec": (
                    float(best_by_band["g"]["separation_arcsec"])
                    if "g" in best_by_band
                    else None
                ),
                "r_separation_arcsec": (
                    float(best_by_band["r"]["separation_arcsec"])
                    if "r" in best_by_band
                    else None
                ),
            }
        )
        for band, candidate in best_by_band.items():
            selected.append(
                {
                    "source_group_id": source_id,
                    "source_id": source_id,
                    "label_class": source["label_class"],
                    "band": band,
                    "dr24_oid": int(candidate["dr24_oid"]),
                    "filtercode": candidate["filtercode"],
                    "separation_arcsec": float(candidate["separation_arcsec"]),
                    "ngoodobsrel": int(candidate["ngoodobsrel"] or 0),
                    "identity_status": "POSITIONAL_CANDIDATE_NOT_CONFIRMED",
                }
            )

    summary = {
        "shared_primary_oids": len(shared_oids),
        "source_count": len(sample),
        "selected_oid_count": len(selected),
        "source_status_counts": dict(
            sorted(Counter(item["match_status"] for item in per_source).items())
        ),
        "identity_confirmed": False,
    }
    return selected, per_source, summary


def run_dr24_candidate_search(
    sample: list[dict[str, Any]], output_dir: Path
) -> dict[str, Any]:
    """Query DR24 Objects HATS for bounded ASASSN-V positional candidates."""
    try:
        import lsdb
    except ImportError as exc:
        raise RuntimeError("DR24 candidate search requires lsdb and s3fs.") from exc

    catalog = lsdb.open_catalog(DR24_OBJECTS_HATS, columns=list(DR24_COLUMNS))
    candidates = []
    query_errors = []
    for item in sample:
        source_id = item["source_id"]
        try:
            frame = catalog.cone_search(
                ra=float(item["ra_deg"]),
                dec=float(item["dec_deg"]),
                radius_arcsec=SENSITIVITY_RADIUS_ARCSEC,
            ).compute()
            if "oid" not in frame.columns:
                frame = frame.reset_index()
            if "oid" not in frame.columns:
                raise RuntimeError("DR24 Objects Table result has no OID column.")

            for row in frame.to_dict(orient="records"):
                if row.get("oid") is None:
                    continue
                separation = angular_separation_arcsec(
                    float(item["ra_deg"]),
                    float(item["dec_deg"]),
                    float(row["ra"]),
                    float(row["dec"]),
                )
                if separation > SENSITIVITY_RADIUS_ARCSEC:
                    continue
                ngood = row.get("ngoodobsrel")
                candidates.append(
                    {
                        "source_id": source_id,
                        "label_class": item["label_class"],
                        "dr24_oid": int(row["oid"]),
                        "dr24_ra_deg": float(row["ra"]),
                        "dr24_dec_deg": float(row["dec"]),
                        "ngoodobsrel": int(ngood) if ngood is not None else 0,
                        "filtercode": str(row["filtercode"]),
                        "normalized_filter": _normalized_filter(row["filtercode"]),
                        "separation_arcsec": separation,
                        "within_1_arcsec": separation <= PRIMARY_RADIUS_ARCSEC,
                    }
                )
        except Exception as exc:  # noqa: BLE001 - preserve per-source query failures
            query_errors.append(
                {"source_id": source_id, "error": f"{type(exc).__name__}: {exc}"}
            )

    selected, per_source, selection_summary = select_best_oids(sample, candidates)
    class_summary = {}
    for label in sorted({item["label_class"] for item in sample}):
        rows = [item for item in per_source if item["label_class"] == label]
        counts = Counter(item["match_status"] for item in rows)
        class_summary[label] = {
            "sampled_sources": len(rows),
            "both_bands": counts.get("BOTH_BANDS", 0),
            "g_only": counts.get("G_ONLY", 0),
            "r_only": counts.get("R_ONLY", 0),
            "no_primary_match": counts.get("NO_1ARCSEC_MATCH", 0),
            "shared_oid_candidate": counts.get("SHARED_OID_CANDIDATE", 0),
        }

    output_dir.mkdir(parents=True, exist_ok=True)
    candidate_path = output_dir / "dr24_candidate_rows.csv"
    selected_path = output_dir / "dr24_selected_oid_candidates.csv"
    source_path = output_dir / "asassn_v_sample.csv"

    def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
        if not rows:
            path.write_text("", encoding="utf-8")
            return
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    sample_rows = [
        {**item, "bands": ";".join(item.get("bands", []))} for item in sample
    ]
    write_csv(candidate_path, candidates)
    write_csv(selected_path, selected)
    write_csv(source_path, sample_rows)

    return {
        "status": "COMPLETED" if not query_errors else "PARTIAL_QUERY_ERRORS",
        "catalog": "IRSA ZTF DR24 Objects Table HATS",
        "catalog_path": DR24_OBJECTS_HATS,
        "columns": list(DR24_COLUMNS),
        "primary_radius_arcsec": PRIMARY_RADIUS_ARCSEC,
        "sensitivity_radius_arcsec": SENSITIVITY_RADIUS_ARCSEC,
        "candidate_row_count": len(candidates),
        "sources_with_any_candidate": len({item["source_id"] for item in candidates}),
        "candidate_oids": len({int(item["dr24_oid"]) for item in candidates}),
        "query_error_count": len(query_errors),
        "query_errors": query_errors,
        "selection": selection_summary,
        "per_class_summary": class_summary,
        "per_source": per_source,
        "candidate_file": candidate_path.name,
        "selected_oid_file": selected_path.name,
        "identity_confirmed": False,
        "limitations": [
            "The sample uses only ASASSN-V catalogue labels; labels are not uniform spectroscopic ground truth.",
            "Only the ASASSN-V subset is parsed; non-target rows are discarded before label and band analysis.",
            "The source designation encodes J2000 coordinates; no proper-motion propagation is applied.",
            "A positional candidate group is not a confirmed physical-source identity.",
            "One nearest candidate OID per band is selected only as a bounded diagnostic; no light curves are retrieved.",
            "No model training, calibration, anomaly detection or production ingestion is performed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--per-class", type=int, default=30)
    parser.add_argument("--max-objects", type=int, default=300)
    parser.add_argument("--seed", type=int, default=20261204)
    args = parser.parse_args()

    if args.per_class < 1 or args.max_objects < 1 or args.max_objects > 300:
        parser.error("Sample limits must be between 1 and 300.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="asassn-v-audit-") as temp_dir:
        source_path = Path(temp_dir) / "source.csv"
        source_manifest = download_source_csv(source_path)
        eligible, label_stats = read_asassn_v_labels(source_path)
        sample = build_stratified_sample(
            eligible,
            per_class=args.per_class,
            max_objects=args.max_objects,
            seed=args.seed,
        )
        match_result = run_dr24_candidate_search(sample, args.output_dir)

    manifest = {
        "schema_version": "wks02-asassn-v-dr24-candidate-audit-v1",
        "generated_at": datetime.now(UTC).isoformat(),
        "source": source_manifest,
        "source_scope": {
            "processed_rows": "ASASSN-V only",
            "other_rows": "discarded after a prefix check; no coordinate parsing or class/band analysis",
            "license_scope": "NADC CC BY 4.0 dataset record; no Gaia-derived rows used",
            "label_semantics": "ASAS-SN catalogue-derived; not spectroscopic ground truth",
        },
        "label_audit": label_stats,
        "sample": {
            "seed": args.seed,
            "per_class_requested": args.per_class,
            "max_objects": args.max_objects,
            "sample_count": len(sample),
            "sample_class_counts": dict(
                sorted(Counter(item["label_class"] for item in sample).items())
            ),
            "sample_identifier_sha256": hashlib.sha256(
                "\n".join(item["source_id"] for item in sample).encode("utf-8")
            ).hexdigest(),
        },
        "dr24_candidate_search": match_result,
        "training_approval": "NOT_GRANTED",
        "identity_approval": "NOT_GRANTED",
        "limitations": [
            "The NADC record reports 1,112,545 light curves; the exact hash-pinned CSV contains 1,112,515 rows. This 30-row catalogue/CSV discrepancy remains documented.",
            "The Gaia-derived components are not processed.",
            "No source identity is confirmed by positional matching.",
            "No raw source CSV or light curves are uploaded as artifacts.",
        ],
    }
    manifest_path = args.output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0 if match_result["status"] == "COMPLETED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
