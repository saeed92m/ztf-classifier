# Preview 6 Readiness Audit — 2026-12-17

- Repository: `saeed92m/ztf-classifier`
- Acceptance authority: submitted worksheet AP-02-140503 (10 pages)
- Internal traceability: WKS-01–WKS-15
- Current main at audit: `48190b507bfb53b9d47104ae93ff874d9d17dff9`
- Release candidate: Windows Desktop `0.1.0-preview.6`
- Decision: **NO-GO for stable release**
- Method: read-only audit of current GitHub state, exact workflow runs, PR diffs, source evidence manifests, current Park brief, and the project's Notion Handbook/Status Ledger. Two narrowly scoped PRs were merged after exact-head checks.

## 1. Executive decision

Preview 6 is not yet a stable, Park-accepted operational release. The product has a Windows desktop shell, a WebView2 Workbench, API and batch routes, bounded DR24 acquisition, experimental QC and DR24-native feature extraction, user documents, and installer automation. It does not yet execute the complete accepted scientific path from approved labelled data through validated classification, uncertainty, abstention, anomaly detection, SHAP, independent evaluation and reproducible reports in the installed application.

Do not describe the current product as a validated classifier. The latest live Windows smoke reported `classification_status=NOT_EVALUATED`.

## 2. Latest verified repository state

### Main and merged PRs

- Current `main`: `48190b507bfb53b9d47104ae93ff874d9d17dff9`.
- [PR #421](https://github.com/saeed92m/ztf-classifier/pull/421) merged as `8e9658502fabe3bda6d48ed948c35a7e8006a48e`. It corrected the experimental DR24 QC diagnostic so finite `magerr=0` is rejected as `zero_magerr`. Negative values retain a separate reason. Raw data, feature schema, frozen v0.2.0 baseline, class order and acceptance criteria were not changed.
- [PR #422](https://github.com/saeed92m/ztf-classifier/pull/422) merged as `48190b507bfb53b9d47104ae93ff874d9d17dff9`. It clarified that raw DR24 acquisition applies no `catflags` row filter, while `strict_clean` operates on the feature-analysis view. A regression fixture retains 40 raw epochs and selects 39 for feature analysis. It did not approve production QC or change thresholds/model/schema.
- Both PRs passed exact-head engineering CI, CodeQL and Product Scope checks before merge. These results validate code contracts, not scientific model performance.

### Exact-main Actions at the audit

- Format Check, Lint, Cumulative Lifecycle Gate, Test Suite and Runtime Smoke: PASS.
- Product Scope Audit: PASS ([run 50013512384](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512384)).
- Scientific Validation: workflow PASS ([run 50013512235](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512235)), but only the benchmark/lifecycle contract passed; source-backed acquisition, DR24/ALeRCE evidence and immutable-reference jobs were skipped.
- CodeQL: PASS ([run 50013512305](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512305)).
- DR24 Batch Workbench UI Contract: PASS ([run 50013512365](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512365)).
- Main CI package-build job was still in progress at the last check ([run 50013512270](https://github.com/saeed92m/ztf-classifier/actions/runs/50013512270)). A later duplicate CI run was cancelled ([run 50014414107](https://github.com/saeed92m/ztf-classifier/actions/runs/50014414107)); it is not a test failure and is not a pass.
- A new Windows Preview build on the exact current main commit has not been verified.

## 3. What the current Windows evidence proves

The latest Windows build with a live DR24 smoke is [run 49747410369](https://github.com/saeed92m/ztf-classifier/actions/runs/49747410369), on parent main commit `f49b06ea78dbbf0be5246ccc769bf0f9c1c7c2cc`, before #421 and #422 merged.

Verified in that hosted run:

- Three pinned DR24 OIDs returned 417 epochs total (78, 123, 216).
- Catalog epoch counts matched returned rows and all three payload hashes matched expected hashes.
- The single-object route ran for three OIDs; a two-OID batch request returned both OIDs.
- `strict_clean` selected 377 of 417 epochs (71, 115, 191 by object); raw `catflags` counts and source hashes were reported.
- DR24-native feature extraction ran and recorded input/output hashes.
- Classification remained `NOT_EVALUATED`.
- Hosted installer build, silent install, launch, installed self-test, WebView2 GUI smoke, silent uninstall and user-data preservation passed.
- Installer SHA-256: `4dab689c781ff85fc4ae14d5fb85811f47c77e5ec63ee7674360b0cc8a42c1be`.
- Artifact ZIP SHA-256: `137232b1df245355eedcbb0485d9277fe663630c4103ce501202e791a400126b`.
- Manifest signature state: `UNSIGNED_CHECKSUMMED`; publication was skipped.

This is useful bounded, hosted-runner evidence. It is not full DR24 ingestion, labelled-cohort approval, classifier validation, exact-current-main packaging, code-signed distribution, or clean target-machine acceptance.

## 4. Worksheet traceability

All 15 items remain mandatory. The exact-main acceptance manifest has an empty final-evidence array for every WKS item. No item is PASS.

| ID | Status | Verified position / missing acceptance evidence |
|---|---|---|
| WKS-01 | PARTIAL | Three-OID/417-epoch smoke and bounded checkpoint evidence exist. Full representative ingestion, durable installed workflow, source snapshot consistency and current-main Windows evidence remain open. |
| WKS-02 | BLOCKED | No approved labelled cohort with complete provenance, identity adjudication, label semantics and group-safe splits. ALeRCE labels are weak/reference labels, not independent truth. |
| WKS-03 | PARTIAL | #421 rejects zero magerr in experimental diagnostic; #422 separates raw acquisition from strict feature QC. Broad source-backed QC, rejection accounting and independent validation remain open. |
| WKS-04 | PARTIAL | DR24-native extraction and hashes exist for three OIDs. Independent numerical reference, cross-runtime hash drift and broad schema validation remain open. |
| WKS-05 | BLOCKED | No approved training cohort or accepted XGBoost/LightGBM comparison and installed inference workflow. Original v0.2.0 serialized artifact was not found in the inspected public tag/release; do not silently substitute a new model. |
| WKS-06 | BLOCKED | No accepted model-bound calibration and held-out uncertainty evidence in the installed product. |
| WKS-07 | BLOCKED | No fully evaluated abstention/rejection policy with GUI/API evidence. |
| WKS-08 | BLOCKED | No separately evaluated scientific anomaly method. OOD scores are not an anomaly detector. |
| WKS-09 | BLOCKED | No reproducible SHAP evidence tied to accepted model outputs. |
| WKS-10 | BLOCKED | Independent leakage-aware object/source split and full evaluation report are not accepted. |
| WKS-11 | PARTIAL | Hosted Windows installer and GUI smoke exist; exact-main build, clean Park machine install/operation, signing and delivery remain open. |
| WKS-12 | PARTIAL | API and batch acquisition routes work in bounded tests; no parity for a validated classifier workflow. |
| WKS-13 | PARTIAL | User Manual and Quick Start PDFs generated; model prediction, anomaly and explanation reports are not accepted. |
| WKS-14 | DOCUMENTARY / INCOMPLETE | Submitted 2+1+2+1-month phases and planned budget may be cross-referenced to evidence. The submitted month grid is blank; do not invent dates, spend or phase completion. |
| WKS-15 | PARTIAL | User documents exist. API/developer docs, rights/distribution terms, signing, support/upgrade, permit and commercialization evidence remain incomplete. |

## 5. Open Issues and PR disposition

### Priority open Issues

- [#158 — Park Windows pre-release delivery](https://github.com/saeed92m/ztf-classifier/issues/158): primary product-delivery tracker. Requires real installed Windows user workflow and Park presentation.
- [#414 — Workbench Scientific Validation execution](https://github.com/saeed92m/ztf-classifier/issues/414): source-probe controls exist, but benchmark/evidence generation is not fully operable from the installed Workbench. Keep evidence generation separate from read-only status.
- [#407 — feature-output hash drift](https://github.com/saeed92m/ztf-classifier/issues/407): raw-vs-feature QC wording was corrected by #422; Finding A (cross-runtime output hash drift) remains unresolved. Do not round values or loosen tolerances.
- [#249 — canonical astronomical object identity](https://github.com/saeed92m/ztf-classifier/issues/249): positional proximity is not physical identity; ambiguity and multiplicity must be retained.
- [#253 — DR24 acquisition integration](https://github.com/saeed92m/ztf-classifier/issues/253): bounded acquisition is present; full app workflow and provenance still need acceptance.
- [#293 — licensing and distribution](https://github.com/saeed92m/ztf-classifier/issues/293): installer is unsigned; written limited Park evaluation/distribution terms and third-party rights still need verification.
- [#375 — representative DR24 sample](https://github.com/saeed92m/ztf-classifier/issues/375): existing 150-row metadata and three-OID smoke are not a representative full light-curve validation sample.
- [#388 — ALeRCE exact source-ID audit](https://github.com/saeed92m/ztf-classifier/pull/388): Draft; current audit does not approve a training cohort.

### PRs

- #421 and #422: merged as documented above.
- [#420](https://github.com/saeed92m/ztf-classifier/pull/420): not merged. It passed its own head checks, but it is based on old main `f49b06e`, is non-mergeable after #421/#422, and includes a CPVS scope exclusion and dashboard changes that conflict with the current project directive. Do not merge as-is; rebase and split only compatible documentation work.
- Model/StarEmbed experiments (#367, #377, #379) are exploratory and do not close WKS-02 or WKS-05. Do not promote them to production or train further on unapproved data.
- The large WKS-02 source and WKS-01 data-audit PRs remain research/evidence work. Merge only after exact-head CI, source-backed validation and review of scientific semantics.

## 6. CPVS scientific discrepancy — separate unresolved issue

The current Project Owner project instructions supersede the earlier `not_planned` closure of [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170). The issue was reopened on 2026-12-17. Root cause remains **NOT PROVEN**.

Previously reported values (781,602 parent rows; 730,184 published IDs; 741,786 candidates; 11,602 candidate-only IDs; zero published-only IDs) are historical and were not re-derived in this audit. Reverify pinned archives, schema, parsing/normalization, IDs, duplicates, grouping and selection logic. Required work includes full object-level provenance, reproducible 100-object and fixed 1,000-object diagnostics, explicit false-positive/false-negative accounting, and full comparison when feasible. Do not tune a filter to force the expected cardinality. This is a separate scientific-validation track; do not mix it into DR24 selectors or the immediate UI demo. Do not start a large acquisition until its cost and plan are reviewed.

## 7. Internal Think Tank review

The 16-role panel is a simulated role-based review of the existing charter, evidence and issue state. It is not 16 independent external expert approvals.

- **Astronomy / ZTF / transient science:** real-source smoke is encouraging but sample breadth and physical-source identity are insufficient.
- **Statistics / scientific validation:** no accepted training, held-out calibration, abstention or independent evaluation chain.
- **Data engineering / cross-match:** source lineage, exact IDs, duplicate/multiplicity and object grouping remain blockers.
- **ML:** model experiments are exploratory; no accepted Preview 6 model artifact or comparison.
- **Architecture / backend:** build one shared end-to-end path across installed GUI, API and batch. Avoid separate demo-only inference.
- **MLOps / security:** verify the new main Windows installer, preserve logs/manifests, sign distribution only after license checks, and test clean-machine install.
- **QA / UX:** retain Preview 5.5 UI; test real user tasks, error paths, restarts and exports. Do not count CI alone as Park acceptance.
- **Product / documentation / Red Team:** state limitations explicitly; reject mock predictions, synthetic science results and overclaiming. The Park must see a usable installed workflow and a reproducible evidence bundle.

### Panel execution priority

1. Produce an exact-`main` Windows installer and complete clean-machine owner test.
2. Finish one deterministic DR24 acquisition → QC → feature path and validate numerical outputs, hashes and rejection reasons.
3. Approve a traceable labelled cohort and source-ID/grouping contract before training.
4. Train and compare versioned CPU XGBoost/LightGBM candidates on an approved cohort; record per-class metrics and leakage-safe splits.
5. Validate calibration/uncertainty, abstention, a distinct anomaly method, SHAP and independent temporal/external evaluation.
6. Connect the accepted model workflow to GUI/API/batch and produce schema-versioned reports/exports.
7. Complete documentation, licensing, limited Park distribution terms, installer signing, support and handover.

Do not execute the future platform vision (CIN, RAG, GPU/NPU backends, cross-survey expansion or unrelated services) before the Park acceptance scope is delivered.

## 8. Stable-release gate

Preview 6 can become the first stable operational release only after:

- all applicable worksheet claims are demonstrated in the installed product;
- exact-release commit, dataset, schema, model, taxonomy, split, source and output hashes are recorded;
- the scientific tests do not skip required source-backed checks;
- the user can install, launch, run the real workflow, recover after restart and export results on a clean Windows machine;
- all scientific outputs have validated provenance and explicit limitations;
- Park evaluation/distribution terms and third-party dependency rights are documented;
- release notes, installer checksum/signature, upgrade/rollback and known limitations are complete.

Until then the defensible description is **Preview 6 development candidate with bounded DR24 acquisition/feature-analysis capability; classification not evaluated**.
