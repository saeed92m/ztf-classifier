from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.error import URLError

import pytest

import scripts.acquire_vizier_table4 as acquisition


def _record(
    ztf: str,
    internal_id: str,
    class_name: str,
    ra: str = "123.45678",
    dec: str = "-12.34567",
    score: str = "0.123",
) -> bytes:
    record = bytearray(b" " * acquisition.RECORD_LENGTH_BYTES)
    record[0:22] = ztf.ljust(22).encode("ascii")
    record[23:29] = internal_id.rjust(6).encode("ascii")
    record[30:35] = class_name.ljust(5).encode("ascii")
    record[36:45] = ra.rjust(9).encode("ascii")
    record[46:55] = dec.rjust(9).encode("ascii")
    record[56:63] = score.rjust(7).encode("ascii")
    return bytes(record)


class _FakeResponse:
    def __init__(self, payload: bytes, headers: dict[str, str] | None = None) -> None:
        self.payload = payload
        self.headers = headers or {}

    def __enter__(self):
        return self

    def __exit__(self, *_args) -> None:
        return None

    def read(self, _size: int) -> bytes:
        payload, self.payload = self.payload, b""
        return payload


def test_validate_table_checks_fixed_width_rows(tmp_path: Path) -> None:
    table = tmp_path / "table4.dat"
    table.write_bytes(
        _record("ZTF1", "1", "RRab") + b"\n" + _record("ZTF2", "2", "EA") + b"\n"
    )

    result = acquisition.validate_table(table, expected_rows=2)

    assert result["row_count"] == 2
    assert result["unique_ztf_identifiers"] == 2
    assert result["unique_internal_ids"] == 2
    assert result["class_counts"] == {"EA": 1, "RRab": 1}


def test_validate_table_rejects_duplicate_ztf_names(tmp_path: Path) -> None:
    table = tmp_path / "table4.dat"
    table.write_bytes(
        _record("ZTF1", "1", "RRab") + b"\n" + _record("ZTF1", "2", "EA") + b"\n"
    )

    with pytest.raises(ValueError, match="duplicate ZTF identifiers"):
        acquisition.validate_table(table, expected_rows=2)


def test_validate_table_rejects_non_finite_values(tmp_path: Path) -> None:
    table = tmp_path / "table4.dat"
    table.write_bytes(_record("ZTF1", "1", "RRab", score="nan") + b"\n")

    with pytest.raises(ValueError, match="non-finite score"):
        acquisition.validate_table(table, expected_rows=1)


def test_acquire_uses_mirror_after_primary_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    payload = _record("ZTF1", "1", "RRab") + b"\n"
    monkeypatch.setattr(acquisition, "EXPECTED_ROWS", 1)
    monkeypatch.setattr(
        acquisition,
        "urlopen",
        lambda request, timeout: (
            (_ for _ in ()).throw(URLError("primary unavailable"))
            if request.full_url == acquisition.SOURCE_URLS[0]
            else _FakeResponse(payload, {"Content-Length": str(len(payload))})
        ),
    )

    manifest = acquisition.acquire(tmp_path)

    assert manifest["source_url"] == acquisition.SOURCE_URLS[1]
    assert manifest["validation"]["row_count"] == 1
    assert manifest["validation"]["sha256"] == hashlib.sha256(payload).hexdigest()
    assert (tmp_path / "table4_evidence.json").is_file()


def test_acquire_removes_stale_file_when_both_endpoints_fail(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stale = tmp_path / "table4.dat"
    stale.write_text("stale", encoding="utf-8")
    monkeypatch.setattr(
        acquisition,
        "urlopen",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(URLError("offline")),
    )

    with pytest.raises(RuntimeError, match="failed after two endpoints"):
        acquisition.acquire(tmp_path)

    assert not stale.exists()
