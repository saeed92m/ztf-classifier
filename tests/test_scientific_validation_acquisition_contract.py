import pytest

from ztf_classifier.validation.acquisition import (
    AcquisitionError,
    AcquisitionRequest,
    _validate_star_embed_urls,
    acquire_source,
    request_from_benchmark,
)


def _cpvs_payload() -> bytes:
    import zipfile
    from io import BytesIO

    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("Table2.txt", "SourceID\n1\n2\n")
    return buffer.getvalue()


def test_request_from_benchmark_binds_canonical_source_and_version():
    request = request_from_benchmark(
        "configs/benchmarks",
        "ztf_periodic_781k",
        destination="/tmp/cpvs.parquet",
        urls=("https://example.test/cpvs",),
    )
    assert request.benchmark_id == "ztf_periodic_781k"
    assert request.source_id == "ztf_periodic_781k"
    assert request.source_version == "v1 published 2020-06-11"


def test_request_from_benchmark_uses_pinned_star_embed_revision():
    request = request_from_benchmark(
        "configs/benchmarks",
        "star_embed_ztf_40k",
        destination="/tmp/star_embed.snapshot",
    )
    revision = "33046797fb619f93a991aa4e38a9dc36f27e2d24"
    assert len(request.urls) == 5
    assert request.query_manifest["revision"] == revision
    assert all(f"/resolve/{revision}/" in url for url in request.urls)
    assert len(request.expected_sha256s) == 5
    assert all(len(digest) == 64 for digest in request.expected_sha256s)


def test_730k_request_requires_parent_evidence_binding():
    with pytest.raises(AcquisitionError, match="parent_evidence_sha256"):
        request_from_benchmark(
            "configs/benchmarks",
            "ztf_periodic_730k",
            destination="/tmp/cpvs-730k.derived",
        )


def test_acquisition_rejects_html_payload_without_creating_evidence(tmp_path):
    request = AcquisitionRequest(
        benchmark_id="ztf_periodic_781k",
        source_id="star_embed_ztf_40k",
        destination=tmp_path / "artifact.bin",
        urls=("https://example.test/landing",),
        source_version="2026-05 dataset snapshot",
    )

    def fetcher(_url: str, _timeout: float) -> bytes:
        return b"<html><body>landing page</body></html>"

    result = acquire_source(request, code_version="test", fetcher=fetcher)
    assert result.status == "BLOCKED_EXTERNAL"
    assert not request.destination.exists()
    assert result.evidence_manifest is None


def test_multi_artifact_acquisition_binds_all_artifacts(tmp_path):
    payloads = {
        "https://example.test/a": _cpvs_payload(),
        "https://example.test/b": b"beta",
    }
    request = AcquisitionRequest(
        benchmark_id="ztf_periodic_781k",
        source_id="ztf_periodic_781k",
        destination=tmp_path / "snapshot",
        urls=tuple(payloads),
        artifact_names=("a.zip", "b.bin"),
    )
    result = acquire_source(
        request, code_version="test", fetcher=lambda url, _timeout: payloads[url]
    )
    assert result.status == "ACQUIRED"
    assert result.evidence_manifest is not None
    assert len(result.evidence_manifest.artifacts) == 2
    assert result.evidence_manifest.row_count == 2


def test_star_embed_url_validation_rejects_unpinned_revision():
    revision = "resolve_at_acquisition"
    urls = (
        (
            "https://huggingface.co/datasets/StarEmbed/ZTF_40k/"
            f"resolve/{revision}/data/train-00000-of-00002.parquet"
        ),
    )
    with pytest.raises(AcquisitionError, match="resolve_at_acquisition is not allowed"):
        _validate_star_embed_urls(urls, {"revision": revision})


def test_star_embed_url_validation_accepts_only_urls_bound_to_pinned_revision():
    revision = "0123456789abcdef0123456789abcdef01234567"
    urls = (
        (
            "https://huggingface.co/datasets/StarEmbed/ZTF_40k/"
            f"resolve/{revision}/data/train-00000-of-00002.parquet"
        ),
    )
    validated_urls, manifest = _validate_star_embed_urls(urls, {"revision": revision})
    assert validated_urls == urls
    assert manifest["revision"] == revision

    floating_urls = (
        (
            "https://huggingface.co/datasets/StarEmbed/ZTF_40k/"
            "resolve/resolve_at_acquisition/data/train-00000-of-00002.parquet"
        ),
    )
    with pytest.raises(
        AcquisitionError, match="must be bound to the pinned commit SHA"
    ):
        _validate_star_embed_urls(floating_urls, {"revision": revision})


def test_star_embed_acquisition_blocks_unpinned_revision_before_download(tmp_path):
    request = AcquisitionRequest(
        benchmark_id="star_embed_ztf_40k",
        source_id="star_embed_ztf_40k",
        destination=tmp_path / "star_embed",
        urls=(
            (
                "https://huggingface.co/datasets/StarEmbed/ZTF_40k/"
                "resolve/resolve_at_acquisition/data/train-00000-of-00002.parquet"
            ),
        ),
        expected_sha256s=("a" * 64,),
        query_manifest={"revision": "resolve_at_acquisition"},
        artifact_names=("train-00000-of-00002.parquet",),
    )
    fetch_called = False

    def fetcher(_url: str, _timeout: float) -> bytes:
        nonlocal fetch_called
        fetch_called = True
        return b"must not be downloaded"

    result = acquire_source(request, code_version="test", fetcher=fetcher)
    assert result.status == "BLOCKED_EXTERNAL"
    assert "resolve_at_acquisition is not allowed" in (result.error or "")
    assert not fetch_called
    assert not request.destination.exists()
