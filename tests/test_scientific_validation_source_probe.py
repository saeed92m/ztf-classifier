from ztf_classifier.validation.source_probe import PROBES, run


def test_source_probe_is_limited_to_active_park_sources():
    assert set(PROBES) == {"ztf_dr24_source_subset", "alerce_reference"}


def test_source_probe_writes_only_active_sources_without_live_network(tmp_path):
    requested_urls = []

    def fake_fetch(url: str):
        requested_urls.append(url)
        return 200, b"fixture", "application/octet-stream"

    report = run(tmp_path / "probe.json", fetcher=fake_fetch)

    assert requested_urls == [
        PROBES["ztf_dr24_source_subset"],
        PROBES["alerce_reference"],
    ]
    assert report["active_source_ids"] == ["ztf_dr24_source_subset", "alerce_reference"]
    assert {item["source_id"] for item in report["sources"]} == {
        "ztf_dr24_source_subset",
        "alerce_reference",
    }
    assert all(item["status"] == "REACHABLE" for item in report["sources"])
    assert all(item["sha256"] for item in report["sources"])
