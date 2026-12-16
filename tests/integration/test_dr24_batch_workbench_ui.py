from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import urllib.request
from pathlib import Path
from urllib.error import URLError

import numpy as np
import pytest
import uvicorn

from ztf_classifier.api.app import create_app
from ztf_classifier.api.config import ApiSettings
from ztf_classifier.application.observations import ObservationService
from ztf_classifier.io.dr24_lightcurve import (
    PAYLOAD_COLUMNS,
    DR24LightcurveRecord,
    DR24LightcurveResult,
)


class FakeDR24Backend:
    def __init__(self) -> None:
        self.calls: list[tuple[int, ...]] = []
        self.mode = "all"
        self.started = threading.Event()
        self.release = threading.Event()

    def acquire(self, request: object) -> DR24LightcurveResult:
        objectids = tuple(request.objectids)  # type: ignore[attr-defined]
        self.calls.append(objectids)
        if self.mode == "blocked":
            self.started.set()
            if not self.release.wait(timeout=10):
                raise RuntimeError("simulated delayed DR24 response timed out")
        if self.mode == "error":
            raise RuntimeError("simulated HATS outage")
        record_objectids = (
            ()
            if self.mode == "empty"
            else objectids[:1]
            if self.mode == "partial"
            else objectids
        )
        records_list = []
        for objectid in record_objectids:
            if self.mode == "features":
                epochs = tuple(
                    {
                        "hmjd": 60000.0 + index * 0.1,
                        "mag": 19.0 + 0.2 * np.sin(2.0 * np.pi * index / 10.0),
                        "magerr": 0.05,
                        "clrcoeff": 0.1,
                        "catflags": 0,
                    }
                    for index in range(40)
                )
            else:
                epochs = (
                    {
                        "hmjd": 60000.1,
                        "mag": 18.2,
                        "magerr": 0.03,
                        "clrcoeff": 0.1,
                        "catflags": 0,
                    },
                    {
                        "hmjd": 60000.2,
                        "mag": 18.3,
                        "magerr": 0.04,
                        "clrcoeff": 0.1,
                        "catflags": 32768,
                    },
                    {
                        "hmjd": None,
                        "mag": 18.4,
                        "magerr": 0.02,
                        "clrcoeff": 0.1,
                        "catflags": 0,
                    },
                )
            records_list.append(
                DR24LightcurveRecord(
                    objectid=objectid,
                    filterid=1 if objectid == 101 else 2,
                    fieldid=100,
                    rcid=4,
                    objra=120.0 + objectid / 1000,
                    objdec=-20.0,
                    catalog_nepochs=len(epochs),
                    epochs=epochs,
                    payload_sha256=hashlib.sha256(
                        json.dumps(
                            [
                                {column: epoch[column] for column in PAYLOAD_COLUMNS}
                                for epoch in epochs
                            ],
                            sort_keys=True,
                            separators=(",", ":"),
                            ensure_ascii=True,
                            allow_nan=False,
                        ).encode("utf-8")
                    ).hexdigest(),
                )
            )
        records = tuple(records_list)
        returned_oids = [record.objectid for record in records]
        return DR24LightcurveResult(
            records=records,
            provenance={
                "source": "IRSA ZTF DR24 Lightcurves HATS",
                "query": {"index": "objectid", "objectids": list(objectids)},
                "requested_oids": list(objectids),
                "returned_oids": returned_oids,
                "missing_oids": [
                    objectid for objectid in objectids if objectid not in returned_oids
                ],
                "payload_sha256": {
                    str(record.objectid): record.payload_sha256 for record in records
                },
            },
        )


@pytest.mark.skipif(
    os.getenv("ZTF_DR24_BATCH_UI_TEST") != "1",
    reason="Set ZTF_DR24_BATCH_UI_TEST=1 to run the deterministic browser test.",
)
def test_workbench_loads_and_exports_multiple_dr24_oids(
    tmp_path: Path, monkeypatch
) -> None:
    from playwright.sync_api import sync_playwright

    settings = ApiSettings(
        observation_cache_dir=tmp_path / "cache",
        job_store_path=tmp_path / "jobs.sqlite3",
        result_store_path=tmp_path / "results.sqlite3",
        application_state_path=tmp_path / "settings.json",
        scientific_registry_dir=Path("configs/benchmarks"),
        scientific_evidence_dir=tmp_path / "scientific-evidence",
    )
    from ztf_classifier.validation import source_probe

    def fake_source_probe(output: str | Path) -> dict[str, object]:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        report: dict[str, object] = {
            "retrieved_at": "2026-12-17T00:00:00+00:00",
            "active_source_ids": ["ztf_dr24_source_subset", "alerce_reference"],
            "scientific_interpretation": (
                "Reachability and hashes are provenance evidence only."
            ),
            "sources": [
                {"source_id": "ztf_dr24_source_subset", "status": "REACHABLE"},
                {"source_id": "alerce_reference", "status": "REACHABLE"},
            ],
        }
        path.write_text(json.dumps(report), encoding="utf-8")
        return report

    monkeypatch.setattr(source_probe, "run", fake_source_probe)
    backend = FakeDR24Backend()
    service = ObservationService(
        client=object(),
        cache_dir=settings.observation_cache_dir,
        dr24_backend=backend,  # type: ignore[arg-type]
    )
    app = create_app(settings, observation_service=service)
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=8766, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        ready = False
        for _ in range(120):
            try:
                with urllib.request.urlopen(
                    "http://127.0.0.1:8766/health", timeout=1
                ) as response:
                    ready = response.status == 200
                if ready:
                    break
            except (URLError, TimeoutError, ConnectionError):
                time.sleep(0.5)
        assert ready, "FastAPI did not become ready within 60 seconds"

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1600, "height": 1000})
            page.add_init_script(
                "window.pywebview = {api: {}};"
                "window.setTimeout(() => {"
                "window.pywebview.api.get_api_token = () => Promise.resolve('test-only-token');"
                "window.dispatchEvent(new Event('pywebviewready'));"
                "}, 50);"
            )
            # The non-desktop analysis view must reject an empty OID before
            # constructing or sending an object-analysis request.
            analysis_page = browser.new_page()
            analysis_requests: list[str] = []
            analysis_page.on(
                "request",
                lambda request: (
                    analysis_requests.append(request.url)
                    if "/analysis" in request.url
                    else None
                ),
            )
            analysis_page.goto(
                "http://127.0.0.1:8766/workbench/",
                wait_until="domcontentloaded",
            )
            analysis_page.locator("#runAnalysisButton").wait_for(state="visible")
            analysis_page.locator("#runAnalysisButton").click()
            assert analysis_requests == []
            assert (
                "Enter an object ID before analysis"
                in analysis_page.locator(".connection-state").inner_text()
            )
            analysis_page.close()

            page.goto(
                "http://127.0.0.1:8766/workbench/?desktop=1",
                wait_until="domcontentloaded",
            )
            page.wait_for_function(
                "() => document.querySelectorAll('#missionStatusRows .mission-status-row').length === 5",
                timeout=10_000,
            )
            assert page.locator("html").get_attribute("lang") == "en"
            assert page.locator("html").get_attribute("dir") == "ltr"
            assert page.get_by_role("heading", name="Scientific Overview").is_visible()
            assert page.locator(".mission-banner").is_visible()
            assert page.locator(".mission-metrics .mission-metric").count() == 4
            assert page.locator("#missionStatusRows .mission-status-row").count() == 5
            assert page.locator(".system-core-panel").is_visible()
            page.wait_for_function(
                "() => document.querySelectorAll('#systemCoreMetrics .system-core-item').length === 4",
                timeout=10_000,
            )
            assert page.locator("#systemCoreMetrics .system-core-item").count() == 4
            assert page.locator("#missionValidationStatus").inner_text() not in {
                "",
                "CHECKING",
            }
            assert page.locator("#missionResultCount").inner_text() == "0"
            assert (
                "No saved scientific results are available yet."
                in page.locator("#missionReviewQueue").inner_text()
            )
            assert page.get_by_text("SCIENTIFIC GATE:", exact=False).is_visible()
            artifact_dir = Path("test-artifacts")
            artifact_dir.mkdir(parents=True, exist_ok=True)
            page.screenshot(
                path=str(artifact_dir / "mission-control-dashboard.png"),
                full_page=True,
            )
            page.locator('[data-view="dr24"]').click()
            page.locator("#dr24ObjectIds").fill("101, 202")
            page.locator("#dr24LoadButton").click()
            page.wait_for_function(
                "() => document.querySelector('#dr24Status')?.textContent.includes('Create or open a workspace')",
                timeout=5_000,
            )
            assert (
                "Create or open a workspace before requesting DR24 data."
                in page.locator("#dr24Status").inner_text()
            )
            assert (
                "No acquisition was attempted"
                in page.locator("#dr24Results").inner_text()
            )
            assert (
                "Create or open a workspace"
                in page.locator("#dr24Results").inner_text()
            )
            assert "NOT RUN" in page.locator("#dr24Provenance").inner_text()
            assert page.locator("#dr24ExportButton").is_disabled()
            assert backend.calls == []
            page.locator('[data-view="workspaces"]').click()
            page.locator("#workspaceName").fill("CI desktop workspace")
            page.locator("#workspaceCreateForm button[type=submit]").click()
            page.wait_for_function(
                "() => document.querySelector('#workspaceStatus')?.textContent.includes('active workspace:')",
                timeout=5_000,
            )
            assert page.locator("#workspaceStatus").is_visible()
            assert page.locator('[data-view="validation"]').is_visible()
            assert page.locator('[data-view="classification"]').is_hidden()
            assert page.locator('[data-view="features"]').is_hidden()
            assert page.locator('[data-view="observations"]').is_hidden()
            assert page.locator(".sidebar .nav-item:not([hidden])").count() == 11
            assert page.locator(".sidebar .nav-item:not([hidden])").evaluate_all(
                "(items) => items.map((item) => item.dataset.view)"
            ) == [
                "desktop-home",
                "workspaces",
                "dr24",
                "catalog",
                "batch",
                "sources",
                "desktop-provenance",
                "validation",
                "desktop-export",
                "desktop-settings",
                "desktop-help",
            ]
            page.locator('[data-view="validation"]').click()
            assert page.locator("#validationStatus").is_visible()
            assert page.locator("#validationExternal").count() == 0
            assert page.locator("#validationExternalRows").count() == 0
            assert page.locator("#validationProbeRunButton").is_visible()
            page.locator("#validationProbeRunButton").click()
            page.wait_for_function(
                "() => document.querySelector('#validationProbeExecution')?.textContent.includes('SUCCEEDED')",
                timeout=10_000,
            )
            probe_status = page.locator("#validationProbeExecution").inner_text()
            assert "2/2 sources reachable (REACHABLE)" in probe_status
            assert "Evidence:" in probe_status
            assert (settings.scientific_evidence_dir / "source_probe.json").is_file()
            assert page.locator("#validationStatus").inner_text() == "NOT_VERIFIED"
            page.locator('[data-view="dr24"]').click()
            page.locator("#dr24ObjectIds").wait_for(state="visible")
            page.locator("#dr24ObjectIds").fill("101, 202")
            page.locator("#dr24LoadButton").click()
            page.wait_for_function(
                "() => { const text = document.querySelector('#dr24Status')?.textContent || ''; return text.includes('Raw DR24 response received') || text.includes('failed') || text.includes('HTTP '); }",
                timeout=10_000,
            )
            status_text = page.locator("#dr24Status").inner_text()
            assert "Raw DR24 response received" in status_text, (
                f"DR24 browser request did not complete successfully: {status_text}"
            )

            assert backend.calls == [(101, 202)]
            assert page.locator("#dr24Results .panel").count() == 2
            assert page.get_by_text("OID 101 · filter g").is_visible()
            assert page.get_by_text("OID 202 · filter r").is_visible()
            assert page.locator("#dr24Results svg circle").count() == 4
            assert page.locator("#dr24Results svg .dr24-error-bar").count() == 4
            assert page.locator("#dr24Results .report-content").count() == 2
            assert page.get_by_text("Descriptive time-series summary").count() == 2
            assert page.get_by_text("Median sampling interval (days)").count() == 2
            assert (
                "DIAGNOSTIC_NOT_PRODUCTION_APPROVED"
                in page.locator("#dr24Results").inner_text()
            )
            assert (
                '"invalid_photometry_epochs": 1'
                in page.locator("#dr24Results .report-content").first.inner_text()
            )
            assert page.locator("#dr24Results tbody tr").count() == 6
            provenance = json.loads(page.locator("#dr24Provenance").inner_text())
            assert provenance["requested_oids"] == [101, 202]
            assert provenance["returned_oids"] == [101, 202]
            assert provenance["missing_oids"] == []

            # Navigating between menus must restore the active workspace session
            # without issuing another DR24 request.
            page.locator('[data-view="desktop-home"]').click()
            page.locator('[data-view="workspaces"]').click()
            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => document.querySelector('#dr24ObjectIds')?.value === '101, 202'",
                timeout=5_000,
            )
            assert page.locator("#dr24ObjectIds").input_value() == "101, 202"
            assert page.locator("#dr24Results .panel").count() == 2
            assert page.locator("#dr24ExportButton").is_enabled()
            assert json.loads(page.locator("#dr24Provenance").inner_text())[
                "requested_oids"
            ] == [101, 202]
            assert backend.calls == [(101, 202)]

            # A newly active workspace must start with an isolated empty session.
            page.locator('[data-view="workspaces"]').click()
            page.locator("#workspaceName").fill("Second isolated workspace")
            page.locator("#workspaceCreateForm button[type=submit]").click()
            page.wait_for_function(
                "() => document.querySelector('#workspaceStatus')?.textContent.includes('active workspace:')",
                timeout=5_000,
            )
            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => document.querySelector('#dr24ObjectIds')?.value === '' && "
                "document.querySelector('#dr24Results')?.textContent.includes('Enter up to 10 OIDs')",
                timeout=5_000,
            )
            assert page.locator("#dr24ObjectIds").input_value() == ""
            assert "Enter up to 10 OIDs" in page.locator("#dr24Results").inner_text()
            assert page.locator("#dr24ExportButton").is_disabled()
            assert backend.calls == [(101, 202)]

            # Re-open the original workspace during this app process and restore
            # its own session, not the second workspace's empty state.
            page.locator('[data-view="workspaces"]').click()
            original_workspace = page.locator(".workspace-list-item").filter(
                has_text="CI desktop workspace"
            )
            original_workspace.locator("[data-open-workspace]").click()
            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => document.querySelector('#dr24ObjectIds')?.value === '101, 202'",
                timeout=5_000,
            )
            assert page.locator("#dr24ObjectIds").input_value() == "101, 202"
            assert page.locator("#dr24Results .panel").count() == 2
            assert page.locator("#dr24ExportButton").is_enabled()
            assert backend.calls == [(101, 202)]

            with page.expect_download(timeout=10_000) as download_info:
                page.locator("#dr24ExportButton").click()
            download = download_info.value
            exported = json.loads(Path(download.path()).read_text(encoding="utf-8"))
            assert exported["export_schema_version"] == "ztf-dr24-raw-export-v0.3"
            assert [
                record["objectid"] for record in exported["source_payload"]["records"]
            ] == [101, 202]
            assert len(exported["source_payload"]["qc_assessments"]) == 2
            assert exported["source_payload"]["records"][0]["epochs"][2]["hmjd"] is None

            page.locator('[data-view="desktop-provenance"]').click()
            assert (
                "requested_oids" in page.locator("#desktopProvenanceJson").inner_text()
            )
            page.locator('[data-view="desktop-export"]').click()
            assert page.locator("#desktopDownloadJson").is_enabled()

            # Restoring a saved export must not leave the previous rendered curves beside it.
            page.locator('[data-view="workspaces"]').click()
            page.wait_for_function(
                "() => document.querySelectorAll('[data-restore-export]').length === 1",
                timeout=5_000,
            )
            page.locator("[data-restore-export]").first.click()
            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => document.querySelector('#dr24ObjectIds')?.value === '101, 202' && "
                "document.querySelector('#dr24Results')?.textContent.includes('Raw export restored')",
                timeout=5_000,
            )
            assert page.locator("#dr24Results .chart").count() == 0
            assert json.loads(page.locator("#dr24Provenance").inner_text())[
                "requested_oids"
            ] == [101, 202]
            assert page.locator("#dr24ExportButton").is_enabled()

            page.locator('[data-view="dr24"]').click()
            backend.mode = "empty"
            page.locator("#dr24ObjectIds").fill("303")
            page.locator("#dr24LoadButton").click()
            page.wait_for_function(
                "() => { try { const p = JSON.parse(document.querySelector('#dr24Provenance')?.textContent || '{}'); "
                "return p.requested_oids?.[0] === 303 && p.returned_oids?.length === 0; } catch { return false; } }",
                timeout=10_000,
            )
            assert page.locator("#dr24ExportButton").is_disabled()
            page.locator('[data-view="desktop-export"]').click()
            assert page.locator("#desktopDownloadJson").is_disabled()
            assert "No returned records" in page.locator(".panel").inner_text()

            page.locator('[data-view="dr24"]').click()
            backend.mode = "partial"
            page.locator("#dr24ObjectIds").fill("404, 505")
            page.locator("#dr24LoadButton").click()
            page.wait_for_function(
                "() => { try { const p = JSON.parse(document.querySelector('#dr24Provenance')?.textContent || '{}'); "
                "return JSON.stringify(p.requested_oids) === '[404,505]'; } catch { return false; } }",
                timeout=10_000,
            )
            assert page.locator("#dr24ExportButton").is_enabled()
            partial_provenance = json.loads(
                page.locator("#dr24Provenance").inner_text()
            )
            assert partial_provenance["requested_oids"] == [404, 505]
            assert partial_provenance["returned_oids"] == [404]
            assert partial_provenance["missing_oids"] == [505]
            with page.expect_download(timeout=10_000) as partial_download_info:
                page.locator("#dr24ExportButton").click()
            partial_export = json.loads(
                Path(partial_download_info.value.path()).read_text(encoding="utf-8")
            )
            assert partial_export["source_payload"]["provenance"]["requested_oids"] == [
                404,
                505,
            ]
            assert [
                record["objectid"]
                for record in partial_export["source_payload"]["records"]
            ] == [404]

            page.locator('[data-view="dr24"]').click()
            backend.mode = "error"
            page.locator("#dr24ObjectIds").fill("606")
            page.locator("#dr24LoadButton").click()
            page.wait_for_function(
                "() => document.querySelector('#dr24Status')?.textContent.includes('Latest DR24 acquisition failed')",
                timeout=10_000,
            )
            assert page.locator("#dr24ExportButton").is_enabled()
            assert (
                "Previous successful result for OIDs 404, 505 remains available."
                in page.locator("#dr24Status").inner_text()
            )
            retained_provenance = json.loads(
                page.locator("#dr24Provenance").inner_text()
            )
            assert retained_provenance["requested_oids"] == [404, 505]

            page.locator('[data-view="desktop-export"]').click()
            assert page.locator("#desktopDownloadJson").is_enabled()

            page.locator('[data-view="dr24"]').click()
            page.locator("#dr24ObjectIds").fill("101,101")
            page.locator("#dr24LoadButton").click()
            assert (
                "Duplicate object IDs are not allowed"
                in page.locator("#dr24Status").inner_text()
            )
            assert backend.calls == [(101, 202), (303,), (404, 505), (606,)]

            page.locator("#dr24ObjectIds").fill(
                ",".join(str(value) for value in range(1, 12))
            )
            page.locator("#dr24LoadButton").click()
            assert (
                "Enter between 1 and 10 object IDs."
                in page.locator("#dr24Status").inner_text()
            )
            assert backend.calls == [(101, 202), (303,), (404, 505), (606,)]

            # A delayed response must remain attached to its originating workspace.
            backend.mode = "blocked"
            backend.started.clear()
            backend.release.clear()
            page.locator('[data-view="dr24"]').click()
            page.locator("#dr24ObjectIds").fill("707")
            page.locator("#dr24LoadButton").click()
            assert backend.started.wait(timeout=5), (
                "DR24 request did not reach the delayed backend"
            )

            page.locator('[data-view="workspaces"]').click()
            page.locator("#workspaceName").fill("Third isolated workspace")
            page.locator("#workspaceCreateForm button[type=submit]").click()
            page.wait_for_function(
                "() => document.querySelector('#workspaceStatus')?.textContent.includes('active workspace:')",
                timeout=5_000,
            )
            backend.release.set()
            page.wait_for_timeout(300)

            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => { const input = document.querySelector('#dr24ObjectIds'); "
                "const status = document.querySelector('#dr24Status'); "
                "return input && !input.disabled && status && "
                "status.textContent !== 'Restoring the active workspace session…'; }",
                timeout=5_000,
            )
            assert page.locator("#dr24ObjectIds").input_value() == ""
            assert "Enter up to 10 OIDs" in page.locator("#dr24Results").inner_text()
            assert page.locator("#dr24ExportButton").is_disabled()

            page.locator('[data-view="workspaces"]').click()
            original_workspace = page.locator(".workspace-list-item").filter(
                has_text="CI desktop workspace"
            )
            original_workspace.locator("[data-open-workspace]").click()
            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => document.querySelector('#dr24ObjectIds')?.value === '707'",
                timeout=5_000,
            )
            assert page.locator("#dr24ObjectIds").input_value() == "707"
            page.wait_for_function(
                "() => { try { const p = JSON.parse(document.querySelector('#dr24Provenance')?.textContent || '{}'); "
                "return p.requested_oids?.[0] === 707 && document.querySelector('#dr24Status')?.textContent.includes('Raw DR24 response received'); } catch { return false; } }",
                timeout=10_000,
            )
            assert page.locator("#dr24Results .panel").count() == 1
            assert backend.calls == [(101, 202), (303,), (404, 505), (606,), (707,)]
            # Re-loading this OID must reuse its stored raw payload. Changing the
            # fake backend mode proves no new source acquisition is needed.
            backend.mode = "features"
            page.locator("#dr24LoadButton").click()
            page.wait_for_function(
                "() => document.querySelector('#dr24Status')?.textContent.includes('Raw DR24 response received')",
                timeout=10_000,
            )
            assert page.locator("#dr24Results .dr24-feature-button").count() == 1
            assert (
                page.locator(".dr24-feature-button").evaluate(
                    "(button) => button.parentElement.querySelector('.dr24-feature-policy')?.id"
                )
                == "dr24FeaturePolicy-707"
            )
            feature_requests: list[str] = []
            page.on(
                "request",
                lambda request: (
                    feature_requests.append(request.url)
                    if "/features" in request.url
                    else None
                ),
            )
            page.locator("#dr24FeaturePolicy-707").select_option("likely_usable")
            assert (
                page.locator("#dr24FeaturePolicy-707").input_value() == "likely_usable"
            )
            page.locator('[data-view="workspaces"]').click()
            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => document.querySelector('#dr24FeaturePolicy-707')?.value === 'likely_usable'",
                timeout=5_000,
            )
            assert (
                page.locator(".dr24-feature-button").evaluate(
                    "(button) => button.parentElement.querySelector('.dr24-feature-policy')?.value"
                )
                == "likely_usable"
            )
            page.locator(".dr24-feature-button").click()
            page.wait_for_function(
                "() => document.querySelector('#dr24FeatureResult-707')?.textContent.includes('ztf-dr24-native-feature-v1')",
                timeout=10_000,
            )
            feature_text = page.locator("#dr24FeatureResult-707").inner_text()
            assert any(
                "quality_policy=likely_usable" in url for url in feature_requests
            ), feature_requests
            assert "NOT EVALUATED" in feature_text
            assert "Input SHA-256" in feature_text
            assert "Quality policy" in feature_text
            assert "likely_usable" in feature_text
            assert "g_n_obs" in feature_text
            assert "r_n_obs" in feature_text
            assert "Not eligible" in feature_text
            assert "No model inference" in feature_text
            assert (
                "Classification was not evaluated"
                in page.locator("#dr24Status").inner_text()
            )
            assert page.locator(
                "#dr24FeatureResult-707 .dr24-feature-report-button"
            ).is_visible()
            with page.expect_download(timeout=10_000) as feature_report_info:
                page.locator(
                    "#dr24FeatureResult-707 .dr24-feature-report-button"
                ).click()
            feature_report = Path(feature_report_info.value.path()).read_text(
                encoding="utf-8"
            )
            assert "# ZTF DR24 Feature Analysis Report" in feature_report
            assert "Report schema: ztf-dr24-feature-report-v2" in feature_report
            assert "## Data handling scopes" in feature_report
            assert (
                "Raw acquisition: all source epochs remain preserved." in feature_report
            )
            assert (
                "Feature extraction: the selected quality policy is applied to a working copy."
                in feature_report
            )
            assert "raw_acquisition_provenance" in feature_report
            assert "feature_analysis_provenance" in feature_report
            assert "## Execution environment" in feature_report
            assert (
                "The feature-output SHA-256 is an exact serialization hash."
                in feature_report
            )
            assert '"python_version"' in feature_report
            assert '"processor"' in feature_report
            assert '"astropy"' in feature_report
            assert "Feature quality definition: catflags < 32768" in feature_report
            assert "Classification status: NOT_EVALUATED" in feature_report
            assert "Input observation SHA-256" in feature_report
            assert "Feature output SHA-256" in feature_report
            assert "No model was invoked" in feature_report
            assert "No cross-OID grouping" in feature_report
            assert "## Feature values" in feature_report
            assert feature_report.count("\n") > 20
            assert backend.calls == [
                (101, 202),
                (303,),
                (404, 505),
                (606,),
                (707,),
            ]

            page.locator('[data-view="desktop-home"]').click()
            page.locator('[data-view="dr24"]').click()
            page.wait_for_function(
                "() => document.querySelector('#dr24FeatureResult-707')?.textContent.includes('ztf-dr24-native-feature-v1')",
                timeout=5_000,
            )
            assert (
                "NOT EVALUATED" in page.locator("#dr24FeatureResult-707").inner_text()
            )
            assert (
                "likely_usable" in page.locator("#dr24FeatureResult-707").inner_text()
            )
            assert (
                page.locator("#dr24FeaturePolicy-707").input_value() == "likely_usable"
            )
            assert backend.calls[-1] == (707,)
            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=10)
