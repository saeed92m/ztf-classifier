"""Deterministic SHA-256 helpers used by ZTF Classifier."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any


def sha256_file(path: Path, *, chunk_size: int = 1024 * 1024) -> str:
    """Return the SHA-256 digest of path."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"File does not exist: {path}")
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_json_payload(
    payload: Mapping[str, Any],
    *,
    exclude_top_level_keys: Iterable[str] = (),
) -> str:
    """Hash canonical JSON while excluding named volatile top-level fields.

    The input mapping is not mutated. Non-string keys and non-finite JSON
    numbers are rejected so the digest has one explicit serialization.
    """
    if not isinstance(payload, Mapping):
        raise TypeError("payload must be a mapping")
    if any(not isinstance(key, str) for key in payload):
        raise TypeError("payload keys must be strings")

    excluded = frozenset(exclude_top_level_keys)
    if any(not isinstance(key, str) for key in excluded):
        raise TypeError("excluded keys must be strings")

    canonical_payload = {
        key: value for key, value in payload.items() if key not in excluded
    }
    encoded = json.dumps(
        canonical_payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


__all__ = ["sha256_file", "sha256_json_payload"]
