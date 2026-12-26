# Downstream security builds

This directory defines the security build for the two pinned native dependencies.
Both libraries remain installed. The companion package adds runtime controls.

## Components

- Pillow downstream build 13.0.0.post1+ztf.1, built from 13.0.0 source, with the exact upstream fix commit
  f1d7ae17507a9131ee5f7599dd045a6ef4d40e08.
- LightGBM 4.7.0 with the pinned structural-validation patch from upstream
  PR #7366 and additional categorical and parser-size validation.
- ztf-security-guard 0.1.0. This package checks exact downstream versions,
  limits image decoding, and loads LightGBM models only after a SHA-256 check.

The companion package does not replace native source fixes.

## LightGBM source provenance

The build starts from the immutable source commit
75c0190c70b5bb1508f48622e103482f91ca5758. The pinned upstream PR #7366 commit
is a4fdde19fd52b6f9582a771dcb152233a26b103c. Its parent is the specified
source commit. The downstream build applies further categorical and parser
checks before it builds a wheel.

## Acceptance checks

A build is not eligible for lockfiles until all checks pass:

1. Build Linux and Windows wheels from pinned source.
2. Run Pillow ImageMath regression tests on both platforms.
3. Reject malformed LightGBM child references, split features, tree topology,
   linear features, categorical indexes and boundaries, and tree size ranges.
4. Load, predict, round-trip and run predict_contrib with valid numerical,
   categorical and linear models.
5. Run pip-audit and OSV against exact wheel metadata versions. No ignore list
   or vulnerability suppression is permitted.
6. Record wheel hashes, SBOM, source commits, patch commits, build tools and
   test evidence.
7. Publish immutable security assets, then use those exact asset hashes in
   both platform lockfiles.

Any failed check blocks publication and lockfile updates.
