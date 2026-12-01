#!/usr/bin/env python3
"""Build the exact-commit Preview 6 runtime evidence manifest."""

from pathlib import Path
import sys

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from ztf_classifier.validation.preview6_release_evidence import main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
