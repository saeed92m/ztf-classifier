#!/usr/bin/env python3
"""Apply the narrowly scoped Pillow 13.0.0 backport for CVE-2026-137940.

The patch is the exact two-operator fix and regression test from upstream
commit f1d7ae17507a9131ee5f7599dd045a6ef4d40e08, applied to the 13.0.0 tag.
The downstream PEP 440 version is 13.0.0.post1+ztf.1. This is not an upstream
Pillow release and must not be represented as one.
"""
from __future__ import annotations

import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "pillow")
version_file = root / "src/PIL/_version.py"
math_file = root / "src/_imagingmath.c"
test_file = root / "Tests/test_imagemath_lambda_eval.py"

def replace_once(path: Path, old: str, new: str) -> None:
    content = path.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise SystemExit(f"Refusing patch: expected one exact match in {path}, found {count}")
    path.write_text(content.replace(old, new, 1), encoding="utf-8")

replace_once(
    version_file,
    '__version__ = "13.0.0"',
    '__version__ = "13.0.0.post1+ztf.1"',
)

replace_once(
    math_file,
    '#define DIV_I(type, v1, v2) ((v2) != 0) ? (v1) / (v2) : 0',
    '#define DIV_I(type, v1, v2) \\\n    ((v2) == 0) ? 0 : ((v2) == -1 && (v1) == INT32_MIN) ? INT32_MIN : (v1) / (v2)',
)
replace_once(
    math_file,
    '#define MOD_I(type, v1, v2) ((v2) != 0) ? (v1) % (v2) : 0',
    '#define MOD_I(type, v1, v2) ((v2) == 0 || (v2) == -1) ? 0 : (v1) % (v2)',
)

test = '''def test_binary_int32_min() -> None:
    # INT32_MIN / -1 does not fit in 32 bits
    M = Image.new("I", (1, 1), -(2**31))
    N = Image.new("I", (1, 1), -1)
    assert (
        pixel(ImageMath.lambda_eval(lambda args: args["M"] / args["N"], M=M, N=N))
        == "I -2147483648"
    )
    assert (
        pixel(ImageMath.lambda_eval(lambda args: args["M"] % args["N"], M=M, N=N))
        == "I 0"
    )


'''
replace_once(test_file, "def test_bitwise_invert() -> None:", test + "def test_bitwise_invert() -> None:")

version = version_file.read_text(encoding="utf-8")
math = math_file.read_text(encoding="utf-8")
tests = test_file.read_text(encoding="utf-8")
assert '__version__ = "13.0.0.post1+ztf.1"' in version
assert "((v2) == -1 && (v1) == INT32_MIN)" in math
assert "((v2) == 0 || (v2) == -1)" in math
assert tests.count("def test_binary_int32_min()") == 1
print("Applied Pillow 13.0.0.post1+ztf.1 backport")
print("Upstream fix: f1d7ae17507a9131ee5f7599dd045a6ef4d40e08")
print("Modified source files: src/PIL/_version.py, src/_imagingmath.c, Tests/test_imagemath_lambda_eval.py")
