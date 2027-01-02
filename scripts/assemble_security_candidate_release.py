from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from typing import Any


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _normalized_wheel_payload_sha256(path: Path) -> str:
    """Hash wheel members except RECORD after text newline normalization."""
    digest = hashlib.sha256()
    with zipfile.ZipFile(path) as wheel:
        names = sorted(wheel.namelist())
        if len(names) != len(set(names)):
            raise SystemExit(f"Duplicate members in wheel: {path.name}")
        payload_names = [
            name for name in names if not name.endswith(".dist-info/RECORD")
        ]
        if not payload_names:
            raise SystemExit(f"Wheel has no payload members: {path.name}")
        for name in payload_names:
            payload = wheel.read(name)
            if (
                name.endswith((".py", ".txt", ".md", ".toml", ".cfg", ".ini", ".json"))
                or ".dist-info/" in name
            ):
                payload = payload.replace(b"\r\n", b"\n")
            digest.update(name.encode("utf-8"))
            digest.update(b"\0")
            digest.update(payload)
            digest.update(b"\0")
    return digest.hexdigest()


def assemble_release_assets(candidate_root: Path, output_dir: Path) -> dict[str, Any]:
    candidate_root = candidate_root.resolve()
    output_dir = output_dir.resolve()
    manifests = sorted(candidate_root.glob("*/dist/security-build-manifest.json"))
    if len(manifests) != 2:
        raise SystemExit(
            f"Expected 2 platform manifests; found {len(manifests)}"
        )
    if output_dir.exists():
        raise SystemExit(f"Output directory already exists: {output_dir}")

    records: dict[str, dict[str, Any]] = {}
    manifest_platforms: set[str] = set()
    sbom_sources: list[tuple[Path, dict[str, Any]]] = []

    for manifest_path in manifests:
        dist_root = manifest_path.parent.resolve()
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        platform = manifest.get("platform")
        python_version = manifest.get("python")
        items = manifest.get("wheels")
        if not isinstance(platform, str) or not platform:
            raise SystemExit(f"Missing platform in manifest: {manifest_path}")
        if not isinstance(python_version, str) or not python_version:
            raise SystemExit(f"Missing Python version in manifest: {manifest_path}")
        if not isinstance(items, list) or len(items) != 3:
            raise SystemExit(
                f"Expected 3 wheel records in {manifest_path}; "
                f"found {len(items) if isinstance(items, list) else 'invalid'}"
            )
        if platform in manifest_platforms:
            raise SystemExit(f"Duplicate platform manifest: {platform}")
        manifest_platforms.add(platform)

        sbom = manifest.get("sbom")
        if not isinstance(sbom, dict):
            raise SystemExit(f"Missing CycloneDX SBOM record in {manifest_path}")
        sbom_filename = sbom.get("filename")
        sbom_hash = sbom.get("sha256")
        sbom_size = sbom.get("size_bytes")
        if (
            not isinstance(sbom_filename, str)
            or not sbom_filename.endswith(".cdx.json")
            or Path(sbom_filename).name != sbom_filename
        ):
            raise SystemExit(f"Invalid SBOM filename in {manifest_path}")
        if (
            not isinstance(sbom_hash, str)
            or len(sbom_hash) != 64
            or any(char not in "0123456789abcdef" for char in sbom_hash)
            or not isinstance(sbom_size, int)
            or sbom_size <= 0
        ):
            raise SystemExit(f"Invalid SBOM hash or size in {manifest_path}")
        sbom_path = (dist_root / sbom_filename).resolve()
        if sbom_path.parent != dist_root or not sbom_path.is_file():
            raise SystemExit(f"SBOM is missing or escaped the build directory: {sbom_filename}")
        if _sha256(sbom_path) != sbom_hash or sbom_path.stat().st_size != sbom_size:
            raise SystemExit(f"SBOM evidence mismatch: {sbom_filename}")
        sbom_record = {
            "filename": sbom_filename,
            "sha256": sbom_hash,
            "size_bytes": sbom_size,
            "platform": platform,
        }
        sbom_sources.append((sbom_path, sbom_record))

        filenames: set[str] = set()
        for item in items:
            if not isinstance(item, dict):
                raise SystemExit(f"Invalid wheel record in {manifest_path}")
            filename = item.get("filename")
            expected_hash = item.get("sha256")
            expected_size = item.get("size_bytes")
            if (
                not isinstance(filename, str)
                or not filename.endswith(".whl")
                or Path(filename).name != filename
            ):
                raise SystemExit(f"Invalid wheel filename in {manifest_path}")
            if filename in filenames:
                raise SystemExit(f"Duplicate wheel record in {manifest_path}: {filename}")
            filenames.add(filename)
            if (
                not isinstance(expected_hash, str)
                or len(expected_hash) != 64
                or any(char not in "0123456789abcdef" for char in expected_hash)
                or not isinstance(expected_size, int)
                or expected_size <= 0
            ):
                raise SystemExit(f"Invalid hash or size for {filename}")

            matches = sorted(dist_root.rglob(filename))
            if len(matches) != 1:
                raise SystemExit(
                    f"Expected exactly one artifact file for {filename}; "
                    f"found {len(matches)}"
                )
            wheel_path = matches[0].resolve()
            if dist_root not in wheel_path.parents:
                raise SystemExit(f"Wheel escaped artifact directory: {filename}")
            actual_hash = _sha256(wheel_path)
            actual_size = wheel_path.stat().st_size
            if actual_hash != expected_hash or actual_size != expected_size:
                raise SystemExit(f"Wheel evidence mismatch: {wheel_path}")

            build_record = {
                "platform": platform,
                "python": python_version,
                "sha256": actual_hash,
                "size_bytes": actual_size,
            }
            existing = records.get(filename)
            if existing is None:
                records[filename] = {
                    "filename": filename,
                    "sha256": actual_hash,
                    "size_bytes": actual_size,
                    "builds": [build_record],
                }
                continue

            if not filename.endswith("-none-any.whl"):
                raise SystemExit(
                    f"Duplicate non-universal wheel filename across platforms: {filename}"
                )
            normalized_hash = _normalized_wheel_payload_sha256(wheel_path)
            if existing["normalized_payload_sha256"] != normalized_hash:
                raise SystemExit(
                    f"Universal wheel payload differs across platforms: {filename}"
                )
            existing["builds"].append(build_record)

        # The universal wheel is compared only if the other platform also built it.
        for filename in filenames:
            record = records[filename]
            if filename.endswith("-none-any.whl"):
                wheel_path = next(dist_root.rglob(filename))
                record.setdefault(
                    "normalized_payload_sha256",
                    _normalized_wheel_payload_sha256(wheel_path),
                )

    if len(manifest_platforms) != 2:
        raise SystemExit("Expected distinct Linux and Windows build manifests")
    if len(records) != 5:
        raise SystemExit(
            f"Expected 5 unique release wheels after universal-wheel deduplication; "
            f"found {len(records)}"
        )
    shared_universal = [
        record
        for record in records.values()
        if record["filename"].endswith("-none-any.whl")
    ]
    if len(shared_universal) != 1 or len(shared_universal[0]["builds"]) != 2:
        raise SystemExit(
            "Expected exactly one platform-independent wheel built and verified "
            "on both platforms"
        )

    output_dir.mkdir(parents=True)
    for filename, record in records.items():
        # The first sorted manifest is the deterministic canonical asset source.
        source_manifest = next(
            manifest_path
            for manifest_path in manifests
            if any(
                item.get("filename") == filename
                for item in json.loads(
                    manifest_path.read_text(encoding="utf-8")
                ).get("wheels", [])
            )
        )
        source = next(source_manifest.parent.rglob(filename))
        shutil.copy2(source, output_dir / filename)
        copied = output_dir / filename
        if _sha256(copied) != record["sha256"]:
            raise SystemExit(f"Copied release asset hash mismatch: {filename}")

    for source, record in sbom_sources:
        destination = output_dir / record["filename"]
        if destination.exists():
            raise SystemExit(f"Duplicate SBOM release filename: {record['filename']}")
        shutil.copy2(source, destination)
        if _sha256(destination) != record["sha256"]:
            raise SystemExit(f"Copied SBOM hash mismatch: {record['filename']}")

    release_manifest = {
        "schema_version": "1.1",
        "purpose": "ZTF security dependency candidate release",
        "platform_manifests": sorted(manifest_platforms),
        "wheels": sorted(records.values(), key=lambda record: record["filename"]),
        "sboms": sorted(
            [record for _, record in sbom_sources],
            key=lambda record: record["filename"],
        ),
    }
    (output_dir / "security-build-manifest.json").write_text(
        json.dumps(release_manifest, indent=2) + "\n", encoding="utf-8"
    )
    sum_records = [
        *records.values(),
        *(record for _, record in sbom_sources),
    ]
    sums = [
        f"{record['sha256']}  {record['filename']}"
        for record in sorted(sum_records, key=lambda record: record["filename"])
    ]
    (output_dir / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    return release_manifest


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Assemble and verify Linux/Windows security candidate wheels."
    )
    parser.add_argument("candidate_root", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    result = assemble_release_assets(args.candidate_root, args.output_dir)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
