# Security remediation status — 2026-12-26

## Executive state

**Security gate: FAIL / NO-GO.** The current locked runtime still contains two packages reported by the exact-head dependency audit:

| Package | Locked version | Advisory | Current remediation state |
|---|---:|---|---|
| Pillow | 13.0.0 | CVE-2026-137940 | Upstream source fix merged; no official fixed release published yet. Project candidate validation is partial; no durable package source. |
| LightGBM | 4.7.0 | CVE-2026-92786 | Upstream parser fix is incomplete across all affected array/index paths. No fixed official release. |

No vulnerability is suppressed. No production lockfile was changed. No custom wheel is installed in the production locks. No security issue is closed.

## Exact project CI evidence

PR #455 head `19c3fa18a88d1f88a280a37ac2bbc30811185062`, CI run `51949014423`:

- Format Check: PASS
- Lint: PASS
- Cumulative Lifecycle Gate: PASS
- Test Suite: PASS
- Runtime Smoke Tests: PASS
- Build & Verify Package: PASS
- Dependency Audit: FAIL
- CI Gate: FAIL

The audit reported:
- `lightgbm==4.7.0` — `CVE-2026-92786`
- `pillow==13.0.0` — `CVE-2026-137940`

CodeQL, Product Scope Audit and Scientific Validation contract checks passed. They do not override the failed dependency gate or establish scientific validity.

## Pillow — CVE-2026-137940

### Verified facts

- Affected versions include Pillow 13.0.0.
- The upstream source fix commit is `f1d7ae17507a9131ee5f7599dd045a6ef4d40e08`.
- The fix is merged upstream, but the GitHub-reviewed advisory still lists no patched release.
- The official Pillow release page still shows 13.0.0 as latest. The upstream release ticket schedules 13.1.0 for 2027-01-02.
- The project candidate was built from upstream source `13.1.0.dev0` with a downstream version label. Both platform candidate tests previously passed 26/26 ImageMath tests, and wheel hash/SBOM/provenance checks were recorded.
- The candidate remains a temporary CI artifact. It is not a durable package source and must not be pinned in production lockfiles.
- Latest PR #448 candidate run `51944331816`: Linux build passed; Windows build failed. The dependent resolver job `160601850946` failed because the latest candidate run was unsuccessful. PR #448 CI run `51944348557` also failed at Dependency Audit, which still reports Pillow 13.0.0 and LightGBM 4.7.0.
- The previous Windows project compatibility failure is the separate XGBoost OOF parity blocker #449, not evidence that the Pillow ImageMath regression failed.

### Decision

Follow the current distribution decision: wait for the official fixed Pillow release, then verify the source and release artifacts, update both platform locks with immutable hashes, and run Linux/Windows install, regression, full compatibility and dependency audit. Do not publish a custom wheel through the product release workflow or pin an expiring Actions artifact.

## LightGBM — CVE-2026-92786

### Upstream identity and status

The official repository moved from `Microsoft/LightGBM` to `lightgbm-org/LightGBM` in March 2026. The current inspected upstream main blobs remain:

- `src/io/tree.cpp`: `d0eb61de4ce2a62e4c939ef2cddc4d1cf4fbf853`
- `include/LightGBM/tree.h`: `6ed089d709ffaa7f236d33d8d24da6432291dbb0`
- `src/boosting/gbdt_model_text.cpp`: `38fafab996f5f673870b7c95be3f0926129950bd`

The inspected main tree does not contain `Tree::ValidateStructure()`. The text parser still reads child references, split-feature indices, `cat_boundaries` and `cat_threshold` from model text without the complete bounds and topology validation required by issue #7357.

### Upstream change review

| Upstream item | Exact head | State | Scope and limitation |
|---|---|---|---|
| Issue #7357 | — | OPEN | Documents child, split-feature and categorical index/boundary sinks. |
| PR #7366 | `a4fdde19fd52b6f9582a771dcb152233a26b103c` | OPEN / UNMERGED | Adds child, split-feature, tree topology and linear leaf-feature validation. Does not cover every categorical invariant. |
| PR #7587 | `7c04278718652206565be460bb3a1a002137c701` | OPEN / UNMERGED | Improves OpenMP exception propagation, tree-size parsing and parser tests. It is not the direct complete memory-safety fix. |
| PR #7583 | `ccbbd540904c80833d788dc3c7b2b8361db3fdf5` | DRAFT / WIP | Adds other model-file validation. It does not yet close the missing categorical bounds validation. |

The official latest release remains v4.7.0. No fixed official release was found.

### Project containment PR #452

- PR #452 remains Draft and unmerged.
- Ubuntu and Windows quarantine jobs passed.
- Full dependency audit jobs failed on the separate Pillow advisory.
- The PR removes LightGBM from project install locks. This is containment only and conflicts with the required Preview 6 XGBoost/LightGBM comparison if treated as a permanent solution.
- Do not merge it as the final remediation and do not close WKS-05.

### Required downstream remediation

Build an isolated downstream candidate from an immutable LightGBM 4.7.0 source revision. Apply only reviewed, minimal parser and OpenMP changes. Add missing categorical invariants for `num_cat`, split indices, `cat_boundaries` length/order/ranges and `cat_threshold` references before allocation or indexing.

Required validation:
- malformed and valid numerical, categorical and linear models;
- negative/oversized child references, invalid split features, cycles, multiple parents and unreachable nodes;
- invalid categorical indices/boundaries/threshold arrays;
- serial and `tree_sizes`/OpenMP loading paths;
- load, predict, predict_contrib/SHAP and round-trip;
- Linux and Windows native builds;
- ASan/UBSan, fuzz/property tests and repeated OpenMP tests;
- reproducible wheels, source/patch/toolchain hashes, SBOM and provenance;
- exact-head full dependency audit with no suppression.

Until that gate passes, do not load untrusted external LightGBM text models or pass them to SHAP/predict_contrib. This is interim risk control, not remediation.

## Scientific reproducibility blocker — XGBoost #449

The Windows frozen OOF parity mismatch remains a separate unresolved scientific blocker. Do not conflate it with Pillow. Do not change the frozen v0.2.0 model, feature schema, class order, fold assignments or acceptance thresholds to make CI green.

## Release decision

- Preview 6: NO-GO.
- Production dependency locks: unchanged.
- Pillow issue #444: OPEN.
- LightGBM issue #445: OPEN.
- XGBoost issue #449: OPEN.
- PR #448: Draft; candidate not ready for production.
- PR #452: Draft; containment only.
- PR #455: Draft; documentation only; CI red on Dependency Audit.

No security remediation or scientific acceptance is claimed complete.
