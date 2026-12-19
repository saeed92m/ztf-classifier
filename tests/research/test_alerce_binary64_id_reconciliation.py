from __future__ import annotations

from scripts.research import reconcile_alerce_binary64_ids as recovery


def test_binary64_signature_recovers_exact_source_native_integer():
    source_id = 587742575377580240
    token = format(float(source_id), ".17g")

    chosen, diagnostic = recovery._resolve_row(
        {"token": token, "ra": 206.619265125281, "dec": 17.616487302809},
        [{"id": source_id, "ra": 206.61926, "dec": 17.61650}],
    )

    assert chosen["id"] == source_id
    assert diagnostic["status"] == "UNIQUE_BINARY64_SIGNATURE"
    assert diagnostic["coordinate_corroborated_within_1arcsec"] is True


def test_unique_binary64_signature_does_not_require_coordinate_fields():
    source_id = 587742575377580240
    token = format(float(source_id), ".17g")

    chosen, diagnostic = recovery._resolve_row(
        {"token": token, "ra": float("nan"), "dec": float("nan")},
        [{"id": source_id, "ra": 206.61926, "dec": 17.61650}],
    )

    assert chosen["id"] == source_id
    assert diagnostic["status"] == "UNIQUE_BINARY64_SIGNATURE"
    assert diagnostic["coordinate_separation_arcsec"] is None


def test_decimal_rounding_interval_contains_original_integer():
    source_id = 587742575377580240
    token = "5.877425753775803e+17"
    low, high = recovery._candidate_interval(token)

    assert low <= source_id <= high


def test_interval_includes_combined_decimal_and_binary64_rounding_error():
    source_id = 1000000000000000512
    token = "1.000000000000001e+18"
    low, high = recovery._candidate_interval(token)

    assert low <= source_id <= high


def test_ambiguous_signature_is_not_resolved_by_arbitrary_integer_choice():
    token = "5.877425753775803e+17"
    catalogue = [
        {"id": 587742575377580240, "ra": 206.61926, "dec": 17.61650},
        {"id": 587742575377580241, "ra": 206.61926, "dec": 17.61650},
    ]

    chosen, diagnostic = recovery._resolve_row(
        {"token": token, "ra": 206.619265125281, "dec": 17.616487302809},
        catalogue,
    )

    assert chosen is None
    assert diagnostic["status"] == "AMBIGUOUS_COORDINATE_MATCH"
    assert diagnostic["nearest_candidate_source_native_id"] == str(catalogue[0]["id"])
    assert diagnostic["nearest_candidate_separation_arcsec"] <= 1.0
    assert diagnostic["second_nearest_candidate_source_native_id"] == str(
        catalogue[1]["id"]
    )
    assert diagnostic["second_nearest_candidate_separation_arcsec"] <= 1.0
    assert diagnostic["nearest_candidate_within_1arcsec"] is True


def test_identical_rounded_tokens_can_resolve_to_different_source_ids_per_row():
    token = "5.877425753775803e+17"
    first_id = 587742575377580240
    second_id = 587742575377580320
    catalogue = [
        {"id": first_id, "ra": 206.61926, "dec": 17.61650},
        {"id": second_id, "ra": 206.70000, "dec": 17.70000},
    ]

    first, first_diagnostic = recovery._resolve_row(
        {"token": token, "ra": 206.619265, "dec": 17.616487},
        catalogue,
    )
    second, second_diagnostic = recovery._resolve_row(
        {"token": token, "ra": 206.700005, "dec": 17.699987},
        catalogue,
    )

    assert first["id"] == first_id
    assert second["id"] == second_id
    assert first_diagnostic["status"] == "UNIQUE_COORDINATE_DISAMBIGUATION"
    assert second_diagnostic["status"] == "UNIQUE_COORDINATE_DISAMBIGUATION"


def test_apply_reconciliation_preserves_direct_audit_and_never_approves_physical_identity():
    base = {
        "source_checks": {
            name: {
                "status": "MISSING_SOURCE_IDS",
                "matched_unique_tokens": 1,
                "missing_unique_tokens": 2,
                "unparseable_rows": 0,
            }
            for name in ("Oh2015", "GAIADR2VS")
        }
    }
    reconciliation = {
        "schema_version": "alerce-binary64-source-id-reconciliation-v1",
        "method": "test exact source recovery",
        "source_reports": {
            name: {
                "status": "RECOVERED_ALL_UNIQUE",
                "recovered_unique_tokens": 3,
                "unresolved_unique_tokens": 0,
                "rows_coordinate_corroborated_within_1arcsec": 2,
            }
            for name in ("Oh2015", "GAIADR2VS")
        },
        "source_native_numeric_id_value_fidelity": "VERIFIED",
    }

    result = recovery.apply_reconciliation(base, reconciliation)

    assert result["source_native_numeric_id_value_fidelity"] == "VERIFIED"
    assert (
        result["source_checks"]["Oh2015"]["direct_exact_membership"][
            "missing_unique_tokens"
        ]
        == 2
    )
    assert result["source_checks"]["Oh2015"]["matched_unique_tokens"] == 3
    assert (
        result["source_checks"]["Oh2015"]["coordinate_corroborated_rows_within_1arcsec"]
        == 2
    )
    assert result["physical_source_identity"] == "NOT_ESTABLISHED"
    assert result["training_cohort_approval"] == "NOT_GRANTED"


def test_reconcile_preserves_unresolved_source_rows_for_manual_review(
    tmp_path, monkeypatch
):
    token = "1.000000000000001e+18"
    source_rows = [
        {
            "row": 42,
            "oid": "ZTF18unresolved",
            "token": token,
            "ra": 10.0,
            "dec": 20.0,
        }
    ]
    catalogue = [
        {"id": 1000000000000000992, "ra": 10.0, "dec": 20.0},
        {"id": 1000000000000001056, "ra": 10.0, "dec": 20.0},
    ]

    monkeypatch.setattr(recovery, "load_alerce", lambda _: {"GAIADR2VS": source_rows})
    monkeypatch.setattr(recovery, "load_oh2015", lambda _: [])
    monkeypatch.setattr(
        recovery,
        "query_gaia_candidates",
        lambda _: (
            catalogue,
            {
                "endpoint": "test",
                "unique_candidate_intervals": 1,
                "completed_batches": 1,
                "failed_batches": [],
                "candidate_catalogue_rows": 2,
            },
        ),
    )

    result = recovery.reconcile(tmp_path / "labels.csv", tmp_path / "oh2015.dat")

    assert result["source_reports"]["GAIADR2VS"]["unresolved_rows"] == 1
    assert result["source_reports"]["GAIADR2VS"]["unresolved_unique_tokens"] == 1
    assert result["source_native_numeric_id_value_fidelity"] == "NOT_VERIFIED"
    assert result["training_cohort_approval"] == "NOT_GRANTED"
    assert len(result["mappings"]) == 1
    unresolved = result["mappings"][0]
    assert unresolved["source"] == "GAIADR2VS"
    assert unresolved["alerce_row"] == 42
    assert unresolved["alerce_oid"] == "ZTF18unresolved"
    assert unresolved["published_token"] == token
    assert unresolved["recovered_source_native_id"] is None
    assert unresolved["resolution_status"] == "UNRESOLVED"
    assert unresolved["recovery_method"] == "AMBIGUOUS_COORDINATE_MATCH"
    assert unresolved["candidate_count"] == 2
    assert unresolved["nearest_candidate_source_native_id"] == str(catalogue[0]["id"])
    assert unresolved["second_nearest_candidate_source_native_id"] == str(
        catalogue[1]["id"]
    )
    assert unresolved["nearest_candidate_within_1arcsec"] is True
