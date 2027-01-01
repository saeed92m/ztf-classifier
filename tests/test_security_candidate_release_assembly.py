from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import pytest

from scripts.assemble_security_candidate_release import assemble_release_assets


def _wheel(path: Path, source: bytes) -> dict[str, object]:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("package/__init__.py", source)
        archive.writestr(
            "package-1.0.dist-info/METADATA",
            b"Metadata-Version: 2.4\nName: package\nVersion: 1.0\n",
        )
        archive.writestr("package-1.0.dist-info/RECORD", b"")
    payload = path.read_bytes()
    return {
        "filename": path.name,
        "sha256": hashlib.sha256(payload).hexdigest(),
        "size_bytes": len(payload),
    }


def _candidate_artifacts(root: Path, *, divergent_guard: bool = False) -> None:
    platforms = (
        (
            "ubuntu",
            "Linux-x86_64",
            "3.11.18",
            "manylinux_x86_64",
            b"guard source\n",
        ),
        (
            "windows",
            "Windows-AMD64",
            "3.11.9",
            "win_amd64",
            b"guard source\r\n",
        ),
    )
    for label, platform, python_version, tag, guard_source in platforms:
        if label == "windows" and divergent_guard:
            guard_source = b"different guard source\r\n"
        dist = root / f"ztf-security-candidates-{label}" / "dist"
        wheels = [
            _wheel(
                dist / "pillow" / f"pillow-13.0.0-cp311-cp311-{tag}.whl",
                b"pillow candidate\n",
            ),
            _wheel(
                dist / "lightgbm" / f"lightgbm-4.7.0-py3-none-{tag}.whl",
                b"lightgbm candidate\n",
            ),
            _wheel(
                dist / "guard" / "ztf_security_guard-0.1.0-py3-none-any.whl",
                guard_source,
            ),
        ]
        sbom_path = dist / f"security-candidate-sbom-{label}.cdx.json"
        sbom_payload = json.dumps(
            {
                "bomFormat": "CycloneDX",
                "specVersion": "1.6",
                "components": [
                    {"name": "pillow", "version": "13.0.0.post1+ztf.1"},
                    {"name": "lightgbm", "version": "4.7.0.post1+ztf.1"},
                    {"name": "ztf-security-guard", "version": "0.1.0"},
                ],
            }
        ).encode("utf-8")
        sbom_path.write_bytes(sbom_payload)
        manifest = {
            "platform": platform,
            "python": python_version,
            "sbom": {
                "filename": sbom_path.name,
                "sha256": hashlib.sha256(sbom_payload).hexdigest(),
                "size_bytes": len(sbom_payload),
            },
            "wheels": wheels,
        }
        (dist / "security-build-manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )


def test_assembles_nested_wheels_and_deduplicates_equivalent_universal_wheel(
    tmp_path: Path,
) -> None:
    candidate_root = tmp_path / "candidates"
    output_dir = tmp_path / "release-assets"
    _candidate_artifacts(candidate_root)

    result = assemble_release_assets(candidate_root, output_dir)

    assert len(result["wheels"]) == 5
    assert len(result["sboms"]) == 2
    guard = next(
        item
        for item in result["wheels"]
        if item["filename"].startswith("ztf_security_guard-")
    )
    assert len(guard["builds"]) == 2
    assert guard["builds"][0]["sha256"] != guard["builds"][1]["sha256"]
    assert guard["normalized_payload_sha256"]
    assert len(list(output_dir.glob("*.whl"))) == 5
    assert len(list(output_dir.glob("*.cdx.json"))) == 2
    assert len((output_dir / "SHA256SUMS").read_text().splitlines()) == 7


def test_rejects_universal_wheels_with_different_payloads(tmp_path: Path) -> None:
    candidate_root = tmp_path / "candidates"
    _candidate_artifacts(candidate_root, divergent_guard=True)

    with pytest.raises(SystemExit, match="payload differs"):
        assemble_release_assets(candidate_root, tmp_path / "release-assets")


def test_rejects_modified_wheel_after_manifest_creation(tmp_path: Path) -> None:
    candidate_root = tmp_path / "candidates"
    _candidate_artifacts(candidate_root)
    wheel = next(candidate_root.rglob("pillow-13.0.0-cp311-cp311-manylinux_x86_64.whl"))
    wheel.write_bytes(b"tampered")

    with pytest.raises(SystemExit, match="evidence mismatch"):
        assemble_release_assets(candidate_root, tmp_path / "release-assets")



def test_rejects_modified_sbom_after_manifest_creation(tmp_path: Path) -> None:
    candidate_root = tmp_path / "candidates"
    _candidate_artifacts(candidate_root)
    sbom = next(candidate_root.rglob("security-candidate-sbom-ubuntu.cdx.json"))
    sbom.write_bytes(b"tampered")

    with pytest.raises(SystemExit, match="SBOM evidence mismatch"):
        assemble_release_assets(candidate_root, tmp_path / "release-assets")


def test_rejects_missing_platform_manifest(tmp_path: Path) -> None:
    candidate_root = tmp_path / "candidates"
    _candidate_artifacts(candidate_root)
    manifest = next(candidate_root.glob("*/dist/security-build-manifest.json"))
    manifest.unlink()

    with pytest.raises(SystemExit, match="Expected 2 platform manifests"):
        assemble_release_assets(candidate_root, tmp_path / "release-assets")
