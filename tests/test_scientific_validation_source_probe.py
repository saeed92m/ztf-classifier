import pytest

from ztf_classifier.validation import source_probe
from ztf_classifier.validation.source_probe import MAX_RESPONSE_BYTES, PROBES, run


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
    assert not list(tmp_path.glob("*.tmp"))


def test_source_probe_fetch_rejects_oversized_responses(monkeypatch):
    class FakeResponse:
        status = 200

        def __init__(self):
            self.headers = {"Content-Type": "text/plain"}

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def geturl(self):
            return PROBES["ztf_dr24_source_subset"]

        def read(self, limit):
            assert limit == MAX_RESPONSE_BYTES + 1
            return b"x" * limit

    monkeypatch.setattr(
        source_probe, "urlopen", lambda *_args, **_kwargs: FakeResponse()
    )
    with pytest.raises(ValueError, match="exceeds"):
        source_probe.fetch(PROBES["ztf_dr24_source_subset"])


def test_source_probe_fetch_rejects_cross_host_redirects(monkeypatch):
    class FakeResponse:
        status = 200

        def __init__(self):
            self.headers = {"Content-Type": "text/plain"}

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def geturl(self):
            return "https://unexpected.example/data"

        def read(self, _limit):
            raise AssertionError("The response body must not be read.")

    monkeypatch.setattr(
        source_probe, "urlopen", lambda *_args, **_kwargs: FakeResponse()
    )
    with pytest.raises(ValueError, match="redirect"):
        source_probe.fetch(PROBES["ztf_dr24_source_subset"])
