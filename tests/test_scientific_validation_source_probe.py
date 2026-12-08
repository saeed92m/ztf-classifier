from ztf_classifier.validation.source_probe import PROBES, run


def test_source_probe_covers_all_active_source_lanes():
    assert set(PROBES) == {
        "star_embed_ztf_40k",
        "leaves_dr1",
        "ztf_dr24_source_subset",
        "gaia_dr4_astrometry",
        "alerce_reference",
    }


def test_source_probe_writes_source_terms_and_hashes_without_live_network(tmp_path):
    requested_urls = []

    def fake_fetch(url: str):
        requested_urls.append(url)
        return 200, b"fixture", "application/octet-stream"

    report = run(tmp_path / "probe.json", fetcher=fake_fetch)

    assert requested_urls == list(PROBES.values())
    assert report["active_source_ids"] == list(PROBES)
    assert {item["source_id"] for item in report["sources"]} == set(PROBES)
    assert all(item["status"] == "REACHABLE" for item in report["sources"])
    assert all(item["sha256"] for item in report["sources"])
    for item in report["sources"]:
        assert item["license_name"]
        assert item["terms_url"].startswith("https://")
        assert item["allowed_use"]
        assert item["attribution"]
