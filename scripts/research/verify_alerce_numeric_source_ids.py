"""Verify numeric ALeRCE external IDs against their source-native catalogues.

The verifier compares exact integer values. It never converts an identifier
through float. The source namespace remains part of the identifier key. A
successful match proves value-level agreement with the queried source
catalogue, not physical-source identity or label correctness. It does not
adjudicate the astronomical cross-match or validate the label.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import time
from collections import defaultdict
from collections.abc import Iterable
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GAIA_TAP_SYNC = "https://gea.esac.esa.int/tap-server/tap/sync"
GAIA_QUERY_BATCH_SIZE = 1000
GAIA_QUERY_TIMEOUT_SECONDS = 180


def exact_integer_token(token: str) -> int | None:
    """Parse a decimal/scientific token exactly; never use binary float."""
    try:
        value = Decimal(token.strip())
    except (InvalidOperation, ValueError):
        return None
    if not value.is_finite() or value != value.to_integral_value():
        return None
    return int(value)


def load_oh2015_objids(path: Path) -> set[int]:
    """Read exact SDSS objID values from fixed-width or VizieR TSV exports."""
    values: set[int] = set()
    with path.open("r", encoding="ascii", errors="replace") as stream:
        for line in stream:
            stripped = line.strip()
            if (
                not stripped
                or stripped.startswith("#")
                or stripped.lower() == "objid"
                or set(stripped) <= {"-"}
            ):
                continue
            token = stripped.split()[0]
            if token.isdigit():
                values.add(int(token))
    if not values:
        raise ValueError("No SDSS objID values were parsed from the Oh2015 catalogue")
    return values


def _chunks(values: list[int], size: int) -> Iterable[list[int]]:
    for start in range(0, len(values), size):
        yield values[start : start + size]


def query_gaia_dr2_source_ids(
    source_ids: set[int],
    *,
    batch_size: int = GAIA_QUERY_BATCH_SIZE,
    timeout: int = GAIA_QUERY_TIMEOUT_SECONDS,
    retries: int = 3,
) -> tuple[set[int], dict]:
    """Query Gaia DR2 gaia_source by exact source_id values through public TAP."""
    requested = sorted(source_ids)
    matched: set[int] = set()
    completed_batches = 0
    failed_batches: list[dict] = []

    for batch_index, batch in enumerate(_chunks(requested, batch_size), start=1):
        query = (
            "SELECT source_id FROM gaiadr2.gaia_source WHERE source_id IN ("
            + ",".join(str(value) for value in batch)
            + ")"
        )
        body = urlencode(
            {
                "REQUEST": "doQuery",
                "LANG": "ADQL",
                "FORMAT": "csv",
                "QUERY": query,
            }
        ).encode("ascii")
        request = Request(
            GAIA_TAP_SYNC,
            data=body,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "ZTF-Classifier-WKS02-ID-Fidelity-Audit/1.0",
            },
            method="POST",
        )

        last_error = None
        for attempt in range(retries):
            try:
                with urlopen(request, timeout=timeout) as response:
                    payload = response.read().decode("utf-8-sig")
                reader = csv.DictReader(io.StringIO(payload))
                if not reader.fieldnames:
                    raise ValueError("Gaia TAP returned an empty CSV header")
                id_column = next(
                    (
                        name
                        for name in reader.fieldnames
                        if name.strip().lower() == "source_id"
                    ),
                    None,
                )
                if id_column is None:
                    raise ValueError(
                        f"Gaia TAP CSV has no source_id column: {reader.fieldnames}"
                    )
                for row in reader:
                    token = (row.get(id_column) or "").strip()
                    if token.isdigit():
                        matched.add(int(token))
                completed_batches += 1
                last_error = None
                break
            except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
                last_error = f"{type(error).__name__}: {error}"
                if attempt + 1 < retries:
                    time.sleep(2**attempt)

        if last_error is not None:
            failed_batches.append(
                {
                    "batch_index": batch_index,
                    "batch_size": len(batch),
                    "error": last_error[:500],
                }
            )
            # Continue to capture all possible evidence; the final status stays blocked.
    report = {
        "status": (
            "QUERY_ERROR"
            if failed_batches
            else "MATCHED_ALL"
            if matched == source_ids
            else "MISSING_SOURCE_IDS"
        ),
        "catalogue": "Gaia DR2 gaia_source",
        "endpoint": GAIA_TAP_SYNC,
        "requested_unique_ids": len(source_ids),
        "matched_unique_ids": len(matched),
        "missing_unique_ids": len(source_ids - matched),
        "completed_batches": completed_batches,
        "batch_size": batch_size,
        "failed_batches": failed_batches,
        "missing_id_examples": sorted(source_ids - matched)[:25],
    }
    return matched, report


def audit_numeric_source_ids(
    labelled_csv: Path,
    oh2015_table: Path,
) -> dict:
    oh2015_catalog_ids = load_oh2015_objids(oh2015_table)
    oh2015_rows = 0
    oh2015_unparseable_rows = 0
    oh2015_matches = 0
    oh2015_missing: list[dict] = []
    oh2015_unique_tokens: dict[str, int] = {}

    gaia_rows = 0
    gaia_unparseable_rows = 0
    gaia_unique_tokens: dict[str, int] = defaultdict(int)

    with labelled_csv.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"source", "id_source"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(
                f"Labelled CSV needs {sorted(required)}; found {reader.fieldnames}"
            )
        for row_number, row in enumerate(reader, start=2):
            source = (row.get("source") or "").strip()
            token = (row.get("id_source") or "").strip()
            if source == "Oh2015":
                oh2015_rows += 1
                numeric_id = exact_integer_token(token)
                if numeric_id is None:
                    oh2015_unparseable_rows += 1
                    if len(oh2015_missing) < 25:
                        oh2015_missing.append(
                            {"row": row_number, "token": token, "reason": "NOT_INTEGER"}
                        )
                    continue
                oh2015_unique_tokens[token] = numeric_id
                if numeric_id in oh2015_catalog_ids:
                    oh2015_matches += 1
                elif len(oh2015_missing) < 25:
                    oh2015_missing.append(
                        {"row": row_number, "token": token, "integer_value": numeric_id}
                    )
            elif source == "GAIADR2VS":
                gaia_rows += 1
                numeric_id = exact_integer_token(token)
                if numeric_id is None:
                    gaia_unparseable_rows += 1
                    continue
                gaia_unique_tokens[token] = numeric_id

    oh2015_matched_unique_tokens = {
        token: value
        for token, value in oh2015_unique_tokens.items()
        if value in oh2015_catalog_ids
    }
    oh2015_missing_unique_tokens = {
        token: value
        for token, value in oh2015_unique_tokens.items()
        if value not in oh2015_catalog_ids
    }

    gaia_ids = set(gaia_unique_tokens.values())
    gaia_matched_ids, gaia_report = query_gaia_dr2_source_ids(gaia_ids)
    gaia_matched_tokens = {
        token: value
        for token, value in gaia_unique_tokens.items()
        if value in gaia_matched_ids
    }
    gaia_missing_tokens = {
        token: value
        for token, value in gaia_unique_tokens.items()
        if value not in gaia_matched_ids
    }

    oh2015_report = {
        "status": (
            "MATCHED_ALL"
            if oh2015_rows > 0
            and oh2015_unparseable_rows == 0
            and len(oh2015_missing_unique_tokens) == 0
            else "MISSING_OR_UNPARSEABLE_IDS"
        ),
        "catalogue": "Oh et al. 2015, VizieR J/ApJS/219/1/table9, objID",
        "catalogue_url": "https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/219/1",
        "catalogue_download_url": "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/ApJS/219/1/table9&-out=objID",
        "table_description": "SDSS-DR7 object identifier; source-native 64-bit integer objID",
        "catalogue_unique_objids": len(oh2015_catalog_ids),
        "alerce_rows": oh2015_rows,
        "unparseable_rows": oh2015_unparseable_rows,
        "unique_alerce_tokens": len(oh2015_unique_tokens),
        "matched_unique_tokens": len(oh2015_matched_unique_tokens),
        "missing_unique_tokens": len(oh2015_missing_unique_tokens),
        "missing_examples": oh2015_missing[:25],
    }
    gaia_report.update(
        {
            "alerce_rows": gaia_rows,
            "unparseable_rows": gaia_unparseable_rows,
            "unique_alerce_tokens": len(gaia_unique_tokens),
            "matched_unique_tokens": len(gaia_matched_tokens),
            "missing_unique_tokens": len(gaia_missing_tokens),
            "missing_token_examples": [
                {"token": token, "integer_value": value}
                for token, value in sorted(gaia_missing_tokens.items())[:25]
            ],
            "identifier_type": "Gaia DR2 64-bit source_id",
            "source_documentation": (
                "https://gea.esac.esa.int/archive/documentation/GDR2/"
                "Gaia_archive/chap_datamodel/sec_dm_main_tables/"
                "ssec_dm_gaia_source.html"
            ),
        }
    )

    source_checks = {
        "Oh2015": oh2015_report,
        "GAIADR2VS": gaia_report,
    }
    all_verified = all(
        item["status"] == "MATCHED_ALL"
        and item["unparseable_rows"] == 0
        and item["missing_unique_tokens"] == 0
        for item in source_checks.values()
    )
    return {
        "schema_version": "alerce-numeric-source-id-fidelity-v1",
        "input_csv": labelled_csv.name,
        "oh2015_table": oh2015_table.name,
        "comparison_method": (
            "Exact Decimal-to-integer conversion followed by membership comparison "
            "against source-native integer IDs. No float conversion or rounding."
        ),
        "source_checks": source_checks,
        "source_native_numeric_id_value_fidelity": (
            "VERIFIED" if all_verified else "NOT_VERIFIED"
        ),
        "physical_source_identity": "NOT_ESTABLISHED",
        "training_cohort_approval": "NOT_GRANTED",
        "limitations": [
            "Exact ID membership verifies the numeric identifier value against the named source catalogue; it does not prove the astronomical cross-match is physically correct.",
            "Gaia TAP query errors or incomplete batches leave Gaia ID fidelity unverified.",
            "This check does not verify non-numeric catalogue identifiers.",
            "No training split or cohort is approved by this report.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--oh2015-table", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    report = audit_numeric_source_ids(args.csv, args.oh2015_table)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
