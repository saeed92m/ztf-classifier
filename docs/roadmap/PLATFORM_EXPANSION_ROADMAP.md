# ZTF Classifier — Roadmap

**Revision date:** 2026-12-23  
**Status:** Current Preview 6 delivery roadmap with deferred strategic direction  
**Reviewed main:** `4a84ff1bee167b410e200159e2a235fff54fa3d0`  
**Controlling acceptance source:** Park worksheet AP-02-140503  
**Controlling tracker:** [Issue #158](https://github.com/saeed92m/ztf-classifier/issues/158)

## 1. Priority rule

The only active delivery objective is a downloadable, installable Windows application that demonstrates the full Park worksheet workflow. WKS-01–WKS-15 are internal traceability aliases for the worksheet. The submitted worksheet remains unchanged.

The former external catalogue-membership reconstruction research line is retired by the Project Owner. It is not an active task, Preview 6 blocker, acceptance criterion, test dependency, report item, release item or progress denominator. Historical records remain for audit traceability only.

This roadmap does not authorize destructive data actions, large external acquisitions, model training, release publication or scope expansion by itself. Use the repository's approval and review process. Keep source-backed workflows explicitly gated.

## 2. Current checkpoint — 2026-12-23

- Main commit: `4a84ff1bee167b410e200159e2a235fff54fa3d0`.
- Main engineering CI run [50607860065](https://github.com/saeed92m/ztf-classifier/actions/runs/50607860065): all eight jobs passed.
- CodeQL [50607860016](https://github.com/saeed92m/ztf-classifier/actions/runs/50607860016): passed.
- Product Scope Audit [50607859904](https://github.com/saeed92m/ztf-classifier/actions/runs/50607859904): passed.
- Scientific Validation [50607859990](https://github.com/saeed92m/ztf-classifier/actions/runs/50607859990): contract job passed; three source-backed jobs skipped. Scientific validation is not complete.
- Latest published desktop pre-release: Preview 5. Preview 6 is not published.
- No current-main Windows installer or clean-machine acceptance evidence was verified.
- No WKS item is promoted to final PASS in the current status review.
- Security Issues #444 and #445 remain open.

See [Project Status & Execution Ledger — 2026-12-23](../PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-23.md).

## 3. Park worksheet alignment

The worksheet records a six-month applicant estimate across four phases. This is the submitted planning estimate. It is not a Park-approved calendar or evidence that work is complete. The month-by-month grid in the submitted worksheet is blank; do not invent phase start/end dates.

| Worksheet phase | Stated focus | Roadmap mapping |
|---|---|---|
| Phase 1 | Infrastructure, data and feature engineering | Tracks A–C |
| Phase 2 | XGBoost / LightGBM model | Track D |
| Phase 3 | Uncertainty, anomaly and validation | Track D |
| Phase 4 | Dashboard, documentation and commercialization preparation | Tracks E–F |

WKS-14 is documentary. It requires a traceable map from the four submitted phases, their stated durations, budgets and outputs to actual evidence and deviations. It is not a software feature.

## 4. Active Preview 6 roadmap

### Track A — Scope, workflow and safety

**Objective:** preserve the full worksheet scope and make the installed workflow safe and reproducible.

- Maintain the worksheet traceability matrix.
- Keep source acquisition explicit and bounded.
- Preserve raw observations and provenance.
- Fail closed on missing, stale or mismatched scientific evidence.
- Separate UI state, API state and scientific result state.
- Keep the submitted worksheet and frozen baseline unchanged.

**Exit evidence:** exact-release scope audit, regression tests, provenance manifests, safe failure behavior and reviewed WKS mapping.

### Track B — Labelled cohort and source identity

**Objective:** establish a lawful, pinned and scientifically defensible labelled cohort.

- Review the ALeRCE TAP source schema and retain classifier/taxonomy version metadata.
- Verify label provenance and the difference between catalogue references and independent truth.
- Resolve internal ALeRCE identifiers to ZTF/DR24 identifiers only through validated crosswalk evidence.
- Review Gaia numeric-ID fidelity and other external identity links.
- Record candidate, ambiguous, unmatched and rejected associations.
- Preserve exclusions and object/source-level split manifests.
- Review rights, attribution, source revisions and hashes.

**Current evidence:** PR #441 reports 150 unique ALeRCE ZTF-survey OIDs from classifier v2.2.0, but mapping to DR24 remains NOT_ESTABLISHED. PR #446 proposes spatially stratified matching with positive controls; its exact-head live validation is not verified. PR #437 reports an experimental ALeRCE cohort, not an approved Preview 6 cohort.

**Exit evidence:** signed-off source/rights review, validated identity policy, immutable cohort manifest, label provenance, exclusions and leakage-safe splits.

### Track C — DR24 acquisition, QC and features

**Objective:** deliver a repeatable, versioned observation-to-feature path.

- Integrate DR24 acquisition into the installed application.
- Preserve source-native HMJD and photometry.
- Keep raw acquisition separate from feature-level QC.
- Validate QC policies against source flags, uncertainty and edge cases.
- Validate feature definitions, units, missingness and numerical references.
- Investigate cross-runtime feature-output differences without rounding or weakening tolerances.
- Bind every output to source, query, hashes, feature schema, environment and commit.

**Current boundary:** the DR24 56-slot feature schema is experimental and is not compatible with the frozen v0.2 42-feature model. No classifier result is accepted from this path.

**Exit evidence:** exact-release live source retrieval, approved QC policy, independent numerical feature checks, reproducibility record and API/UI parity.

### Track D — Model and scientific evaluation

**Objective:** demonstrate the worksheet's required model families and separate scientific diagnostics.

- Train and compare XGBoost and LightGBM on the approved cohort.
- Record model hashes, split groups, taxonomy, class support and per-class metrics.
- Fit calibration on a dedicated held-out partition.
- Evaluate uncertainty and abstention using predeclared criteria.
- Evaluate anomaly detection separately from OOD.
- Verify SHAP additivity and explanation stability for actual predictions.
- Perform independent, source-disjoint evaluation.

**Current boundary:** draft PRs #438 and #440 report experimental weak-label models and calibration/SHAP diagnostics. Their metrics measure agreement with catalogue labels. They do not establish independent astrophysical accuracy. LightGBM security remains unresolved in Issues #445 and PR #443. Independent evaluation approval remains NOT_GRANTED.

**Exit evidence:** accepted dataset and model manifests, reproducible comparison, predeclared calibration/abstention criteria, separate anomaly evaluation, SHAP checks and independent evaluation.

### Track E — Product integration and reproducible outputs

**Objective:** connect the accepted scientific pipeline to all user-facing paths.

- Use the same validated pipeline from desktop, API and batch.
- Preserve job state, provenance and error contracts.
- Generate reports from persisted results.
- Export machine-readable outputs with source, data, model, schema, metrics and hashes.
- Prevent stale or unbound evidence from being presented as current.

**Exit evidence:** GUI/API/batch parity tests, durable job lifecycle, reproducible reports and export round-trip evidence.

### Track F — Windows acceptance and Park handover

**Objective:** verify the complete installed product on a clean supported Windows system.

- Build from the exact reviewed release commit.
- Verify installer hash, signature status and dependencies.
- Test install, launch, restart, primary workflow and uninstall.
- Record owner-run clean-machine results.
- Prepare the user manual, demo script, release notes and handover package.
- Record written Park evaluation/distribution terms and third-party rights review.

**Exit evidence:** exact-commit Windows build, clean-machine test, end-to-end demonstration, complete release assets and owner/Park handover record.

## 5. Immediate execution order

1. Complete the corrected SCoPe audit rerun and inspect its output and hashes.
2. Complete the spatially stratified DR24–ALeRCE identity diagnostic. Keep identity mapping unestablished until the positive-control and matching evidence pass.
3. Resolve Pillow and LightGBM dependency advisories with supported Linux and Windows packages.
4. Review source rights, labels, Gaia ID fidelity, taxonomy, source groups and exclusions.
5. Approve the WKS-05 model protocol and cohort before production training.
6. Complete model comparison, calibration, abstention, anomaly, SHAP and independent evaluation.
7. Integrate the accepted pipeline across desktop, API, batch, reports and exports.
8. Build Preview 6 from the exact reviewed commit and perform clean-Windows acceptance.
9. Complete legal/distribution review and Park handover.

## 6. Deferred strategic roadmap

These directions are part of the long-term product vision. They are not active Preview 6 work unless a new written owner decision maps them to an acceptance requirement.

### Astronomical discovery platform

- Multi-source survey integration with explicit source contracts.
- Rare transient and variable-source discovery.
- Candidate ranking based on data quality, uncertainty and scientific value.
- Reproducible research datasets and analysis workflows.
- Expert-facing reports and scientific APIs.

### Human-in-the-loop and community science

The Cosmic Intelligence Network (CIN) concept includes light-curve assessment, image/artifact assessment, pairwise comparison, pattern recognition, novelty and similarity assessment, consensus, contributor calibration and expert adjudication.

CIN remains design-only. Human annotations, model predictions and accepted scientific labels must remain separate. Preserve disagreement, uncertainty, task version and provenance. Do not implement or represent CIN as an existing product capability without separate approval and evidence.

### Identity and cross-match

AOIC research explores epoch-aware astrometric association, likelihood scoring and explicit probable/ambiguous/unmatched/rejected outcomes. Candidate generation is not identity confirmation. The AOIC engine remains research/draft work until independent validation and exact-release evidence pass.

### Heterogeneous computing and cross-platform product

- CPU remains the required reference path.
- GPU/NPU acceleration is optional and deferred.
- Native C++/Fortran/Rust modules are not required for Preview 6.
- Qt/QML or other cross-platform UI migration is deferred.
- Any future accelerator requires operation-level support, provenance, resource limits, numerical parity, safe fallback and measured performance.

## 7. Decision controls

- The v0.2.0 scientific baseline and Preview 5 remain immutable.
- A green engineering workflow is not scientific acceptance.
- A skipped test is not a pass.
- A candidate dataset is not an approved benchmark.
- Experimental weak-label metrics are not independent astrophysical accuracy.
- A built installer is not a released product.
- A release is not Park acceptance.
- A useful idea is not scope authorization.
- Do not report an overall percentage without a fixed weighted acceptance denominator.

## 8. Sources of truth

- [Issue #158 — Park delivery](https://github.com/saeed92m/ztf-classifier/issues/158)
- [Issue #253 — DR24 acquisition integration](https://github.com/saeed92m/ztf-classifier/issues/253)
- [Issue #282 — original v0.2 model artifact](https://github.com/saeed92m/ztf-classifier/issues/282)
- [Issue #293 — distribution rights](https://github.com/saeed92m/ztf-classifier/issues/293)
- [Issue #444 — Pillow security blocker](https://github.com/saeed92m/ztf-classifier/issues/444)
- [Issue #445 — LightGBM security blocker](https://github.com/saeed92m/ztf-classifier/issues/445)
- [PR #441 — ALeRCE TAP acquisition](https://github.com/saeed92m/ztf-classifier/pull/441)
- [PR #446 — DR24–ALeRCE matching diagnostic](https://github.com/saeed92m/ztf-classifier/pull/446)
- [PR #437 — experimental ALeRCE cohort](https://github.com/saeed92m/ztf-classifier/pull/437)
- [PR #438 — experimental weak-label models](https://github.com/saeed92m/ztf-classifier/pull/438)
- [PR #440 — calibration and SHAP validation corrections](https://github.com/saeed92m/ztf-classifier/pull/440)
