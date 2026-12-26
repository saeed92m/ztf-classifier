# ML stack and native dependency security decision — 2026-12-26

## Status

Decision record and implementation boundary only. This change does not alter application code, dependency declarations, lockfiles, model artifacts, datasets, feature definitions, or acceptance thresholds.

## Verified repository baseline

- Default branch: `main`, base revision `8ff7798431e4d81caf2492b8e8e0f9e2796fcf7a`.
- `pyproject.toml` already declares Astropy, scikit-learn, XGBoost, LightGBM, and SHAP.
- The two committed lockfiles on this base are `requirements.lock` and `requirements-windows-desktop.lock`; both pin LightGBM 4.7.0 and Pillow 13.0.0.
- The frozen scientific baseline remains v0.2.0: 150 benchmark objects, 15 classes, 42 features, and its existing model/schema/taxonomy contracts. This work must not change it.
- Existing code already contains calibration, conformal, OOD, explainability, and scientific-anomaly modules. New libraries must not duplicate these capabilities without an evidenced gap.
- The Preview 6 acceptance worksheet explicitly names XGBoost and LightGBM for model training and technical comparison. The comparison requirement remains active.

## Decision A — Pillow

The project's requested interim remediation is a backport to the existing Pillow 13.0.0 source line, not waiting for the scheduled 13.1.0 release.

1. Re-fetch and verify the exact signed upstream fix commit `f1d7ae17507a9131ee5f7599dd045a6ef4d40e08`.
2. Produce a minimal, reviewable backport against the exact Pillow 13.0.0 source tag. Do not relabel an unmodified or different source tree as patched.
3. Preserve upstream copyright and license notices. Record the source tag, upstream fix SHA, downstream patch SHA, build toolchain, and exact diff.
4. Build CPython 3.11 Linux x86_64 and Windows AMD64 wheels from the same source revision.
5. Run the upstream regression for INT32_MIN division and modulo, relevant ImageMath tests, project compatibility tests, and full dependency audit.
6. Record wheel SHA-256, SBOM, build provenance, and a durable distribution plan.
7. Do not suppress or ignore the advisory. If pip-audit does not recognize the downstream backport, preserve that result and provide an independently reviewable source-level remediation attestation; do not claim a clean advisory audit from a version string alone.
8. Keep PR #448's 13.1.0.dev0-derived candidate distinct from this 13.0.0 backport. One is not evidence for the other.

## Decision B — LightGBM

Do not permanently remove LightGBM from the project. Build a maintained downstream security backport and retain the XGBoost/LightGBM WKS-05 comparison.

1. Pin an immutable upstream LightGBM 4.7.0 source revision and archive its provenance.
2. Review upstream issue #7357 and PRs #7366, #7587, and #7583 at exact immutable SHAs. Do not cherry-pick whole divergent branches without reviewing each commit.
3. Implement and review C++ load-time validation for child indices, split-feature indices, tree topology, linear leaf features, categorical split references, `cat_boundaries`, `cat_threshold`, and all size/count invariants identified by the upstream issue.
4. Reject malformed model text before allocation or indexing. Verify failure is catchable and does not abort the process in serial and OpenMP paths.
5. Add regression tests for negative and oversized references, malformed and inconsistent categorical metadata, cycles, multiple parents, unreachable nodes, valid numerical/categorical/linear models, round-trip, prediction, and SHAP/predict_contrib.
6. Run Linux native tests plus ASan/UBSan and fuzz/property tests. Run Windows native build and functional tests. Any unsupported sanitizer platform must be recorded, not silently counted as passed.
7. Build reproducible CPython 3.11 wheels for supported Linux and Windows targets from one immutable patched source revision. Record compiler, flags, source/patch SHAs, wheel hashes, SBOM, and provenance.
8. Keep untrusted external LightGBM model loading disabled until the patched build passes all gates.
9. Keep product containment separate from remediation. PR #452 is interim containment only; it must not be described as a LightGBM fix or as satisfying WKS-05.
10. After security approval, restore LightGBM only to a dedicated research/comparison environment first. Do not make it a mandatory product runtime dependency unless the product architecture and security review justify that choice.
11. Do not close WKS-05 until the two models are compared on the same approved cohort, object-level split, feature schema, metrics, and reproducible environment.

## Decision C — ML library policy

### Already present; do not add duplicates

- Astropy: astronomy data and time/coordinate tooling.
- scikit-learn: evaluation, metrics, calibration support, pipelines, and validation utilities.
- XGBoost: existing model family.
- SHAP: explainability tooling.
- LightGBM: existing model family, pending security remediation.

### Candidate research-only additions; not approved for core dependencies

- Optuna: evaluate only if controlled hyperparameter search is required. Search must use training/validation folds and never tune on the final test set.
- imbalanced-learn: evaluate only if class-imbalance experiments show a justified need. Sampling must occur inside each training fold, never before splitting, to prevent leakage.
- PyOD and aeon: future research candidates for anomaly detection and time-series methods. They are not Preview 6 requirements.

No new package is added in this decision record. First inspect existing project implementations and run a controlled experiment. Add a research optional dependency and separate lock only when a measurable gap and reproducible benefit are demonstrated.

## Non-negotiable scientific and engineering controls

- No changes to v0.2.0, its 42 features, class order, benchmark cohort, model artifact, cutoffs, or acceptance thresholds.
- No leakage across object-level train/validation/test partitions.
- No use of ALeRCE reference labels as independent ground truth.
- No acceptance based only on accuracy; report per-class metrics, Macro-F1, balanced accuracy, calibration, abstention, uncertainty, and reproducibility as applicable.
- No advisory suppression, fake version, or unverified binary.
- No merge, release, or claim of remediation before exact-head tests and source-level review pass.

## Current execution status

- Repository inspection completed at main revision `8ff7798431e4d81caf2492b8e8e0f9e2796fcf7a`.
- Dependency inventory verified from `pyproject.toml` and both committed lockfiles.
- No application code, lockfile, model, dataset, or baseline has been changed by this decision record.
- Pillow 13.0.0 backport: NOT IMPLEMENTED.
- LightGBM C++ backport: NOT IMPLEMENTED.
- New research dependencies: NOT ADDED.
- Security and scientific acceptance: NOT VERIFIED.

## Next implementation gates

1. Produce and review the minimal Pillow 13.0.0 backport.
2. Produce a source-level LightGBM patch set and test corpus before building wheels.
3. Establish reproducible Linux/Windows native build workflows.
4. Evaluate Optuna and imbalanced-learn with a controlled experiment before adding either.
5. Run exact-head security, compatibility, and scientific validation.