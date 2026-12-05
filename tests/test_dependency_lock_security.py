from __future__ import annotations

from pathlib import Path

import re

from packaging.version import Version


ROOT = Path(__file__).resolve().parents[1]


def test_locked_filelock_version_includes_security_fixes() -> None:
    lock_text = (ROOT / "requirements.lock").read_text(encoding="utf-8")
    matches = re.findall(r"^filelock==([^\s]+)$", lock_text, flags=re.MULTILINE)

    assert len(matches) == 1
    assert Version(matches[0]) >= Version("4.3.0")
