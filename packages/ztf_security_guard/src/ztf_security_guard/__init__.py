"""Fail-closed runtime controls for the ZTF patched scientific dependencies.

This package is defense in depth. It does not replace native security fixes in
Pillow or LightGBM.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import os
import stat
import warnings
from pathlib import Path
from typing import Final

__version__ = "0.1.0"

EXPECTED_DISTRIBUTIONS: Final[dict[str, str]] = {
    "Pillow": "13.0.0.post1+ztf.1",
    "lightgbm": "4.7.0.post1+ztf.1",
    "ztf-security-guard": "0.1.0",
}


class SecurityPolicyError(RuntimeError):
    """Raised when the installed runtime does not meet the security policy."""


def verify_runtime_dependencies() -> dict[str, str]:
    """Require the exact downstream builds used by the Preview 6 lockfiles."""
    installed: dict[str, str] = {}
    for distribution, expected in EXPECTED_DISTRIBUTIONS.items():
        try:
            actual = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError as exc:
            raise SecurityPolicyError(
                f"Required security distribution is missing: {distribution}"
            ) from exc
        if actual != expected:
            raise SecurityPolicyError(
                f"Unapproved {distribution} build: expected {expected}, found {actual}"
            )
        installed[distribution] = actual
    return installed


def _open_bounded_regular_file(
    path: str | os.PathLike[str],
    *,
    max_bytes: int,
):
    """Open one regular file without following symlinks where the OS supports it."""
    file_path = Path(path)
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(file_path, flags)
    except OSError as exc:
        raise SecurityPolicyError(f"Cannot safely open file: {file_path}") from exc
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise SecurityPolicyError("Path must refer to a regular file")
        if metadata.st_size <= 0 or metadata.st_size > max_bytes:
            raise SecurityPolicyError(f"File size must be between 1 and {max_bytes} bytes")
        return os.fdopen(descriptor, "rb")
    except Exception:
        os.close(descriptor)
        raise


def load_verified_lightgbm_model(
    model_path: str | os.PathLike[str],
    *,
    expected_sha256: str,
    max_bytes: int = 256 * 1024 * 1024,
):
    """Load a model after checking its complete bytes against an approved hash.

    The verified immutable bytes are passed to LightGBM. This avoids a
    hash-then-reopen time-of-check/time-of-use gap.
    """
    verify_runtime_dependencies()
    if len(expected_sha256) != 64 or any(
        char not in "0123456789abcdefABCDEF" for char in expected_sha256
    ):
        raise SecurityPolicyError("expected_sha256 must be a 64-character hex digest")
    if max_bytes <= 0:
        raise ValueError("max_bytes must be positive")
    try:
        with _open_bounded_regular_file(model_path, max_bytes=max_bytes) as stream:
            content = stream.read(max_bytes + 1)
    except SecurityPolicyError:
        raise
    except OSError as exc:
        raise SecurityPolicyError("Cannot read the approved model file") from exc
    if not content or len(content) > max_bytes:
        raise SecurityPolicyError("Model exceeds the configured byte limit")
    if hashlib.sha256(content).hexdigest().lower() != expected_sha256.lower():
        raise SecurityPolicyError("Model SHA-256 does not match the approved manifest")
    try:
        import lightgbm as lgb
        return lgb.Booster(model_str=content.decode("utf-8", errors="strict"))
    except Exception as exc:
        raise SecurityPolicyError("The approved LightGBM model failed validation or loading") from exc


def open_verified_image(
    image_path: str | os.PathLike[str],
    *,
    max_bytes: int = 50 * 1024 * 1024,
    max_pixels: int = 40_000_000,
    allowed_formats: tuple[str, ...] = ("JPEG", "PNG", "TIFF", "WEBP"),
):
    """Open a bounded image and treat Pillow decompression warnings as errors."""
    verify_runtime_dependencies()
    if max_bytes <= 0 or max_pixels <= 0:
        raise ValueError("Image size limits must be positive")
    try:
        from PIL import Image
        with _open_bounded_regular_file(image_path, max_bytes=max_bytes) as stream:
            Image.MAX_IMAGE_PIXELS = max_pixels
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(stream) as image:
                    if image.format not in allowed_formats:
                        raise SecurityPolicyError(f"Unsupported image format: {image.format}")
                    width, height = image.size
                    if width <= 0 or height <= 0 or width * height > max_pixels:
                        raise SecurityPolicyError("Image dimensions exceed the configured pixel limit")
                    image.load()
                    return image.copy()
    except SecurityPolicyError:
        raise
    except Exception as exc:
        raise SecurityPolicyError("Image failed the safe decode checks") from exc


__all__ = [
    "EXPECTED_DISTRIBUTIONS",
    "SecurityPolicyError",
    "load_verified_lightgbm_model",
    "open_verified_image",
    "verify_runtime_dependencies",
]
