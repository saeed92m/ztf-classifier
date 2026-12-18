from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from scripts.inspect_cpvs_archive_members import inspect_cpvs_archives


def _write_zip(path: Path, members: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, payload in members.items():
            archive.writestr(name, payload)


def test_inspect_cpvs_archives_reports_headers_without_extracting(
    tmp_path: Path,
) -> None:
    parent = tmp_path / "Table2.txt.zip"
    published = tmp_path / "Zenodo.zip"
    _write_zip(
        parent,
        {"Table2.txt": b"SourceID\tZTFName\tRA\tDec\n123\tZTF1\t1.0\t2.0\n"},
    )
    _write_zip(
        published,
        {"published_members.csv": b"SourceID,Class\n123,RRab\n"},
    )

    report = inspect_cpvs_archives(parent, published)

    assert report["parent_table2"]["member_count"] == 1
    assert report["published_membership"]["member_count"] == 1
    parent_sample = report["parent_table2"]["members"][0]["text_sample"]
    assert parent_sample["header_columns_candidate"] == [
        "SourceID",
        "ZTFName",
        "RA",
        "Dec",
    ]
    assert report["limits"]["raw_archives_retained_in_artifact"] is False
    assert report["parent_table2"]["archive_sha256"]
    assert report["published_membership"]["archive_sha256"]


def test_inspect_cpvs_archives_rejects_missing_parent_table2(
    tmp_path: Path,
) -> None:
    parent = tmp_path / "parent.zip"
    published = tmp_path / "published.zip"
    _write_zip(parent, {"other.txt": b"not the parent table\n"})
    _write_zip(published, {"members.csv": b"SourceID,Class\n1,RRab\n"})

    with pytest.raises(RuntimeError, match="does not contain the expected Table2.txt"):
        inspect_cpvs_archives(parent, published)


def test_inspect_cpvs_archives_rejects_no_text_members(
    tmp_path: Path,
) -> None:
    parent = tmp_path / "parent.zip"
    published = tmp_path / "published.zip"
    _write_zip(parent, {"Table2.txt": b"SourceID\n1\n"})
    _write_zip(published, {"payload.bin": b"binary"})

    with pytest.raises(RuntimeError, match="no inspectable text members"):
        inspect_cpvs_archives(parent, published)


def test_inspect_cpvs_archives_enforces_member_count_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import scripts.inspect_cpvs_archive_members as inspector

    parent = tmp_path / "parent.zip"
    published = tmp_path / "published.zip"
    _write_zip(
        parent,
        {"Table2.txt": b"SourceID\n1\n", **{f"extra-{i}.txt": b"x\n" for i in range(3)}},
    )
    _write_zip(published, {"members.csv": b"SourceID,Class\n1,RRab\n"})
    monkeypatch.setattr(inspector, "MAX_MEMBERS", 2)

    with pytest.raises(RuntimeError, match="member"):
        inspect_cpvs_archives(parent, published)
