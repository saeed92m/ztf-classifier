from __future__ import annotations

import hashlib
import io
import json
import tarfile
import zipfile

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
            "required_members": set(),
        },
    )
    target = tmp_path / "sample.zip"
    target.write_bytes(b"stale-corrupt-cache")
    downloads = iter((b"first-transfer-corrupt", payload))
    attempts = []

    def fake_download(url, path):
        attempts.append(url)
        path.write_bytes(next(downloads))

    monkeypatch.setattr(evidence, "_download", fake_download)

    manifest_path = evidence.acquire("test_reference", tmp_path, repo_root=tmp_path)

    assert len(attempts) == 2
    assert target.read_bytes() == payload
    assert manifest_path.exists()
    assert zipfile.is_zipfile(target)


def _valid_tar(members: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, text in members.items():
            payload = text.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(payload)
            archive.addfile(info, io.BytesIO(payload))
    return buffer.getvalue()


def test_frozen_reference_manifest_summarizes_member_schema_labels_and_id_overlap(
    tmp_path, monkeypatch
):
    members = {
        "labeled.csv": "oid,classALeRCE\nZTF1,RRL\nZTF2,CEP\nZTF2,CEP\n",
        "features.csv": "oid,feature\nZTF1,1\nZTF2,2\nZTF3,3\n",
        "unlabeled.csv": "oid,predicted_class\nZTF3,Other\n",
    }
    payload = _valid_tar(members)
    monkeypatch.setitem(
        evidence.SOURCES,
        "test_reference",
        {
            "url": "https://example.invalid/reference.tar.gz",
            "filename": "reference.tar.gz",
            "md5": hashlib.md5(payload).hexdigest(),
            "archive_type": "tar.gz",
            "required_members": set(members),
        },
    )

    def fake_download(_url, path):
        path.write_bytes(payload)

    monkeypatch.setattr(evidence, "_download", fake_download)
    manifest_path = evidence.acquire("test_reference", tmp_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    labeled = manifest["member_summaries"]["labeled.csv"]
    assert labeled["row_count"] == 3
    assert labeled["id_column"] == "oid"
    assert labeled["unique_id_count"] == 2
    assert labeled["duplicate_id_count"] == 1
    assert labeled["missing_id_count"] == 0
    assert labeled["label_column"] == "classALeRCE"
    assert labeled["label_semantics"] == "ALeRCE_reference_label"
    assert labeled["label_counts"] == {"CEP": 2, "RRL": 1}
    assert labeled["label_conflict_count"] == 0
    assert len(labeled["member_sha256"]) == 64
    assert manifest["member_summaries"]["unlabeled.csv"]["label_semantics"] == "ALeRCE_classifier_prediction"
    assert manifest["id_overlaps"]["features.csv::labeled.csv"] == 2
    assert manifest["id_overlaps"]["labeled.csv::unlabeled.csv"] == 0
    assert "not independent" in manifest["scientific_interpretation"]
