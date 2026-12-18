from __future__ import annotations

import hashlib
import io
import zipfile

import pytest

from scripts import acquire_frozen_reference_evidence as evidence


def _valid_zip() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("sample.csv", "id,value\n1,2\n")
    return buffer.getvalue()


def test_invalid_cached_archive_is_retried_and_replaced(tmp_path, monkeypatch):
    payload = _valid_zip()
    monkeypatch.setitem(
        evidence.SOURCES,
        "test_reference",
        {
            "url": "https://example.invalid/sample.zip",
            "filename": "sample.zip",
            "md5": hashlib.md5(payload).hexdigest(),
            "archive_type": "zip",
            "expected_size_bytes": len(payload),
            "required_members": set(),
        },
    )
    target = tmp_path / "sample.zip"
    target.write_bytes(b"stale-corrupt-cache")
    downloads = iter((b"x" * len(payload), payload))
    attempts = []

    def fake_download(url, path, *, expected_size_bytes=None):
        attempts.append(url)
        assert expected_size_bytes == len(payload)
        path.write_bytes(next(downloads))

    monkeypatch.setattr(evidence, "_download", fake_download)

    manifest_path = evidence.acquire("test_reference", tmp_path)

    assert len(attempts) == 2
    assert target.read_bytes() == payload
    assert manifest_path.exists()
    assert zipfile.is_zipfile(target)
    import json

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["size_bytes"] == len(payload)
    assert manifest["expected_size_bytes"] == len(payload)

class _FakeResponse:
    def __init__(self, payload: bytes, content_length: str | None = None) -> None:
        self.payload = payload
        self.headers = {}
        if content_length is not None:
            self.headers["Content-Length"] = content_length

    def __enter__(self):
        return self

    def __exit__(self, *_args) -> None:
        return None

    def read(self, _size: int) -> bytes:
        payload, self.payload = self.payload, b""
        return payload


def test_download_rejects_unexpected_content_length(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        evidence,
        "urlopen",
        lambda *_args, **_kwargs: _FakeResponse(b"data", "4"),
    )
    target = tmp_path / "archive.bin"

    with pytest.raises(RuntimeError, match="Content-Length mismatch"):
        evidence._download(
            "https://example.invalid/archive",
            target,
            expected_size_bytes=5,
        )

    assert not target.exists()


def test_download_rejects_stream_larger_than_expected_size(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        evidence,
        "urlopen",
        lambda *_args, **_kwargs: _FakeResponse(b"12345"),
    )
    target = tmp_path / "archive.bin"

    with pytest.raises(RuntimeError, match="exceeds the 4-byte size limit"):
        evidence._download(
            "https://example.invalid/archive",
            target,
            expected_size_bytes=4,
        )

    assert target.read_bytes() == b""


def test_download_rejects_stream_shorter_than_expected_size(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        evidence,
        "urlopen",
        lambda *_args, **_kwargs: _FakeResponse(b"123"),
    )
    target = tmp_path / "archive.bin"

    with pytest.raises(RuntimeError, match="size mismatch: expected 4, got 3"):
        evidence._download(
            "https://example.invalid/archive",
            target,
            expected_size_bytes=4,
        )

    assert target.read_bytes() == b"123"

def test_published_archive_sources_have_exact_size_and_checksum_pins() -> None:
    assert (
        evidence.SOURCES["alerce_reference_frozen_20200609"]["expected_size_bytes"]
        == 1121636335
    )
    assert (
        evidence.SOURCES["ztf_periodic_730k_published"]["expected_size_bytes"]
        == 186371469
    )
    assert (
        evidence.SOURCES["ztf_cpvs_parent_table2_20200609"]["expected_size_bytes"]
        == 63989551
    )
    assert evidence.SOURCES["ztf_cpvs_parent_table2_20200609"]["md5"] == (
        "24dd4cf138a2687901d64b2d029cc624"
    )

