#!/usr/bin/env python3
"""Verify patched scientific wheels, runtime guards, and vulnerability status."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import platform
import random
import re
import subprocess
import sys
import urllib.request

import numpy as np
from PIL import Image
import lightgbm as lgb

from ztf_security_guard import (
    SecurityPolicyError,
    load_verified_lightgbm_model,
    open_verified_image,
    verify_runtime_dependencies,
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


installed = verify_runtime_dependencies()
print("Verified downstream distributions:", json.dumps(installed, sort_keys=True))
require(installed["Pillow"] == "13.0.0.post1+ztf.1", "Unexpected Pillow build")
require(installed["lightgbm"] == "4.7.0.post1+ztf.1", "Unexpected LightGBM build")

# Pillow: verify normal decoding and a rejected image that exceeds the pixel cap.
tmp = pathlib.Path("security-test-artifacts")
tmp.mkdir(exist_ok=True)
image_path = tmp / "small.png"
Image.new("RGB", (16, 16), (12, 34, 56)).save(image_path)
safe_image = open_verified_image(image_path, max_pixels=1024)
require(safe_image.size == (16, 16), "Pillow guarded image decode returned wrong dimensions")
safe_image.close()
try:
    open_verified_image(image_path, max_pixels=100)
except SecurityPolicyError:
    pass
else:
    raise AssertionError("Pillow guard accepted an image over the configured pixel limit")

# Build valid LightGBM numerical, categorical and linear models.
rng = np.random.default_rng(20261226)
x = rng.normal(size=(240, 3))
y = 1.8 * x[:, 0] - 0.7 * x[:, 1] + 0.3 * x[:, 2]
params = {
    "objective": "regression",
    "verbosity": -1,
    "num_threads": 1,
    "seed": 20261226,
    "deterministic": True,
    "force_col_wise": True,
    "num_leaves": 7,
    "min_data_in_leaf": 3,
}
numeric = lgb.train(params, lgb.Dataset(x, label=y), num_boost_round=5)
numeric_text = numeric.model_to_string()
numeric_loaded = lgb.Booster(model_str=numeric_text)
np.testing.assert_allclose(
    numeric.predict(x),
    numeric_loaded.predict(x),
    rtol=0,
    atol=1e-12,
)
contrib = numeric_loaded.predict(x, pred_contrib=True)
require(contrib.shape == (len(x), x.shape[1] + 1), "Numerical predict_contrib shape mismatch")

# A one-feature categorical model makes the root split categorical.
category = np.tile(np.array([0, 1, 2], dtype=np.int32), 100).reshape(-1, 1)
category_target = np.choose(category[:, 0], [0.0, 5.0, -4.0]) + rng.normal(0, 0.02, len(category))
category_params = {
    **params,
    "num_leaves": 5,
    "max_cat_to_onehot": 1,
    "max_cat_threshold": 32,
    "min_data_per_group": 1,
    "cat_smooth": 0.0,
}
categorical = lgb.train(
    category_params,
    lgb.Dataset(category, label=category_target, categorical_feature=[0]),
    num_boost_round=4,
)
categorical_text = categorical.model_to_string()
require("num_cat=0" not in categorical_text, "Categorical fixture did not create a categorical split")
categorical_loaded = lgb.Booster(model_str=categorical_text)
np.testing.assert_allclose(
    categorical.predict(category),
    categorical_loaded.predict(category),
    rtol=0,
    atol=1e-12,
)
cat_contrib = categorical_loaded.predict(category, pred_contrib=True)
require(cat_contrib.shape == (len(category), 2), "Categorical predict_contrib shape mismatch")

linear_params = {**params, "linear_tree": True}
linear = lgb.train(linear_params, lgb.Dataset(x, label=y), num_boost_round=5)
linear_text = linear.model_to_string()
linear_loaded = lgb.Booster(model_str=linear_text)
np.testing.assert_allclose(
    linear.predict(x),
    linear_loaded.predict(x),
    rtol=0,
    atol=1e-12,
)
# LightGBM does not implement pred_contrib for linear trees. Treat the
# documented limitation as an expected API result; SHAP remains tested above
# for numerical trees and categorical trees.
try:
    linear_loaded.predict(x, pred_contrib=True)
except lgb.basic.LightGBMError as exc:
    require(
        "not implemented for linear trees" in str(exc).lower(),
        f"Unexpected linear-tree predict_contrib failure: {exc}",
    )
else:
    raise AssertionError(
        "Expected LightGBM to reject pred_contrib for linear trees"
    )


def replace_model_line(model_text: str, prefix: str, transform) -> str:
    lines = model_text.splitlines()
    hits = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    require(bool(hits), f"Expected at least one {prefix} line")
    for index in hits:
        lines[index] = transform(lines[index])
    return "\n".join(lines) + "\n"


def require_rejected(label: str, model_text: str, expected_message: str) -> None:
    try:
        lgb.Booster(model_str=model_text)
    except lgb.basic.LightGBMError as exc:
        if expected_message not in str(exc):
            raise AssertionError(
                f"{label} was rejected before the expected validation. "
                f"Expected diagnostic {expected_message!r}; got {exc!r}"
            ) from exc
        print(f"PASS rejected {label} at the expected validation: {exc}")
        return
    except Exception as exc:
        raise AssertionError(
            f"{label} raised an unexpected exception type: {type(exc).__name__}: {exc}"
        ) from exc
    raise AssertionError(f"Malformed model was accepted: {label}")


# Keep serialized tree_sizes valid when changing model values. LightGBM's
# parallel loader uses byte offsets from tree_sizes; changing token width without
# updating those offsets causes an earlier generic parser error and does not test
# the intended structural validation.
def without_tree_sizes(model_text: str) -> str:
    lines = [line for line in model_text.splitlines() if not line.startswith("tree_sizes=")]
    return "\n".join(lines) + "\n"


def invalid_same_width(token: str) -> str:
    # Preserve every byte offset used by the serialized tree_sizes index.
    return "".join("9" if character.isdigit() else character for character in token)


def set_all_values_out_of_range(line: str) -> str:
    key, raw_values = line.split("=", 1)
    values = raw_values.split()
    require(bool(values), f"Expected values in {key}")
    return key + "=" + " ".join(invalid_same_width(value) for value in values)


def set_nonempty_values_out_of_range(line: str) -> str:
    # Linear-tree serialization can contain empty leaf_features entries for
    # leaves that do not carry a fitted linear term. Preserve those valid empty
    # entries. More importantly, preserve every original whitespace byte:
    # tree_sizes stores serialized byte offsets, so split()/join() would shift
    # the following fields and trigger an unrelated parser error.
    key, raw_values = line.split("=", 1)
    matches = list(re.finditer(r"\S+", raw_values))
    if not matches:
        return line
    mutated = re.sub(
        r"\S+",
        lambda match: invalid_same_width(match.group(0)),
        raw_values,
    )
    require(
        len(mutated) == len(raw_values),
        "Linear leaf mutation changed serialized byte length",
    )
    original_whitespace = [match.span() for match in re.finditer(r"\s+", raw_values)]
    mutated_whitespace = [match.span() for match in re.finditer(r"\s+", mutated)]
    require(
        mutated_whitespace == original_whitespace,
        "Linear leaf mutation changed serialized whitespace offsets",
    )
    require(mutated != raw_values, "Linear leaf mutation did not change any populated index")
    return key + "=" + mutated


def set_first_value(line: str, value: str) -> str:
    key, raw_values = line.split("=", 1)
    values = raw_values.split()
    require(bool(values), f"Expected values in {key}")
    values[0] = value
    return key + "=" + " ".join(values)


def set_first_value_out_of_range(line: str) -> str:
    key, raw_values = line.split("=", 1)
    values = raw_values.split()
    require(bool(values), f"Expected values in {key}")
    values[0] = invalid_same_width(values[0])
    return key + "=" + " ".join(values)


def verify_both_model_load_paths(label: str, model_text: str, expected_message: str) -> None:
    require_rejected(f"{label} (tree_sizes/OpenMP path)", model_text, expected_message)
    require_rejected(
        f"{label} (serial path)",
        without_tree_sizes(model_text),
        expected_message,
    )


# A one-character leaf-count mutation preserves tree byte offsets and must fail
# at the declared-versus-serialized leaf-value length check.
bad_leaf_count = replace_model_line(
    numeric_text, "num_leaves=", lambda line: "num_leaves=8"
)
verify_both_model_load_paths(
    "declared leaf count mismatch", bad_leaf_count, "wrong leaf_value size"
)

# Exercise the exact memory-safety invariants from LightGBM PR #7366.
# Same-width mutations keep tree_sizes offsets valid. Negative child references
# remain negative (the SHAP leaf-index encoding); positive references remain
# positive (internal-node indices).
bad_left_child = replace_model_line(
    numeric_text, "left_child=", set_all_values_out_of_range
)
verify_both_model_load_paths(
    "out-of-range left child reference", bad_left_child, "child index out of range"
)

bad_right_child = replace_model_line(
    numeric_text, "right_child=", set_all_values_out_of_range
)
verify_both_model_load_paths(
    "out-of-range right child reference", bad_right_child, "child index out of range"
)

bad_feature = replace_model_line(
    numeric_text, "split_feature=", set_all_values_out_of_range
)
verify_both_model_load_paths(
    "out-of-range split feature", bad_feature, "split_feature out of range"
)

# The parser-size guard is tested on the parallel tree_sizes path. This mutation
# changes only the size declaration, not the serialized tree body.
bad_tree_sizes = replace_model_line(
    numeric_text,
    "tree_sizes=",
    lambda line: set_first_value(line, "18446744073709551615"),
)
require_rejected(
    "tree_sizes exceeds model byte range",
    bad_tree_sizes,
    "tree_sizes exceeds the remaining model bytes",
)

# Categorical bounds and threshold indexes must reach their dedicated checks.
bad_cat_boundaries = replace_model_line(
    categorical_text,
    "cat_boundaries=",
    set_first_value_out_of_range,
)
verify_both_model_load_paths(
    "out-of-range categorical boundary",
    bad_cat_boundaries,
    "cat_boundaries must start at zero",
)

bad_cat_threshold_index = replace_model_line(
    categorical_text,
    "threshold=",
    set_first_value_out_of_range,
)
verify_both_model_load_paths(
    "out-of-range categorical threshold index",
    bad_cat_threshold_index,
    "categorical threshold index out of range",
)

# Linear-tree feature indices are also consumed as array indices at prediction.
linear_feature_lines = [
    line for line in linear_text.splitlines()
    if line.startswith("leaf_features=") and line.partition("=")[2].split()
]
require(bool(linear_feature_lines), "Linear-tree fixture has no populated leaf_features entry")
bad_linear_features = replace_model_line(
    linear_text,
    "leaf_features=",
    set_nonempty_values_out_of_range,
)
verify_both_model_load_paths(
    "out-of-range linear leaf feature",
    bad_linear_features,
    "leaf_features out of range",
)

# Companion loader verifies exact content, does not reopen after hashing.
# Exercise both common text encodings used by Unix and Windows filesystems.
normalized_model = numeric_text.replace("\r\n", "\n").replace("\r", "\n")
model_files = []
for label, newline in (("lf", b"\n"), ("crlf", b"\r\n")):
    model_file = tmp / f"approved-model-{label}.txt"
    model_bytes = normalized_model.encode("utf-8").replace(b"\n", newline)
    model_file.write_bytes(model_bytes)
    digest = hashlib.sha256(model_bytes).hexdigest()
    verified = load_verified_lightgbm_model(model_file, expected_sha256=digest)
    np.testing.assert_allclose(
        numeric.predict(x), verified.predict(x), rtol=0, atol=1e-12
    )
    model_files.append(model_file)
    print(f"PASS verified LightGBM model with {label.upper()} line endings")
try:
    load_verified_lightgbm_model(model_files[-1], expected_sha256="0" * 64)
except SecurityPolicyError:
    pass
else:
    raise AssertionError("Companion loader accepted a model with the wrong SHA-256")

# Bounded deterministic mutation fuzzing. Each parse/predict attempt runs in a
# child process so a native abort or hang is observable and cannot hide later cases.
def run_bounded_model_fuzz(
    model_cases: tuple[tuple[str, str, tuple[str, ...]], ...],
    *,
    seed: int = 20270102,
    cases: int = 32,
) -> None:
    rng = random.Random(seed)
    child_code = r"""
import sys
import numpy as np
import lightgbm as lgb

text = open(sys.argv[1], encoding="utf-8").read()
try:
    model = lgb.Booster(model_str=text)
    if sys.argv[2] == "predict_contrib":
        sample = np.zeros((1, model.num_feature()), dtype=np.float64)
        model.predict(sample, pred_contrib=True)
except Exception as exc:
    print(type(exc).__name__, str(exc))
"""
    for index in range(cases):
        label, base_text, prefixes = rng.choice(model_cases)
        lines = base_text.splitlines(keepends=True)
        candidates = [
            line_index
            for line_index, line in enumerate(lines)
            if any(line.startswith(prefix) for prefix in prefixes)
            and re.search(r"=\s*\S+", line)
        ]
        require(bool(candidates), f"Fuzz case {label} has no mutable model fields")
        line_index = rng.choice(candidates)
        line = lines[line_index]
        equals = line.index("=") + 1
        value_text = line[equals:]
        tokens = list(re.finditer(r"\S+", value_text))
        require(bool(tokens), f"Fuzz case {label} has no numeric token")
        token = rng.choice(tokens)
        original = token.group(0)
        mutated_chars = [
            str(rng.randrange(10)) if char.isdigit() else char
            for char in original
        ]
        mutated = "".join(mutated_chars)
        if mutated == original:
            digit_index = next(
                (position for position, char in enumerate(original) if char.isdigit()),
                None,
            )
            if digit_index is None:
                continue
            mutated = (
                original[:digit_index]
                + str((int(original[digit_index]) + 1) % 10)
                + original[digit_index + 1:]
            )
        lines[line_index] = (
            line[:equals]
            + value_text[:token.start()]
            + mutated
            + value_text[token.end():]
        )
        model_path = tmp / f"fuzz-{index:03d}.txt"
        model_path.write_text("".join(lines), encoding="utf-8")
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    child_code,
                    str(model_path),
                    "predict_contrib",
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
        except subprocess.TimeoutExpired as exc:
            raise AssertionError(
                f"LightGBM parser/predict fuzz case {index} timed out "
                f"(seed={seed}, model={label})"
            ) from exc
        finally:
            model_path.unlink(missing_ok=True)
        require(
            result.returncode == 0,
            f"LightGBM native process failed in fuzz case {index} "
            f"(seed={seed}, model={label}, returncode={result.returncode}): "
            f"{result.stderr[-2000:]}",
        )
    print(f"PASS bounded LightGBM model-load/predict_contrib fuzz: {cases} cases, seed={seed}")


run_bounded_model_fuzz(
    (
        (
            "numerical",
            numeric_text,
            (
                "num_leaves=", "left_child=", "right_child=", "split_feature=",
                "threshold=", "leaf_value=", "leaf_count=", "internal_value=",
            ),
        ),
        (
            "categorical",
            categorical_text,
            (
                "num_cat=", "left_child=", "right_child=", "split_feature=",
                "threshold=", "cat_boundaries=", "cat_threshold=",
            ),
        ),
    )
)

# Audit each exact patched version against OSV. No suppressions are permitted.
def osv_query(name: str, version: str) -> list[dict]:
    payload = {
        "package": {"name": name, "ecosystem": "PyPI"},
        "version": version,
    }
    request = urllib.request.Request(
        "https://api.osv.dev/v1/query",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        result = json.load(response)
    vulns = result.get("vulns", [])
    print(f"OSV {name} {version}: {len(vulns)} known advisories")
    if vulns:
        print(json.dumps(vulns, indent=2))
    return vulns


for package, version in (
    ("pillow", installed["Pillow"]),
    ("lightgbm", installed["lightgbm"]),
):
    vulns = osv_query(package, version)
    require(not vulns, f"OSV still reports advisories for {package} {version}")

# pip-audit must inspect the exact installed wheel metadata in a clean target.
target = pathlib.Path(os.environ.get("ZTF_AUDIT_TARGET", "security-audit-target"))
target.mkdir(exist_ok=True)
pip_audit = subprocess.run(
    [
        sys.executable,
        "-m",
        "pip_audit",
        "--path",
        str(target),
        "--vulnerability-service",
        "osv",
        "--strict",
        "--format",
        "json",
    ],
    check=False,
    capture_output=True,
    text=True,
)
print(pip_audit.stdout)
print(pip_audit.stderr)
require(pip_audit.returncode == 0, "pip-audit failed for patched wheel target")

# A zero exit code is not sufficient if pip-audit skipped a required custom
# distribution. Require all three installed candidate distributions to appear
# in the audit result with their exact installed versions and no skip_reason.
audit_result = json.loads(pip_audit.stdout or "{}")
audit_dependencies = audit_result.get("dependencies", [])
required_versions = {
    "pillow": installed["Pillow"],
    "lightgbm": installed["lightgbm"],
    "ztf-security-guard": "0.1.0",
}
audited_versions = {
    dependency["name"].lower().replace("_", "-"): dependency.get("version")
    for dependency in audit_dependencies
    if not dependency.get("skip_reason")
}
skipped = [
    {
        "name": dependency.get("name"),
        "version": dependency.get("version"),
        "reason": dependency.get("skip_reason"),
    }
    for dependency in audit_dependencies
    if dependency.get("skip_reason")
]
require(not skipped, f"pip-audit skipped candidate distributions: {skipped}")
for package, expected_version in required_versions.items():
    require(
        audited_versions.get(package) == expected_version,
        f"pip-audit did not audit exact candidate {package} {expected_version}",
    )

# Emit a CycloneDX SBOM for the exact downstream wheel metadata. This is
# separate from the full project lockfile audit performed by the main CI job.
sbom_path = pathlib.Path("dist") / (
    f"security-candidate-sbom-{platform.system().lower()}.cdx.json"
)
sbom_path.parent.mkdir(parents=True, exist_ok=True)
sbom_result = subprocess.run(
    [
        sys.executable,
        "-m",
        "pip_audit",
        "--path",
        str(target),
        "--vulnerability-service",
        "osv",
        "--strict",
        "--format",
        "cyclonedx-json",
        "--output",
        str(sbom_path),
    ],
    check=False,
    capture_output=True,
    text=True,
)
require(
    sbom_result.returncode == 0,
    f"CycloneDX SBOM generation failed: {sbom_result.stderr[-4000:]}",
)
require(sbom_path.is_file() and sbom_path.stat().st_size > 0, "CycloneDX SBOM is missing or empty")
sbom = json.loads(sbom_path.read_text(encoding="utf-8"))
require(sbom.get("bomFormat") == "CycloneDX", "SBOM is not CycloneDX JSON")
sbom_components = {
    component.get("name", "").lower().replace("_", "-"): component.get("version")
    for component in sbom.get("components", [])
}
for package, expected_version in required_versions.items():
    require(
        sbom_components.get(package) == expected_version,
        f"SBOM does not record exact candidate {package} {expected_version}",
    )
sbom_sha256 = hashlib.sha256(sbom_path.read_bytes()).hexdigest()
print(f"PASS CycloneDX SBOM: {sbom_path} sha256={sbom_sha256}")

print("PASS: OSV-backed pip-audit covered every exact downstream candidate distribution")
print("PASS: downstream native dependency and companion security checks")
