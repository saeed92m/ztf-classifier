from pathlib import Path


def test_dr24_progress_helper_stays_indeterminate_until_validation() -> None:
    """The network helper must not report completion before payload validation."""
    app_js = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "ztf_classifier"
        / "web"
        / "static"
        / "app.js"
    )
    source = app_js.read_text(encoding="utf-8")

    helper_start = source.index("async function fetchJsonWithProgress")
    helper_end = source.index("\nasync function fetchJson(", helper_start)
    helper = source[helper_start:helper_end]

    assert "onProgress(100" not in helper
    assert helper.count('onProgress(null, "Response received; validating")') == 2


def test_dr24_progress_reaches_100_only_after_success_persistence_and_render() -> None:
    """The UI completion state must follow the successful operation record and render."""
    app_js = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "ztf_classifier"
        / "web"
        / "static"
        / "app.js"
    )
    source = app_js.read_text(encoding="utf-8")
    request_start = source.index('const payload = await fetchJsonWithProgress')
    success_record = source.index('status: "SUCCEEDED"', request_start)
    render_results = source.index("const rendered = records.map", request_start)
    completion = source.index(
        'setDr24Progress(hasReturnedRecords ? "DR24 acquisition complete" : "No DR24 records returned", 100, "complete", targetSession);',
        request_start,
    )

    assert request_start < success_record < render_results < completion
