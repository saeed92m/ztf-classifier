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

    class FakeOpener:
        def open(self, *_args, **_kwargs):
            return FakeResponse()

    monkeypatch.setattr(
        source_probe, "build_opener", lambda *_args, **_kwargs: FakeOpener()
    )
    with pytest.raises(ValueError, match="exceeds"):
        source_probe.fetch(PROBES["ztf_dr24_source_subset"])


def test_source_probe_fetch_rejects_cross_host_redirect_before_following():
    from urllib.request import Request

    handler = source_probe._SameHostHTTPSRedirectHandler("irsa.ipac.caltech.edu")
    request = Request(PROBES["ztf_dr24_source_subset"])
    with pytest.raises(ValueError, match="redirect"):
        handler.redirect_request(
            request,
            None,
            302,
            "Found",
            {},
            "https://unexpected.example/data",
        )


def test_source_probe_fetch_rejects_downgrade_redirect_before_following():
    from urllib.request import Request

    handler = source_probe._SameHostHTTPSRedirectHandler("irsa.ipac.caltech.edu")
    request = Request(PROBES["ztf_dr24_source_subset"])
    with pytest.raises(ValueError, match="redirect"):
        handler.redirect_request(
            request,
            None,
            302,
            "Found",
            {},
            "http://irsa.ipac.caltech.edu/data",
        )


def test_source_probe_fetch_allows_same_host_https_redirect():
    from urllib.request import Request

    handler = source_probe._SameHostHTTPSRedirectHandler("irsa.ipac.caltech.edu")
    request = Request(PROBES["ztf_dr24_source_subset"])
    redirected = handler.redirect_request(
        request,
        None,
        302,
        "Found",
        {},
        "https://irsa.ipac.caltech.edu/new-path",
    )
    assert redirected is not None
    assert redirected.full_url == "https://irsa.ipac.caltech.edu/new-path"


@pytest.mark.parametrize(
    "target_url",
    [
        "https://user@irsa.ipac.caltech.edu/data",
        "https://irsa.ipac.caltech.edu:8443/data",
    ],
)
def test_source_probe_fetch_rejects_unsafe_redirect_authority(target_url):
    from urllib.request import Request

    handler = source_probe._SameHostHTTPSRedirectHandler("irsa.ipac.caltech.edu")
    request = Request(PROBES["ztf_dr24_source_subset"])
    with pytest.raises(ValueError, match="redirect"):
        handler.redirect_request(request, None, 302, "Found", {}, target_url)


@pytest.mark.parametrize(
    "url",
    [
        "http://irsa.ipac.caltech.edu/data",
        "https://user@irsa.ipac.caltech.edu/data",
        "https://irsa.ipac.caltech.edu:8443/data",
    ],
)
def test_source_probe_fetch_rejects_invalid_initial_url(url):
    with pytest.raises(ValueError, match="configured HTTPS URL"):
        source_probe.fetch(url)
