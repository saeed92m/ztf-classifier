from pathlib import Path

from ztf_classifier.validation.park_acceptance import get_park_acceptance_status


def test_park_worksheet_status_is_complete_and_fail_closed():
    payload = get_park_acceptance_status()
    assert payload["source_document"] == "AP-02-140503"
    assert payload["overall_status"] == "BLOCKED"
    assert payload["release_decision"] == "NO_GO"
    assert len(payload["claims"]) == 15
    assert len(payload["phases"]) == 4
    assert [item["claim_id"] for item in payload["claims"]] == [
        f"WKS-{index:02d}" for index in range(1, 16)
    ]
    allowed = {"PASS", "FAIL", "BLOCKED", "NOT RUN", "NOT APPLICABLE"}
    assert {item["status"] for item in payload["claims"]} <= allowed
    assert all(item["status"] == "BLOCKED" for item in payload["claims"])
    assert all(item["next_action"] for item in payload["claims"])


def test_scientific_validation_ui_uses_worksheet_ledger_not_external_reproduction():
    app_js = Path("src/ztf_classifier/web/static/app.js").read_text(encoding="utf-8")
    assert 'fetchJson("/v1/park-acceptance")' in app_js
    assert 'id="parkWorksheetRows"' in app_js
    assert "Park acceptance worksheet" in app_js
    assert "External reproduction evidence" not in app_js
    assert "historical CPVS claim" not in app_js
