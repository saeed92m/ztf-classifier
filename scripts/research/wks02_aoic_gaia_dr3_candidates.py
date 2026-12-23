"""Bounded Gaia DR3 candidate retrieval for WKS-02.

This is candidate generation only. It never declares an ASASSN-V/Gaia identity.
Raw query output must remain in a controlled workflow artifact or local data
directory; it must not be committed to Git.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
from datetime import UTC, datetime
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.etree import ElementTree

GAIA_TAP_SYNC = "https://gea.esac.esa.int/tap-server/tap/sync"
GAIA_MAXREC = 50000
GAIA_MAX_RESPONSE_BYTES = 25 * 1024 * 1024
GAIA_COLUMNS = (
    "source_id, ra, dec, ra_error, dec_error, pmra, pmdec, "
    "pmra_error, pmdec_error, parallax, parallax_error, ruwe, "
    "phot_g_mean_mag, duplicated_source, astrometric_params_solved, "
    "ra_dec_corr, ra_parallax_corr, ra_pmra_corr, ra_pmdec_corr, "
    "dec_parallax_corr, dec_pmra_corr, dec_pmdec_corr, "
    "parallax_pmra_corr, parallax_pmdec_corr, pmra_pmdec_corr, "
    "pseudocolour, pseudocolour_error, ra_pseudocolour_corr, "
    "dec_pseudocolour_corr, parallax_pseudocolour_corr, "
    "pmra_pseudocolour_corr, pmdec_pseudocolour_corr"
)


def angular_separation_arcsec(
    ra1: float, dec1: float, ra2: float, dec2: float
) -> float:
    """Return great-circle separation in arcseconds."""
    dra = radians((ra2 - ra1 + 180.0) % 360.0 - 180.0)
    ddec = radians(dec2 - dec1)
    dec1_rad = radians(dec1)
    dec2_rad = radians(dec2)
    value = sin(ddec / 2.0) ** 2 + cos(dec1_rad) * cos(dec2_rad) * sin(dra / 2.0) ** 2
    return 2.0 * asin(sqrt(min(1.0, max(0.0, value)))) * 206264.80624709636


def build_adql_query(positions: list[tuple[float, float]], radius_arcsec: float) -> str:
    """Build a bounded Gaia DR3 cone-union query from validated numeric inputs."""
    if not positions:
        raise ValueError("at least one query position is required.")
    if not 0 < radius_arcsec <= 60:
        raise ValueError("query radius must be in (0, 60] arcsec.")
    predicates = []
    radius_deg = radius_arcsec / 3600.0
    for ra, dec in positions:
        if not (0 <= ra < 360 and -90 <= dec <= 90):
            raise ValueError("query coordinates are outside valid ranges.")
        predicates.append(
            "CONTAINS(POINT('ICRS', g.ra, g.dec), "
            f"CIRCLE('ICRS', {ra:.8f}, {dec:.8f}, {radius_deg:.10f}))=1"
        )
    return f"SELECT {GAIA_COLUMNS} FROM gaiadr3.gaia_source AS g WHERE " + " OR ".join(
        f"({item})" for item in predicates
    )


def parse_gaia_votable(payload: bytes) -> list[dict[str, str]]:
    """Parse Gaia TAP VOTable and fail closed on missing status or overflow."""
    try:
        root = ElementTree.fromstring(payload)
    except ElementTree.ParseError as exc:
        raise ValueError("Gaia TAP response is not valid XML VOTable.") from exc

    def local_name(element: ElementTree.Element) -> str:
        return element.tag.rsplit("}", 1)[-1]

    query_status = [
        element.attrib.get("value", "").strip().upper()
        for element in root.iter()
        if local_name(element) == "INFO"
        and element.attrib.get("name", "").strip().upper() == "QUERY_STATUS"
    ]
    if not query_status:
        raise ValueError("Gaia TAP VOTable has no QUERY_STATUS metadata.")
    if any(status != "OK" for status in query_status):
        raise ValueError(
            "Gaia TAP query did not complete cleanly: " + ", ".join(query_status)
        )

    table = next(
        (element for element in root.iter() if local_name(element) == "TABLE"),
        None,
    )
    if table is None:
        raise ValueError("Gaia TAP VOTable has no result TABLE.")
    fields = [
        element.attrib.get("name") or element.attrib.get("ID") or ""
        for element in table
        if local_name(element) == "FIELD"
    ]
    if not fields or "source_id" not in fields:
        raise ValueError("Gaia TAP VOTable has no source_id field.")

    tabledata = next(
        (element for element in table.iter() if local_name(element) == "TABLEDATA"),
        None,
    )
    if tabledata is None:
        raise ValueError(
            "Gaia TAP response is not TABLEDATA; refusing unsupported serialization."
        )

    rows: list[dict[str, str]] = []
    for tr in tabledata:
        if local_name(tr) != "TR":
            continue
        cells = [cell.text or "" for cell in tr if local_name(cell) == "TD"]
        if len(cells) != len(fields):
            raise ValueError("Gaia TAP VOTable row has an unexpected field count.")
        row = dict(zip(fields, cells, strict=True))
        if not row.get("source_id"):
            raise ValueError("Gaia TAP response contains a row without source_id.")
        rows.append(row)
    return rows


def assign_candidates(
    sample: list[dict[str, str]],
    gaia_rows: list[dict[str, str]],
    radius_arcsec: float,
) -> list[dict[str, str]]:
    """Associate Gaia rows with every sample cone they fall inside; do not rank."""
    output: list[dict[str, str]] = []
    for item in sample:
        ra = float(item["ra_deg"])
        dec = float(item["dec_deg"])
        for row in gaia_rows:
            try:
                gaia_ra = float(row["ra"])
                gaia_dec = float(row["dec"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("Gaia row has invalid coordinates.") from exc
            separation = angular_separation_arcsec(ra, dec, gaia_ra, gaia_dec)
            if separation <= radius_arcsec:
                output.append(
                    {
                        "asassn_v_id": item["source_id"],
                        "source_class": item.get("label_class", ""),
                        "source_ra_designation_deg": f"{ra:.10f}",
                        "source_dec_designation_deg": f"{dec:.10f}",
                        "gaia_dr3_source_id": row["source_id"],
                        "gaia_ra_deg": row["ra"],
                        "gaia_dec_deg": row["dec"],
                        "gaia_ra_error_mas": row.get("ra_error", ""),
                        "gaia_dec_error_mas": row.get("dec_error", ""),
                        "gaia_pmra_mas_yr": row.get("pmra", ""),
                        "gaia_pmdec_mas_yr": row.get("pmdec", ""),
                        "gaia_pmra_error_mas_yr": row.get("pmra_error", ""),
                        "gaia_pmdec_error_mas_yr": row.get("pmdec_error", ""),
                        "gaia_parallax_mas": row.get("parallax", ""),
                        "gaia_parallax_error_mas": row.get("parallax_error", ""),
                        "gaia_ruwe": row.get("ruwe", ""),
                        "gaia_phot_g_mean_mag": row.get("phot_g_mean_mag", ""),
                        "gaia_duplicated_source": row.get("duplicated_source", ""),
                        "gaia_astrometric_params_solved": row.get(
                            "astrometric_params_solved", ""
                        ),
                        "gaia_ra_dec_corr": row.get("ra_dec_corr", ""),
                        "gaia_ra_parallax_corr": row.get("ra_parallax_corr", ""),
                        "gaia_ra_pmra_corr": row.get("ra_pmra_corr", ""),
                        "gaia_ra_pmdec_corr": row.get("ra_pmdec_corr", ""),
                        "gaia_dec_parallax_corr": row.get("dec_parallax_corr", ""),
                        "gaia_dec_pmra_corr": row.get("dec_pmra_corr", ""),
                        "gaia_dec_pmdec_corr": row.get("dec_pmdec_corr", ""),
                        "gaia_parallax_pmra_corr": row.get("parallax_pmra_corr", ""),
                        "gaia_parallax_pmdec_corr": row.get("parallax_pmdec_corr", ""),
                        "gaia_pmra_pmdec_corr": row.get("pmra_pmdec_corr", ""),
                        "gaia_pseudocolour": row.get("pseudocolour", ""),
                        "gaia_pseudocolour_error": row.get("pseudocolour_error", ""),
                        "gaia_ra_pseudocolour_corr": row.get(
                            "ra_pseudocolour_corr", ""
                        ),
                        "gaia_dec_pseudocolour_corr": row.get(
                            "dec_pseudocolour_corr", ""
                        ),
                        "gaia_parallax_pseudocolour_corr": row.get(
                            "parallax_pseudocolour_corr", ""
                        ),
                        "gaia_pmra_pseudocolour_corr": row.get(
                            "pmra_pseudocolour_corr", ""
                        ),
                        "gaia_pmdec_pseudocolour_corr": row.get(
                            "pmdec_pseudocolour_corr", ""
                        ),
                        "designation_to_gaia_separation_arcsec": f"{separation:.8f}",
                    }
                )
    return output


def fetch_gaia_votable(
    query: str, timeout_seconds: int = 240, max_attempts: int = 3
) -> bytes:
    """Submit a bounded read-only TAP query with limited transient-error retries."""
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive.")
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least one.")

    body = urlencode(
        {
            "REQUEST": "doQuery",
            "LANG": "ADQL",
            "FORMAT": "votable_plain",
            "MAXREC": str(GAIA_MAXREC),
            "QUERY": query,
        }
    ).encode("utf-8")
    request = Request(
        GAIA_TAP_SYNC,
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/x-votable+xml",
            "User-Agent": "ZTF-Classifier-WKS02-AOIC/0.2",
        },
        method="POST",
    )
    retryable_statuses = {408, 429, 500, 502, 503, 504}
    for attempt in range(max_attempts):
        try:
            with urlopen(request, timeout=timeout_seconds) as response:
                payload = response.read(GAIA_MAX_RESPONSE_BYTES + 1)
            if len(payload) > GAIA_MAX_RESPONSE_BYTES:
                raise ValueError("Gaia TAP response exceeds the 25 MiB safety limit.")
            return payload
        except HTTPError as exc:
            if exc.code not in retryable_statuses or attempt + 1 >= max_attempts:
                raise
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay = (
                    min(30.0, max(0.0, float(retry_after)))
                    if retry_after
                    else 2**attempt
                )
            except ValueError:
                delay = 2**attempt
            time.sleep(delay)
        except (URLError, TimeoutError):
            if attempt + 1 >= max_attempts:
                raise
            time.sleep(min(30, 2**attempt))

    raise RuntimeError("Gaia TAP request exhausted retries without a response.")


def run(
    sample_path: Path, output_dir: Path, radius_arcsec: float = 30.0
) -> dict[str, object]:
    with sample_path.open("r", encoding="utf-8-sig", newline="") as stream:
        sample = list(csv.DictReader(stream))
    if not sample or len(sample) > 100:
        raise ValueError("sample must contain between 1 and 100 sources.")
    if any(
        item.get("source_id", "").startswith("ASASSN-V") is False for item in sample
    ):
        raise ValueError("input sample contains a non-ASASSN-V identifier.")

    positions = [(float(item["ra_deg"]), float(item["dec_deg"])) for item in sample]
    query = build_adql_query(positions, radius_arcsec)
    payload = fetch_gaia_votable(query)
    gaia_rows = parse_gaia_votable(payload)
    if len(gaia_rows) >= GAIA_MAXREC:
        raise ValueError(
            "Gaia TAP result reached MAXREC; completeness cannot be established."
        )
    candidates = assign_candidates(sample, gaia_rows, radius_arcsec)

    output_dir.mkdir(parents=True, exist_ok=True)
    response_path = output_dir / "wks02_aoic_gaia_dr3_response.vot"
    response_path.write_bytes(payload)
    candidate_path = output_dir / "wks02_aoic_gaia_dr3_candidates.csv"
    fields = (
        list(candidates[0])
        if candidates
        else [
            "asassn_v_id",
            "source_class",
            "source_ra_designation_deg",
            "source_dec_designation_deg",
            "gaia_dr3_source_id",
            "gaia_ra_deg",
            "gaia_dec_deg",
            "designation_to_gaia_separation_arcsec",
        ]
    )
    with candidate_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(candidates)

    sample_hash = hashlib.sha256(sample_path.read_bytes()).hexdigest()
    query_hash = hashlib.sha256(query.encode("utf-8")).hexdigest()
    response_hash = hashlib.sha256(payload).hexdigest()
    per_source: dict[str, int] = {item["source_id"]: 0 for item in sample}
    for item in candidates:
        per_source[item["asassn_v_id"]] += 1
    sample_class_counts = {
        label: sum(item.get("label_class", "") == label for item in sample)
        for label in sorted({item.get("label_class", "") for item in sample})
    }
    eligibility_values = [
        item.get("candidate_cohort_eligible", "").strip().lower() for item in sample
    ]
    eligibility_recorded = all(
        value in {"true", "false"} for value in eligibility_values
    )
    eligible_count = (
        sum(value == "true" for value in eligibility_values)
        if eligibility_recorded
        else None
    )
    ineligible_count = (
        sum(value == "false" for value in eligibility_values)
        if eligibility_recorded
        else None
    )
    diagnostic_only_classes = (
        sorted(
            {
                item.get("label_class", "")
                for item, eligible in zip(sample, eligibility_values, strict=True)
                if eligible == "false"
            }
        )
        if eligibility_recorded
        else []
    )
    manifest = {
        "schema_version": "wks02-aoic-gaia-dr3-candidates-v1",
        "status": "CANDIDATES_ONLY_NOT_IDENTITY_CONFIRMED",
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "service": GAIA_TAP_SYNC,
        "catalog": "Gaia DR3 gaiadr3.gaia_source",
        "sample_count": len(sample),
        "sample_purpose": "ASTROMETRIC_CANDIDATE_DIAGNOSTIC_ONLY_NOT_TRAINING_COHORT",
        "sample_training_approval": "NOT_GRANTED",
        "sample_class_counts": sample_class_counts,
        "candidate_cohort_eligibility_status": (
            "RECORDED_FROM_SOURCE_CROSSWALK" if eligibility_recorded else "NOT_RECORDED"
        ),
        "candidate_cohort_eligible_source_count": eligible_count,
        "candidate_cohort_ineligible_source_count": ineligible_count,
        "diagnostic_only_source_classes": diagnostic_only_classes,
        "sample_sha256": sample_hash,
        "query_radius_arcsec": radius_arcsec,
        "query_sha256": query_hash,
        "response_sha256": response_hash,
        "response_file": response_path.name,
        "response_file_size_bytes": len(payload),
        "response_file_sha256": response_hash,
        "response_format": "votable_plain",
        "query_status": "OK",
        "maxrec": GAIA_MAXREC,
        "overflow_detected": False,
        "gaia_reference_epoch_jyear": 2016.0,
        "source_designation_equinox": "J2000.0",
        "source_coordinate_reference_epoch_jyear": None,
        "source_coordinate_reference_epoch_status": "UNKNOWN_NOT_PROVIDED",
        "proper_motion_propagated": False,
        "gaia_rows_returned": len(gaia_rows),
        "candidate_associations": len(candidates),
        "sources_with_candidates": sum(value > 0 for value in per_source.values()),
        "sources_without_candidates": sum(value == 0 for value in per_source.values()),
        "candidate_counts_by_asassn_v_id": per_source,
        "candidate_file": candidate_path.name,
        "identity_confirmed": False,
        "limitations": [
            "The ASASSN-V designation coordinates are used only for candidate generation.",
            "J2000 in the source designation specifies coordinate equinox, not astrometric reference epoch; the latter is not supplied.",
            "Gaia DR3 positions use reference epoch 2016.0; this candidate query does not propagate positions because the source-coordinate reference epoch is unknown.",
            "A 30 arcsec search envelope is not an acceptance radius and may still miss extreme proper-motion objects.",
            "No Gaia candidate is selected as the physical counterpart.",
            "No proper-motion propagation, parallax, covariance, crowding or photometric scoring is performed here.",
            "Sample classes outside the approved source crosswalk are retained only for diagnostic candidate search and are not part of an approved training cohort.",
            "Gaia source_id is not assumed to be present in the LEAVES label file.",
            "No DR24 association or training approval is produced by this query.",
        ],
    }
    manifest_path = output_dir / "wks02_aoic_gaia_dr3_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-csv", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--radius-arcsec", type=float, default=30.0)
    args = parser.parse_args()
    result = run(args.sample_csv, args.output_dir, args.radius_arcsec)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
