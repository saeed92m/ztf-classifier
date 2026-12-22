from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_FIX_COMMIT = "f1d7ae17507a9131ee5f7599dd045a6ef4d40e08"
UPSTREAM_FIX_URL = (
    "git+https://github.com/python-pillow/Pillow.git@" + UPSTREAM_FIX_COMMIT
)


def test_pillow_is_pinned_to_the_reviewed_upstream_fix() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "project"
    ]
    requirements = [item.lower() for item in project["dependencies"]]
    assert any(
        item.startswith("pillow @ ") and UPSTREAM_FIX_URL in item
        for item in requirements
    )

    lock_files = sorted(ROOT.rglob("*.lock"))
    assert lock_files
    for lock_path in lock_files:
        text = lock_path.read_text(encoding="utf-8").lower()
        pillow_lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip().lower().startswith("pillow ")
        ]
        if not pillow_lines:
            continue
        assert pillow_lines == [f"pillow @ {UPSTREAM_FIX_URL}"], (
            f"Unexpected Pillow lock entry in {lock_path.relative_to(ROOT)}: "
            f"{pillow_lines}"
        )


def test_int32_min_division_and_modulo_do_not_crash() -> None:
    # Run in a child process. The vulnerable implementation can terminate
    # the process with a hardware divide exception.
    code = """
from PIL import Image, ImageMath, __version__
assert __version__ == "13.1.0.dev0"
m = Image.new("I", (1, 1), -(2**31))
n = Image.new("I", (1, 1), -1)
divided = ImageMath.lambda_eval(lambda args: args["m"] / args["n"], m=m, n=n)
modulo = ImageMath.lambda_eval(lambda args: args["m"] % args["n"], m=m, n=n)
assert divided.getpixel((0, 0)) == -(2**31)
assert modulo.getpixel((0, 0)) == 0
"""
    result = subprocess.run(
        [sys.executable, "-c", code],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, (
        f"Pillow ImageMath security regression failed. "
        f"returncode={result.returncode}; stdout={result.stdout}; "
        f"stderr={result.stderr}"
    )
