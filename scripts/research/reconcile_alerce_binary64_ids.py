"""Recover rounded ALeRCE numeric catalogue IDs against source-native records.

The published ALeRCE tokens are treated as lossy display values, never as
source-native integers. Candidate IDs are retrieved from the authoritative
catalogue and matched by the token's binary64/decimal rounding interval.
Coordinates provide an independent disambiguation check. No candidate is
accepted by rounding an ID or by choosing an arbitrary nearest integer.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import time
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
USER_AGENT = "ZTF-Classifier-WKS02-Binary64-Reconciliation/1.0"
GAIA_BATCH_SIZE = 250


def _float_signature(token: str) -> str | None:
    try:
        value = float(token.strip())
    except (ValueError, OverflowError):
        return None
    if not math.isfinite(value):
        return None
    return value.hex()


def _candidate_interval(token: str) -> tuple[int, int] | None:
    """Return a conservative integer interval implied by the published token."""
    try:
        decimal_value = Decimal(token.strip())
        float_value = float(token.strip())
    except (InvalidOperation, ValueError, OverflowError):
        return None
    if not decimal_value.is_finite() or not math.isfinite(float_value):
        return None
    exponent = decimal_value.as_tuple().exponent
    decimal_half_unit = Decimal(5).scaleb(exponent - 1)
    binary_half_unit = Decimal(str(math.ulp(float_value))) / Decimal(2)
    uncertainty = decimal_half_unit + binary_half_unit
    center = Decimal.from_float(float_value)
    radius = int(uncertainty.to_integral_value(rounding="ROUND_CEILING")) + 2
    low = int((center - radius).to_integral_value(rounding="ROUND_FLOOR"))
    high = int((center + radius).to_integral_value(rounding="ROUND_CEILING"))
    return low, high


def _separation_arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    dra = (ra2 - ra1 + 180.0) % 360.0 - 180.0
    mean_dec = math.radians((dec1 + dec2) / 2.0)
    return math.hypot(dra * math.cos(mean_dec), dec2 - dec1) * 3600.0


def load_oh2015(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="ascii", errors="replace") as stream:
        for line in stream:
            fields = line.strip().split()
            if len(fields) < 3 or not fields[0].isdigit():
                continue
            try:
                records.append(
                    {
                        "id": int(fields[0]),
                        "ra": float(fields[1]),
                        "dec": float(fields[2]),
                    }
                )
            except ValueError:
                continue
    if not records:
        raise ValueError(
            "VizieR table9 returned no parseable objID/RAJ2000/DEJ2000 rows"
        )
    return records


def load_alerce(path: Path) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"oid", "source", "id_source", "ra", "dec"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"ALeRCE CSV missing required columns: {sorted(required)}")
        for row_number, row in enumerate(reader, start=2):
            source = (row.get("source") or "").strip()
            if source not in {"Oh2015", "GAIADR2VS"}:
                continue
            token = (row.get("id_source") or "").strip()
            try:
                ra, dec = float(row["ra"]), float(row["dec"])
            except (TypeError, ValueError):
                ra, dec = math.nan, math.nan
            grouped[source].append(
                {
                    "row": row_number,
                    "oid": (row.get("oid") or "").strip(),
                    "token": token,
                    "ra": ra,
                    "dec": dec,
                }
            )
    return grouped


def _resolve_row(row: dict, catalogue: list[dict]) -> tuple[dict | None, dict]:
    """Resolve one ALeRCE row; never assign one rounded token to every row."""
    token = row["token"]
    interval = _candidate_interval(token)
    signature = _float_signature(token)
    if interval is None or signature is None:
        return None, {"status": "UNPARSEABLE_TOKEN", "candidate_count": 0}
    low, high = interval
    candidates = [item for item in catalogue if low <= item["id"] <= high]
    signature_candidates = [
        item for item in candidates if float(item["id"]).hex() == signature
    ]
    pool = signature_candidates or candidates

    if math.isfinite(row["ra"]) and math.isfinite(row["dec"]):
        ranked = sorted(
            [
                (
                    _separation_arcsec(row["ra"], row["dec"], item["ra"], item["dec"]),
                    item,
                )
                for item in pool
            ],
            key=lambda pair: pair[0],
        )
    else:
        ranked = []

    if len(pool) == 1:
        chosen = pool[0]
        status = (
            "UNIQUE_BINARY64_SIGNATURE"
            if signature_candidates
            else "UNIQUE_DECIMAL_INTERVAL"
        )
    elif ranked and ranked[0][0] <= 1.0:
        second = ranked[1][0] if len(ranked) > 1 else None
        if second is None or second > 1.0:
            chosen = ranked[0][1]
            status = "UNIQUE_COORDINATE_DISAMBIGUATION"
        else:
            chosen = None
            status = "AMBIGUOUS_COORDINATE_MATCH"
    else:
        chosen = None
        status = "AMBIGUOUS_OR_UNMATCHED"

    separation = (
        _separation_arcsec(row["ra"], row["dec"], chosen["ra"], chosen["dec"])
        if chosen is not None and math.isfinite(row["ra"]) and math.isfinite(row["dec"])
        else None
    )
    nearest = ranked[0] if ranked else None
    second_nearest = ranked[1] if len(ranked) > 1 else None
    return (
        chosen,
        {
            "status": status,
            "candidate_count": len(pool),
            "binary64_signature_candidate_count": len(signature_candidates),
            "coordinate_separation_arcsec": separation,
            "coordinate_corroborated_within_1arcsec": (
                separation is not None and separation <= 1.0
            ),
            "nearest_candidate_source_native_id": (
                str(nearest[1]["id"]) if nearest is not None else None
            ),
            "nearest_candidate_separation_arcsec": (
                nearest[0] if nearest is not None else None
            ),
            "second_nearest_candidate_source_native_id": (
                str(second_nearest[1]["id"]) if second_nearest is not None else None
            ),
            "second_nearest_candidate_separation_arcsec": (
                second_nearest[0] if second_nearest is not None else None
            ),
            "nearest_candidate_within_1arcsec": (
                nearest is not None and nearest[0] <= 1.0
            ),
        },
    )


def query_gaia_candidates(
    tokens: list[str], *, retries: int = 4
) -> tuple[list[dict], dict]:
    intervals = {}
    for token in tokens:
        interval = _candidate_interval(token)
        if interval is not None:
            intervals[token] = interval
    ordered = sorted(set(intervals.values()))
    catalogue_by_id: dict[int, dict] = {}
    failed_batches = []
    completed_batches = 0

    for start in range(0, len(ordered), GAIA_BATCH_SIZE):
        batch = ordered[start : start + GAIA_BATCH_SIZE]
        predicates = [f"(source_id BETWEEN {low} AND {high})" for low, high in batch]
        adql = (
            "SELECT source_id, ra, dec FROM gaiadr2.gaia_source WHERE "
            + " OR ".join(predicates)
        )
        body = urlencode(
            {
                "REQUEST": "doQuery",
                "LANG": "ADQL",
                "FORMAT": "csv",
                "QUERY": adql,
            }
        ).encode("ascii")
        request = Request(
            GAIA_TAP,
            data=body,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": USER_AGENT,
            },
            method="POST",
        )
        last_error = None
        for attempt in range(retries):
            try:
                with urlopen(request, timeout=240) as response:
                    payload = response.read().decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(payload))
                required = {"source_id", "ra", "dec"}
                if not required.issubset(set(reader.fieldnames or [])):
                    raise ValueError(
                        f"Gaia TAP response has unexpected columns: {reader.fieldnames}"
                    )
                for row in reader:
                    source_id = (row.get("source_id") or "").strip()
                    if not source_id.isdigit():
                        continue
                    try:
                        catalogue_by_id[int(source_id)] = {
                            "id": int(source_id),
                            "ra": float(row["ra"]),
                            "dec": float(row["dec"]),
                        }
                    except (TypeError, ValueError):
                        continue
                completed_batches += 1
                last_error = None
                break
            except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
                last_error = f"{type(error).__name__}: {error}"[:500]
                if attempt + 1 < retries:
                    time.sleep(2**attempt)
        if last_error is not None:
            failed_batches.append(
                {
                    "batch_index": start // GAIA_BATCH_SIZE + 1,
                    "interval_count": len(batch),
                    "error": last_error,
                }
            )
    return (
        list(catalogue_by_id.values()),
        {
            "endpoint": GAIA_TAP,
            "unique_candidate_intervals": len(ordered),
            "completed_batches": completed_batches,
            "failed_batches": failed_batches,
            "candidate_catalogue_rows": len(catalogue_by_id),
        },
    )


def reconcile(labelled_csv: Path, oh2015_table: Path) -> dict:
    grouped = load_alerce(labelled_csv)
    oh_catalogue = load_oh2015(oh2015_table)
    gaia_tokens = sorted(
        {row["token"] for row in grouped.get("GAIADR2VS", []) if row["token"]}
    )
    gaia_catalogue, gaia_query = query_gaia_candidates(gaia_tokens)

    reports = {}
    mapping_rows = []
    for source, rows in grouped.items():
        catalogue = oh_catalogue if source == "Oh2015" else gaia_catalogue
        recovered_rows = 0
        unresolved_rows = 0
        coordinate_confirmed_rows = 0
        token_to_ids: dict[str, set[int]] = defaultdict(set)
        token_row_status: dict[str, list[bool]] = defaultdict(list)

        for row in rows:
            chosen, diagnostic = _resolve_row(row, catalogue)
            token_row_status[row["token"]].append(chosen is not None)
            if chosen is None:
                unresolved_rows += 1
            else:
                recovered_rows += 1
                token_to_ids[row["token"]].add(chosen["id"])
                if diagnostic["coordinate_corroborated_within_1arcsec"]:
                    coordinate_confirmed_rows += 1

            # Preserve every source row. Unresolved rows remain explicit and
            # auditable; the nearest positional candidate is diagnostic only.
            mapping_rows.append(
                {
                    "source": source,
                    "alerce_row": row["row"],
                    "alerce_oid": row["oid"],
                    "published_token": row["token"],
                    "recovered_source_native_id": (
                        str(chosen["id"]) if chosen is not None else None
                    ),
                    "resolution_status": (
                        "RECOVERED" if chosen is not None else "UNRESOLVED"
                    ),
                    "recovery_method": diagnostic["status"],
                    "candidate_count": diagnostic["candidate_count"],
                    "binary64_signature_candidate_count": diagnostic[
                        "binary64_signature_candidate_count"
                    ],
                    "coordinate_separation_arcsec": diagnostic[
                        "coordinate_separation_arcsec"
                    ],
                    "coordinate_corroborated_within_1arcsec": diagnostic[
                        "coordinate_corroborated_within_1arcsec"
                    ],
                    "nearest_candidate_source_native_id": diagnostic[
                        "nearest_candidate_source_native_id"
                    ],
                    "nearest_candidate_separation_arcsec": diagnostic[
                        "nearest_candidate_separation_arcsec"
                    ],
                    "second_nearest_candidate_source_native_id": diagnostic[
                        "second_nearest_candidate_source_native_id"
                    ],
                    "second_nearest_candidate_separation_arcsec": diagnostic[
                        "second_nearest_candidate_separation_arcsec"
                    ],
                    "nearest_candidate_within_1arcsec": diagnostic[
                        "nearest_candidate_within_1arcsec"
                    ],
                }
            )

        by_token: dict[str, list[bool]] = defaultdict(list)
        for token, outcomes in token_row_status.items():
            by_token[token].extend(outcomes)
        recovered_tokens = sum(
            1 for outcomes in by_token.values() if outcomes and all(outcomes)
        )
        unresolved_tokens = len(by_token) - recovered_tokens
        tokens_mapping_to_multiple_ids = sum(
            1 for token, ids in token_to_ids.items() if len(ids) > 1
        )
        reports[source] = {
            "status": "RECOVERED_ALL_UNIQUE"
            if recovered_rows == len(rows) and rows
            else "REVIEW_REQUIRED",
            "alerce_rows": len(rows),
            "unique_published_tokens": len(by_token),
            "recovered_rows": recovered_rows,
            "unresolved_rows": unresolved_rows,
            "recovered_unique_tokens": recovered_tokens,
            "unresolved_unique_tokens": unresolved_tokens,
            "unique_source_native_ids_recovered": len(
                {
                    int(item["recovered_source_native_id"])
                    for item in mapping_rows
                    if item["source"] == source
                    and item["recovered_source_native_id"] is not None
                }
            ),
            "tokens_mapping_to_multiple_source_native_ids": tokens_mapping_to_multiple_ids,
            "rows_coordinate_corroborated_within_1arcsec": coordinate_confirmed_rows,
            "coordinate_corroboration_is_not_a_substitute_for_source_id_match": True,
        }
    all_recovered = bool(reports) and all(
        item["status"] == "RECOVERED_ALL_UNIQUE" for item in reports.values()
    )
    return {
        "schema_version": "alerce-binary64-source-id-reconciliation-v1",
        "input_archive_member": "labeled_set_lc_classifier_SanchezSaez_2020.csv",
        "method": (
            "Resolve every ALeRCE row independently. Recover exact catalogue IDs only "
            "from source-native candidates inside the decimal/binary64 rounding interval; "
            "require one unique candidate or a unique coordinate disambiguation within "
            "1 arcsec. Repeated rounded tokens may map to different source-native IDs. "
            "Never round an ID or propagate one token-level match to other rows."
        ),
        "oh2015_catalogue": {
            "name": "VizieR J/ApJS/219/1/table9",
            "records": len(oh_catalogue),
            "columns": ["objID", "RAJ2000", "DEJ2000"],
        },
        "gaia_query": gaia_query,
        "source_reports": reports,
        "source_native_numeric_id_value_fidelity": "VERIFIED"
        if all_recovered
        else "NOT_VERIFIED",
        "physical_source_identity": "NOT_ESTABLISHED",
        "training_cohort_approval": "NOT_GRANTED",
        "mappings": mapping_rows,
        "limitations": [
            "The original lexical numeric token is preserved in each row mapping.",
            "A recovered source-native catalogue ID does not independently prove the historical cross-match was physically correct.",
            "Coordinate agreement is corroborating evidence only; Gaia DR2 epoch/proper-motion effects remain relevant.",
            "Non-numeric catalogue identifiers are outside this reconciliation.",
        ],
    }


def apply_reconciliation(base_report: dict, reconciliation: dict) -> dict:
    """Preserve direct exact-match results and add independently recovered IDs."""
    source_checks = base_report.get("source_checks", {})
    recovery_checks = reconciliation.get("source_reports", {})
    all_verified = bool(recovery_checks)
    for name in ("Oh2015", "GAIADR2VS"):
        recovery = recovery_checks.get(name)
        direct = source_checks.get(name)
        if not isinstance(recovery, dict) or not isinstance(direct, dict):
            all_verified = False
            continue
        direct["direct_exact_membership"] = {
            "status": direct.get("status"),
            "matched_unique_tokens": direct.get("matched_unique_tokens"),
            "missing_unique_tokens": direct.get("missing_unique_tokens"),
        }
        direct["recovery_method"] = reconciliation.get("method")
        direct["recovered_unique_tokens"] = recovery.get("recovered_unique_tokens", 0)
        direct["unresolved_unique_tokens_after_recovery"] = recovery.get(
            "unresolved_unique_tokens", 0
        )
        direct["coordinate_corroborated_rows_within_1arcsec"] = recovery.get(
            "rows_coordinate_corroborated_within_1arcsec", 0
        )
        if recovery.get("status") == "RECOVERED_ALL_UNIQUE":
            direct["status"] = "MATCHED_ALL"
            direct["matched_unique_tokens"] = recovery["recovered_unique_tokens"]
            direct["missing_unique_tokens"] = 0
        else:
            direct["status"] = (
                "MISSING_OR_UNPARSEABLE_IDS"
                if name == "Oh2015"
                else "MISSING_SOURCE_IDS"
            )
            direct["matched_unique_tokens"] = recovery.get("recovered_unique_tokens", 0)
            direct["missing_unique_tokens"] = recovery.get(
                "unresolved_unique_tokens", 0
            )
            all_verified = False
    base_report["source_native_numeric_id_value_fidelity"] = (
        "VERIFIED" if all_verified else "NOT_VERIFIED"
    )
    base_report["physical_source_identity"] = "NOT_ESTABLISHED"
    base_report["training_cohort_approval"] = "NOT_GRANTED"
    base_report["binary64_reconciliation"] = {
        "schema_version": reconciliation.get("schema_version"),
        "source_native_numeric_id_value_fidelity": reconciliation.get(
            "source_native_numeric_id_value_fidelity"
        ),
        "coordinate_corroboration_is_not_physical_identity": True,
    }
    return base_report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--oh2015-table", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--numeric-id-fidelity", required=True, type=Path)
    args = parser.parse_args()
    result = reconcile(args.csv, args.oh2015_table)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    base_report = json.loads(args.numeric_id_fidelity.read_text(encoding="utf-8"))
    updated_report = apply_reconciliation(base_report, result)
    args.numeric_id_fidelity.write_text(
        json.dumps(updated_report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {key: value for key, value in result.items() if key != "mappings"},
            indent=2,
            sort_keys=True,
        )
    )
    print(
        "Updated numeric source-ID fidelity report:",
        updated_report["source_native_numeric_id_value_fidelity"],
    )


if __name__ == "__main__":
    main()
