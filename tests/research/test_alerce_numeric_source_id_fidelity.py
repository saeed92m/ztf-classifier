from __future__ import annotations

import csv

from scripts.research import verify_alerce_numeric_source_ids as verifier


def test_exact_integer_token_preserves_scientific_notation_without_float():
    token = "1.0011889729897435e+18"

    value = verifier.exact_integer_token(token)

    assert value == 1001188972989743500
    assert isinstance(value, int)


def test_exact_integer_token_rejects_non_integral_and_non_finite_values():
    assert verifier.exact_integer_token("123.5") is None
    assert verifier.exact_integer_token("NaN") is None
    assert verifier.exact_integer_token("SN 2020abc") is None


def test_load_oh2015_objids_reads_the_publisher_fixed_width_i18_column(tmp_path):
    path = tmp_path / "table9.dat"
    path.write_text(
        f"{587728309632106568:18d} 152.29813 2.74760\n"
        f"{587729229300760654:18d} 244.32758 52.48399\n",
        encoding="ascii",
    )

    result = verifier.load_oh2015_objids(path)

    assert result == {587728309632106568, 587729229300760654}


def test_load_oh2015_objids_reads_vizier_tsv_without_float_conversion(tmp_path):
    path = tmp_path / "oh2015_objids.tsv"
    path.write_text(
        "# VizieR catalogue metadata\\n"
        "#Column objID (I18) SDSS-DR7 object identifier\\n"
        "objID\\n"
        "------------------\\n"
        "587728309632106568\\n"
        "587729229300760654\\n",
        encoding="ascii",
    )

    result = verifier.load_oh2015_objids(path)

    assert result == {587728309632106568, 587729229300760654}


def test_numeric_source_id_audit_compares_exact_values_and_keeps_identity_unproven(
    tmp_path, monkeypatch
):
    csv_path = tmp_path / "labels.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["oid", "classALeRCE", "source", "id_source"],
        )
        writer.writeheader()
        writer.writerows(
            [
                {
                    "oid": "1",
                    "classALeRCE": "AGN",
                    "source": "Oh2015",
                    "id_source": "5.87728309632106568e+17",
                },
                {
                    "oid": "2",
                    "classALeRCE": "AGN",
                    "source": "Oh2015",
                    "id_source": "587729229300760654",
                },
                {
                    "oid": "3",
                    "classALeRCE": "LPV",
                    "source": "GAIADR2VS",
                    "id_source": "1.0011889729897435e+18",
                },
            ]
        )

    oh_path = tmp_path / "table9.dat"
    oh_path.write_text(
        f"{587728309632106568:18d} 152.29813 2.74760\n"
        f"{587729229300760654:18d} 244.32758 52.48399\n",
        encoding="ascii",
    )

    monkeypatch.setattr(
        verifier,
        "query_gaia_dr2_source_ids",
        lambda ids: (
            set(ids),
            {
                "status": "MATCHED_ALL",
                "requested_unique_ids": len(ids),
                "matched_unique_ids": len(ids),
                "missing_unique_ids": 0,
                "completed_batches": 1,
                "batch_size": 1000,
                "failed_batches": [],
                "missing_id_examples": [],
            },
        ),
    )

    result = verifier.audit_numeric_source_ids(csv_path, oh_path)

    assert result["source_checks"]["Oh2015"]["status"] == "MATCHED_ALL"
    assert result["source_checks"]["Oh2015"]["matched_unique_tokens"] == 2
    assert result["source_checks"]["GAIADR2VS"]["status"] == "MATCHED_ALL"
    assert result["source_native_numeric_id_value_fidelity"] == "VERIFIED"
    assert result["physical_source_identity"] == "NOT_ESTABLISHED"
    assert result["training_cohort_approval"] == "NOT_GRANTED"


def test_gaia_query_reports_partial_service_failures_without_false_pass(monkeypatch):
    def fail_request(*args, **kwargs):
        raise OSError("simulated TAP outage")

    monkeypatch.setattr(verifier, "urlopen", fail_request)
    monkeypatch.setattr(verifier.time, "sleep", lambda _: None)

    matched, report = verifier.query_gaia_dr2_source_ids(
        {100000000000000001, 100000000000000003},
        batch_size=1,
        retries=1,
    )

    assert matched == set()
    assert report["status"] == "QUERY_ERROR"
    assert report["completed_batches"] == 0
    assert len(report["failed_batches"]) == 2
