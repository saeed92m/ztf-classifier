
# ZTF Classifier — Preview 6 Roadmap
**Revision date:** 2026-12-26  
**Controlling tracker:** [Issue #158](https://github.com/saeed92m/ztf-classifier/issues/158)  
**Acceptance source:** AP-02-140503, internally traced as WKS-01–WKS-15  
**Current disposition:** Preview 6 NO-GO; Preview 5 remains latest published desktop pre-release.

## Priority and scope
The only active delivery objective is a Windows-installable laboratory prototype that demonstrates the full applicable worksheet workflow on a clean Windows machine. A web-only/API-only demonstrator, raw-data viewer, feature-only demo, detached notebook, mock prediction, synthetic metric or green CI alone is not acceptable.

Do not start Beta or broad platform expansion before Alpha passes. The user controls project budget and scheduling. This roadmap defines technical dependency order and acceptance criteria only; it does not invent a schedule.

## Current baseline
- Main: 8ff7798431e4d81caf2492b8e8e0f9e2796fcf7a (2026-12-23).
- Preview 5: latest published desktop pre-release.
- Preview 6: not published; NO-GO.
- PR #447, #453 and #454: Draft, open and unmerged. Do not treat their contents as main.
- Frozen v0.2.0: 150 objects, 15 ALeRCE reference classes, 42 features, historical cutoff 59447.224132, diagnostics schema 1.1. Keep class order, taxonomy, split, model identity and thresholds frozen.
- The original production model artifact has not been independently authenticated in the latest evidence. Do not substitute a reconstructed/lab-smoke artifact.

## Workstream status
| WKS | Status | Exit evidence |
|---|---|---|
| 01 DR24 ingestion | PARTIAL | Pinned live retrieval integrated in product, source-native metadata, retry/restore/failure tests and hashes |
| 02 labelled data | BLOCKED | Rights review, label provenance, identity adjudication, exclusions, source-grouped split manifest |
| 03 QC/preprocessing | PARTIAL | Versioned QC/transform policy, tests, exclusion report and raw-to-output provenance |
| 04 features | PARTIAL | Frozen schema/version, reference numerical tests and input/output hashes |
| 05 model comparison | BLOCKED | Approved cohort; XGBoost/LightGBM artifacts, configuration, per-class metrics and reproducible comparison |
| 06 calibration | NOT VERIFIED | Held-out calibration and reliability evidence |
| 07 abstention | NOT VERIFIED | Versioned reject policy, coverage-risk analysis and UI/API states |
| 08 anomaly | NOT VERIFIED | Independent anomaly method, not confidence or OOD |
| 09 SHAP | PARTIAL | Real-model explanations, feature mapping and stability/sanity checks |
| 10 independent evaluation | NOT VERIFIED | Source/object-disjoint evaluation, leakage audit and limitations |
| 11 application | PARTIAL | Exact release installer, clean Windows install/launch/uninstall and end-to-end demo |
| 12 API/batch | PARTIAL | Contract tests, workflow parity, provenance, limits and failure cases |
| 13 reports/export | PARTIAL | Parseable versioned outputs, lineage, hashes and round-trip verification |
| 14 four phases | PARTIAL / DOCUMENTARY | Original form crosswalk and actual evidence/deviation mapping |
| 15 documentation/commercialization | PARTIAL | Manuals, API/developer docs, model/data cards, release, rights and distribution records |

## Ordered work plan

### Alpha 1 — Evidence and scope integrity
- Keep the original worksheet unchanged.
- Pin baseline files, hashes, schema, taxonomy, model identity and split.
- Keep main evidence, PR-head evidence, historical evidence and planned work separate.
- Keep the 2026-12-13 scope lock for Preview 6: CPVS is not a WKS acceptance item. Under the current 2026-12-26 Project Owner directive, CPVS is an active P0 scientific-validation workstream separate from Preview 6. Issue #170 must remain open; the 2026-12-19 NOT_PLANNED closure is superseded. Track it in overall scientific readiness, but do not use its candidates for Preview 6 training or change the v0.2.0 baseline.
- Record every skipped source-backed check as NOT RUN / NOT VERIFIED.
- No whole-project percentage without an approved weighted denominator.

#
### P0 scientific-validation workstream — CPVS membership discrepancy (separate from Preview 6 WKS)
- Status: ACTIVE / UNRESOLVED; root cause NOT PROVEN. This is a project-level scientific blocker, not an additional Park WKS claim.
- First action: inventory and hash retained artifacts; verify availability of the complete parent Table 2 ZTF-name-to-Seq crosswalk and published VizieR Table 4 membership list.
- Then trace all candidate IDs, reproduce the 100-object diagnostic, run the fixed 1,000-object sample, calculate false positives/negatives and perform the full comparison when exact source bytes are available.
- Do not infer a membership rule from the zero/missing-mean-magnitude correlation. Do not change selectors, thresholds, taxonomy, features or v0.2.0 baseline before a reproducible root cause is established.
- Rights review is open: VizieR terms require CDS usage review; the secondary Zenodo archive is not a substitute for the primary membership source.

## Alpha 2 — WKS-01 and WKS-03: real DR24 path
- Connect DR24 retrieval to the installed application, not only a script or Workbench.
- Preserve OID, source release, query, epoch, band, time and photometry semantics.
- Add deterministic retry, checkpoint restore, idempotency, failure history and recovery tests.
- Produce pinned manifests, raw payload hashes, QC reports and exclusions.
- Latest bounded evidence: run 51441521022 / artifact 17708498946 / 200 OIDs / 20 of 20 checkpoints / 21,365 epoch rows. This does not establish cohort approval or physical-source identity. The artifact lacks per-epoch public/private program membership; 45 objects are i-band and outside the current g/r path.
- Heavy live acquisition must respect the repository's explicit authorization guard.

### Alpha 3 — WKS-02: approve a lawful labelled cohort
- Pin source revision, hashes, license, permitted use and redistribution.
- Define taxonomy and label provenance. Treat ALeRCE as reference/weak labels, not independent ground truth.
- Define identity adjudication; preserve matched/ambiguous/unmatched states and exclusions.
- Ensure source/object grouping and leakage-safe train, validation, calibration and independent test partitions.
- Freeze cohort and split manifests before training.
- Current DR24–ALeRCE identity mapping remains NOT_ESTABLISHED. WKS-02 stays BLOCKED until evidence is accepted.

### Alpha 4 — WKS-04: validated feature workflow
- Preserve DR24 source semantics and version every transform.
- Maintain the experimental DR24 56-slot schema separately from v0.2.0's 42-feature schema.
- Add reference numerical tests, provenance and hash checks.
- Do not alter the frozen benchmark contract.

### Alpha 5 — resolve dependency security
**Pillow:** build the owner-approved minimal backport from exact Pillow 13.0.0 source. The PR #448 13.1.0.dev0-derived candidate is a different artifact and is not the 13.0.0 backport. Required: source and patch hashes, notices, Linux/Windows wheels, ImageMath edge tests, project regression tests, SBOM/provenance, durable distribution, clean install and complete dependency audit. No ignore/suppression.

**LightGBM:** preserve the model family for WKS-05. Build downstream C++ validation covering child/split/linear references, tree topology, categorical metadata, cat_boundaries, cat_threshold, parser size/count invariants and fail-closed load behavior. Review upstream #7357 and PRs #7366/#7587/#7583 by exact SHA. Test serial/OpenMP, prediction, SHAP, round-trip, malformed/valid models, Linux/Windows, ASan/UBSan and fuzz. PR #452 is interim containment, not remediation. Keep untrusted external text-model loading disabled until the complete native build is verified.

### Alpha 6 — WKS-05 to WKS-10: ML and science
- After source cohort and security gates pass, compare XGBoost and LightGBM on identical approved data, splits and environment contracts.
- Record model hashes, configuration, class-wise metrics and confusion matrix.
- Fit calibration only on a separate held-out partition.
- Measure uncertainty and coverage-risk. Keep abstention explicit.
- Implement and evaluate a separate scientific anomaly method; do not substitute OOD.
- Run SHAP for real predictions with sanity/stability checks.
- Perform independent source/object-disjoint validation and publish limitations.
- Diagnose XGBoost cross-platform training discrepancy. Pandas-vs-NumPy adapters are not the cause; single-threading does not resolve it. Serialized inference portability has passed a separate test, but cross-host independently trained tree structures differ. Root cause remains unknown. Preserve the frozen baseline and thresholds.

### Alpha 7 — WKS-11 to WKS-13: product completion
- Connect GUI, API, batch, report and export to the same validated scientific workflow.
- Show real source identity, QC, model/version, uncertainty, abstention, OOD, anomaly and provenance with distinct meanings.
- Test authentication, resource limits, error messages, network failures, empty results and invalid schemas.
- Produce versioned CSV/Parquet and report artifacts with lineage and hashes.
- Build the Windows installer and run clean-machine install, launch, full workflow, export and uninstall tests.

### Alpha 8 — WKS-14 and WKS-15: delivery package
- Keep the submitted worksheet unchanged.
- Map the original four phases, duration, budget and planned outputs to actual artifacts and deviations. Preserve the submitted blue-shaded month grid as the relative phase-span evidence (Phase 1: months 1–3; Phase 2: months 3–6; Phase 3: months 6–9; Phase 4: months 9–12). Do not infer calendar dates or add monthly budget allocations not stated in the form.
- Prepare manuals, quick start, API/developer guide, model/data cards, complete release notes, license/rights, support and upgrade instructions.
- Record owner-approved Park evaluation/distribution terms and third-party rights.

## Alpha exit gate
Preview 6 can move to acceptance only when:
1. Every applicable WKS claim has reviewed evidence tied to the exact release commit.
2. The labelled cohort, source identity, rights, model, feature schema, splits, calibration, anomaly method and independent evaluation are immutable and traceable.
3. GUI, API, batch, reports and exports demonstrate the same accepted workflow.
4. Exact-head CI, source-backed scientific validation, CodeQL, product-scope and Windows build checks pass; required source-backed checks are not skipped.
5. The clean Windows acceptance test and Park demonstration are recorded.
6. Third-party rights and distribution/evaluation terms are approved.
7. The release includes installer/model/data/report/documentation hashes, manifests, release notes, limitations and upgrade instructions.

Until all exit conditions pass, Preview 6 remains NO-GO.

## Post-Alpha strategic roadmap (not Preview 6 work)
- CIN: long-term proposed network; runtime implementation is separate.
- Citizen-science/user data contribution: separate track with license, provenance, schema, identity review and human adjudication.
- Future image subsystem: Astropy FITS/WCS foundation; benchmark Photutils against SEP; optional OpenCV; Reproject only where validated WCS needs require it.
- Future multimodal research: optional PyTorch for time-series, image and multimodal experiments. Do not change the baseline without independent evidence.
- Active Learning and human review are preferred future priorities. Reinforcement Learning is deferred until a measurable sequential decision task and evaluation environment exist.
- Optuna and imbalanced-learn remain research-only candidates; no core dependency until controlled experiments prove value. PyOD and aeon are future candidates.
- GPU/NPU, C++/Fortran/Rust and Qt/QML remain deferred until a separate owner-approved scope and benchmark justify them.

## Governance
- The Owner controls budget and commercial scheduling.
- This roadmap controls technical order and exit evidence only.
- Preserve historical plans; mark them superseded rather than deleting them.
- No issue, PR or plan changes scientific scope without an explicit decision.
- See [Unified Decision Chronicle](../PROJECT_DECISION_CHRONICLE_2026-12-26.md) for all detailed decisions and evidence boundaries.
