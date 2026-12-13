import zipfile
from io import BytesIO
from pathlib import Path

from ztf_classifier.validation.acquisition import AcquisitionRequest, acquire_source


def _sample_response_payload(*rows: str) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(
            "response.tsv",
            "object_id\n" + "".join(f"{row}\n" for row in rows),
        )
    return buffer.getvalue()


def test_acquisition_is_content_addressed_and_emits_evidence(tmp_path: Path):
    payload = _sample_response_payload("1", "2", "3")
    destination = tmp_path / "snapshot.zip"

    def fetcher(url: str, timeout: float) -> bytes:
        assert url == "https://example.test/snapshot"
        assert timeout == 5
        return payload

    result = acquire_source(
        AcquisitionRequest(
            benchmark_id="alerce_reference",
            source_id="alerce_reference",
            destination=destination,
            urls=("https://example.test/snapshot",),
            timeout_seconds=5,
        ),
        code_version="test",
        fetcher=fetcher,
    )

    assert result.status == "ACQUIRED"
    assert result.artifact is not None
    assert result.evidence_manifest is not None
    assert result.evidence_manifest.row_count is None
    assert destination.read_bytes() == payload
    assert result.evidence_manifest.verify(tmp_path) == []


def test_acquisition_rejects_expected_hash_mismatch(tmp_path: Path):
    revision = "0123456789abcdef0123456789abcdef01234567"
    url = (
        "https://huggingface.co/datasets/StarEmbed/ZTF_40k/"
        f"resolve/{revision}/data/train-00000-of-00002.parquet"
    )
    result = acquire_source(
        AcquisitionRequest(
            benchmark_id="star_embed_ztf_40k",
            source_id="star_embed_ztf_40k",
            destination=tmp_path / "snapshot.bin",
            urls=(url,),
            expected_sha256="0" * 64,
            query_manifest={"revision": revision},
        ),
        code_version="test",
        fetcher=lambda _url, _timeout: b"actual",
    )

    assert result.status == "BLOCKED_EXTERNAL"
    assert result.artifact is None
    assert "SHA-256 mismatch" in (result.error or "")
    assert not (tmp_path / "snapshot.bin").exists()


def test_acquisition_tries_fallback_urls(tmp_path: Path):
    calls: list[str] = []

    def fetcher(url: str, timeout: float) -> bytes:
        calls.append(url)
        if url.endswith("/primary"):
            raise OSError("temporary outage")
        return b"fallback"

    result = acquire_source(
        AcquisitionRequest(
            benchmark_id="ztf_dr24_source_subset",
            source_id="ztf_dr24_source_subset",
            destination=tmp_path / "snapshot.bin",
            urls=("https://example.test/primary", "https://example.test/fallback"),
        ),
        code_version="test",
        fetcher=fetcher,
    )

    assert result.status == "ACQUIRED"
    assert calls == [
        "https://example.test/primary",
        "https://example.test/fallback",
    ]


def test_acquisition_rejects_non_http_urls(tmp_path: Path):
    result = acquire_source(
        AcquisitionRequest(
            benchmark_id="alerce_reference",
            source_id="alerce_reference",
            destination=tmp_path / "snapshot.bin",
            urls=("file:///etc/passwd",),
        ),
        code_version="test",
        fetcher=lambda _url, _timeout: b"never",
    )

    assert result.status == "BLOCKED_EXTERNAL"
    assert "unsupported acquisition URL" in (result.error or "")
    assert not (tmp_path / "snapshot.bin").exists()


def test_star_embed_rejects_floating_revision_without_network_access(tmp_path: Path):
    fetch_called = False

    def fetcher(_url: str, _timeout: float) -> bytes:
        nonlocal fetch_called
        fetch_called = True
        return b"must not be downloaded"

    result = acquire_source(
        AcquisitionRequest(
            benchmark_id="star_embed_ztf_40k",
            source_id="star_embed_ztf_40k",
            destination=tmp_path / "star_embed",
            urls=(
                (
                    "https://huggingface.co/datasets/StarEmbed/ZTF_40k/"
                    "resolve/resolve_at_acquisition/data/train-00000-of-00002.parquet"
                ),
            ),
            query_manifest={"revision": "resolve_at_acquisition"},
        ),
        code_version="test",
        fetcher=fetcher,
    )

    assert result.status == "BLOCKED_EXTERNAL"
    assert "resolve_at_acquisition is not allowed" in (result.error or "")
    assert not fetch_called
    assert not (tmp_path / "star_embed").exists()
