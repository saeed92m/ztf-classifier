# Deep Think-Tank Audit — Preview 6
Date: 2026-12-18
Repository: saeed92m/ztf-classifier
Audited main: 175ce097f19174160bfd6a670973f227b18667cd
Acceptance: AP-02-140503, WKS-01–WKS-15, under Issue #158 owner scope lock
Decision: Preview 6 NO-GO; Stable NO-GO
Review method: structured internal simulation of 16 expert roles, not an external 16-person panel.

## 1. Executive decision

The project has real engineering progress and useful research experiments. It does not yet have an accepted end-to-end scientific workflow in the installed Windows product.

WKS-02 is the critical dependency: no labelled cohort has passed source, rights, lineage, taxonomy, physical-identity, ambiguity and leakage-safe split approval. Therefore a Preview 6 model cannot yet be accepted. Calibration, abstention, SHAP and independent model evaluation cannot be promoted from exploratory experiments to product claims.

No WKS item is PASS in the inspected current acceptance manifest. A green CI job, skipped scientific job, installer build, UI, or documentation file is not scientific acceptance. WKS-14 is documentary-only.

The retired external CPVS catalogue-membership reconstruction is excluded from active Preview 6 scope by the owner scope lock. Preserve historical evidence; do not count it as a Preview 6 blocker or claim it was scientifically resolved.

## 2. Current repository and exact evidence

Main: 175ce097f19174160bfd6a670973f227b18667cd. Latest published desktop pre-release: Preview 5. Software v1.0.1 is immutable. No Preview 6 release is published.

PR #427 head 20879da72237a7b8af2dd02a0e032f8ee8e77410:
- CI 50175213716: all eight jobs PASS.
- Scientific Validation 50175213775: benchmark/lifecycle contract PASS; immutable-reference and all source-backed jobs SKIPPED.
- Product Scope Audit 50175213802 PASS; CodeQL 50175213838 PASS.
- Windows build 50175213769: hosted installer/runtime/install-launch-uninstall smoke PASS; publication SKIPPED.
- Meaning: source-probe job lifecycle and engineering checks only. No WKS claim accepted.

PR #428 head 075c084eca30a5067219ccdf282123f39c8b7d05:
- CI 50173643732 all eight jobs PASS; CodeQL 50173643712 PASS; Product Scope Audit 50173643839 PASS.
- Scientific Validation 50173643604: contract PASS; source-backed and immutable-reference jobs SKIPPED.
- Diagnostic run 50170283708: 129/129 OIDs, 52,347 epoch rows, zero missing OIDs and zero epoch-count mismatches.
- Critical limitation: 129 OID rows map to only 41 distinct source IDs, not 90 confirmed physical sources. Source mapping artifact is no longer retrievable. Reads were not an atomic catalogue snapshot; checkpoint restore was not exercised; no training, filtering, calibration, abstention, anomaly or independent evaluation occurred.
- Meaning: bounded acquisition diagnostic only, not WKS-01 or WKS-02 acceptance.

## 3. WKS acceptance matrix

| ID | Status | Required next proof |
|---|---|---|
| WKS-01 DR24 ingestion | PARTIAL | Installed app retrieves real DR24, preserves native IDs/metadata, hashes responses and shows missing/failure states; no silent ALeRCE fallback. |
| WKS-02 labelled data and provenance | BLOCKED | Approve one pinned source/cohort only after rights, lineage, taxonomy, label provenance, identity/ambiguity and object-level split review. |
| WKS-03 QC | PARTIAL | Validate time/photometry/flag semantics; separate diagnostic and production QC; quantify exclusions and selection bias. |
| WKS-04 features | PARTIAL | Numerical reference tests, units, schema/order, hashes and cross-runtime reproducibility. Keep 56-slot DR24 schema separate from frozen 42-feature v0.2 schema. |
| WKS-05 XGBoost/LightGBM | BLOCKED | Train and compare on approved cohort with identical group-safe splits and immutable model manifests. |
| WKS-06 calibration | NOT VERIFIED | Held-out calibration split; class/subgroup reliability, Brier, log loss, ECE and uncertainty intervals. |
| WKS-07 abstention | NOT VERIFIED end-to-end | Predeclared rejection policy; coverage-risk/selective-risk curves and per-class failure cases; GUI/API/batch states. |
| WKS-08 anomaly | NOT MET | Distinct scientific anomaly method and independent evaluation. OOD/confidence are not anomaly detection. |
| WKS-09 SHAP | NOT VERIFIED for accepted model | Model/schema-bound explanations, additivity, sanity, perturbation and stability tests. |
| WKS-10 independent evaluation | NOT VERIFIED | Locked independent object/source cohort, temporal/source leakage audit, class metrics and confidence intervals. |
| WKS-11 Windows app | PARTIAL | Exact-release full workflow, clean target-machine installation, owner/Park acceptance and failure-state evidence. |
| WKS-12 API/batch | PARTIAL | Same validated pipeline as GUI; deterministic parity, provenance and error contracts. |
| WKS-13 reports/exports | PARTIAL | Reports from persisted accepted runs with data/model/schema hashes, metrics and limitations. |
| WKS-14 phases | DOCUMENTARY ONLY | Map original 2+1+2+1 month phases, budgets and outputs to artifacts/deviations. Do not fill blank month grid or invent dates. |
| WKS-15 docs/commercialization | PARTIAL | Complete manuals, developer/API docs, rights/licensing, registration and written Park distribution/evaluation terms. |

## 4. Labelled-source qualification

### ALeRCE frozen reference archive
Zenodo 4279623 v1, cutoff 2020-06-09. Publisher-declared CC BY 4.0. Archive SHA-256: 427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878. Three archive members verified.
- 123,496 labelled rows, 123,496 unique non-empty OIDs, 15 catalogue-derived classes.
- Companion feature table: 868,371 rows; all labelled OIDs present.
- 117,587 unique lexical (source,id_source) pairs; 5,699 pairs link to multiple ALeRCE OIDs.
- 31,675 Gaia source-ID tokens recovered with coordinate corroboration; 8 unresolved. All 1,535 Oh2015 unique tokens recovered.
- Publisher model input schema: 152 features; zero exact-name overlap with frozen v0.2 42-feature schema.
- Publisher notebook used hierarchical BalancedRandomForest components, not XGBoost/LightGBM; split was not reproducibly seeded.
Decision: retain as historical/reference lane, not independent astrophysical ground truth and not an approved Preview 6 training cohort. Do not infer a 152-to-42 mapping. Dataset-level licence does not clear all upstream catalogue/model rights.

### LEAVES DR1
Prior audit: 81 conflicting ASASSN-V labels; 409 unparseable ASASSN-V designations. A 30-row discrepancy between record total and audited CSV is observed but not proven to be 30 missing objects. Gaia-derived records have separate CC BY-NC terms and remain excluded pending component-rights clarification.
Decision: not approved. Resolve label conflicts, identifiers and component rights before reuse.

### StarEmbed / ZTF_40k
Pinned revision 33046797fb619f93a991aa4e38a9dc36f27e2d24.
- Raw audit: 42,585 rows, 42,583 unique IDs; one duplicate and one train/test ID overlap.
- Group-safe derivative: Train 27,996; Validation 3,967; Test 7,953; OOD 1,039. Candidate only, not approved.
- Seven in-distribution classes; ten held-out classes for an OOD challenge.
- Paper says ZTF DR23; public preparation script points to DR14. Dataset lineage unresolved.
- Dataset card says MIT, but source rights chain and upstream catalogue terms unresolved.
- MJD time semantics and heliocentric correction not established; do not map to DR24 HMJD or v0.2 features.
Exploratory three-seed results in PR #379:
- XGBoost Macro-F1 0.7871 ± 0.0068; balanced accuracy 0.8080 ± 0.0068.
- LightGBM Macro-F1 0.7829 ± 0.0025; balanced accuracy 0.7812 ± 0.0026.
- RRd performance and class-conditional conformal coverage weak.
- Isolation Forest OOD ROC-AUC about 0.628–0.638.
- SHAP global-rank stability high in that fixed experiment, but not physical explanation or independent cross-survey validation.
Decision: preserve as exploratory/non-production evidence only. It does not pass WKS-02, WKS-05, WKS-06, WKS-07, WKS-09 or WKS-10.

### BTS/BTSbot
Potentially useful for selected bright transient classes, not a full 15-class cohort. Outside active Preview 6 unless scope is changed. Dataset rights and immutable snapshot require separate review.

Do not merge ALeRCE, LEAVES and StarEmbed into one training table. Their class semantics, source IDs, time systems, selection functions and rights differ. Choose one cohort only after approval. Catalogue labels remain reference labels, not automatically independent astrophysical truth.

## 5. Scientific and ML design decisions

- Training: approved immutable cohort, versioned taxonomy, source grouping, validated QC/features, group-safe splits, fixed environment/seeds/configuration and hashes. Compare XGBoost and LightGBM on identical inputs. Never tune on the final independent test.
- Calibration: separate held-out calibration sources; evaluate class/subgroup reliability, Brier, log loss, ECE, intervals and source/time shift. Calibration is tied to exact model/schema/data lineage.
- Abstention: predeclare policy; report coverage-risk, selective risk, per-class coverage/error and reasons such as sparse data, missing bands, QC failure, OOD or unsupported class.
- Anomaly: separate known-class classification, OOD detection and scientifically meaningful anomaly detection. Require expert-reviewed cases or explicit controls; measure false-positive burden, sensitivity and robustness. Do not relabel Isolation Forest OOD as discovery.
- SHAP: exact accepted tree model and ordered feature schema; test additivity, sanity, perturbation, correlated features and stability. SHAP is model attribution, not causality.
- Independent evaluation: lock untouched source/object-level test cohort; if labels come from the same catalogue, call it held-out catalogue evaluation, not independent astrophysical truth. Cross-survey claims require compatible labels and explicit selection/time-shift analysis.

## 6. DR24, QC and feature engineering

- A DR24 OID is not physical-source identity.
- Preserve native OID, filter, field, readout-channel and coordinates.
- Keep raw payload immutable and separate from derived data.
- Keep HMJD, MJD, photometric systems and uncertainties explicit.
- Separate diagnostic QC from production QC; never silently delete raw observations.
- Quantify exclusions by class, source, cadence, band and observing conditions.
- Validate feature equations against independent numerical references.
- Keep experimental 56-slot DR24 schema separate from frozen v0.2 42-feature contract.
- Resolve cross-runtime hash drift from a reproducible root cause; do not round or loosen tolerances to force a pass.
- 129 OIDs across 41 sources cannot be described as a 90-physical-source cohort.

## 7. Engineering and product findings

1. Make DR24 an explicit application source path with provenance and failure states; no silent ALeRCE fallback.
2. Workbench must execute eligible evidence operations, persist job state, recover after restart and show status. PR #427 covers source-probe lifecycle only, not benchmark execution.
3. GUI, API and batch must use one validated service pipeline.
4. Long jobs need bounded, resumable processing, checkpoints and deterministic manifests.
5. Evidence paths must be configured and portable in Windows runtime; do not expose absolute local paths.
6. Reports must derive from persisted run records.
7. Hosted installer smoke is not owner-device acceptance.
8. Proprietary product requires consistent notices, third-party rights records and written limited Park evaluation/distribution terms.
9. Preserve v0.2.0, Preview 5 and historical artifacts. Do not reconstruct or substitute the missing v0.2 production model artifact.
10. Do not commit raw survey archives or large source datasets to Git.

## 8. Park application / business evidence

Arithmetic from the submitted form:
- Materials 1,600 million IRR; services 3,900; total 5,500.
- Financing source amounts sum to 5,500.
- Four phase budgets sum to 5,500; durations sum to six months (2+1+2+1).
- Unit cost 180 and sale price 300 imply 40% gross margin before unlisted costs.
- Eight subscriptions at 300 imply annual revenue 2,400.
- SAM estimate 40,000; 2,400 / 40,000 = 6%.

Arithmetic does not verify market demand or financing. Still required:
- Quotes/invoices for hardware, cloud CPU, storage, hosting and services.
- Proof of partner contribution and investor/bank funding.
- The month-by-month worksheet grid is blank. Do not invent phase start/end assignments.
- Eight customers/contracts, 100-organization SAM assumption, willingness to pay and competitor comparisons need dated interviews, letters of interest, proposals or comparable evidence.
- Team table has two named members and several blank rows; roles, CVs, availability and work commitments need owner confirmation.
- Company registration scope and required business/e-commerce/software permissions need document/legal confirmation.
- Compare ALeRCE, SCoPe, SNAD and BTSbot by task, version and date; do not make unsupported competitor-weakness claims.

Do not invent personal, legal, market or financial facts.

## 9. Scope lock

Active Preview 6: unchanged worksheet, full functional Windows demonstrator, exact-release evidence, owner clean-machine test, Park handover and written distribution/rights review.

Not active Preview 6:
- Retired CPVS external reconstruction.
- 100,000-light-curve volume as a separate gate.
- CIN runtime implementation.
- macOS/Linux desktop packaging.
- GPU/NPU, heterogeneous compute or C++/Fortran/Rust rewrite.
- Broad Rubin/LSST, TESS, Gaia or JWST adapters.
- RAG, image CNNs, gamification and community network.

Historical CPVS evidence remains archived. Exclusion from Preview 6 does not mean scientific resolution. Revisit only with a new owner-approved scope decision or separate research track.

## 10. Internal 16-role review

This is a structured internal simulation, not external expert testimony or a human vote.

| Role | Main finding | Decision |
|---|---|---|
| Chief Scientist | Catalogue labels are not strong truth labels | Qualify labels and require independent references |
| ZTF data specialist | DR24 path is not end-to-end | Complete source-native acquisition and metadata |
| Time-domain astrophysicist | Taxonomy and ambiguity matter | Version taxonomy; retain unknown/ambiguous states |
| Time-series statistician | Cadence/errors/QC can bias results | Validate numerical behavior and selection effects |
| Astroinformatics architect | Ingestion needs lazy, resumable processing | Keep targeted access; no full archive download |
| Cross-match specialist | OID differs from physical source | Preserve identity ambiguity |
| ML scientist | StarEmbed is exploratory | Do not promote its model to production |
| Validation scientist | Held-out catalogue split is not independent truth | Predeclare object/time/source holdouts |
| Software architect | Shared pipeline and immutable manifests required | One service contract for GUI/API/batch |
| Backend engineer | Evidence execution partially wired | Finish persistent jobs and operator workflow |
| MLOps/security | CI passes while source jobs skip; rights open | Separate engineering, scientific and legal gates |
| QA/reliability | Hosted install is not Park acceptance | Clean Windows install and end-to-end test |
| Scientific UX | UI must explain source/QC/uncertainty | Show reasons and limitations |
| Product manager | Vision exceeds Park milestone | Freeze scope to worksheet |
| Documentation | Evidence and legal status must agree | Build exact-commit release dossier |
| Red team | Partial evidence can be overstated | Reject claims not tied to exact release |

Round A — Scientific: WKS-02 first. StarEmbed is faster for exploratory modelling but source lineage/rights block production approval. ALeRCE has clearer archive provenance but weak/reference labels, identity complexity and incompatible features. Decision: no cohort selected yet.

Round B — Engineering/product: finish DR24/QC/features and Workbench evidence execution before UI polish. #427/#428 must be reviewed separately; merging them is not WKS acceptance. Do not merge stale-base research PRs wholesale.

Round C — Strategy: defer CIN and multi-survey expansion until Preview 6 is accepted. Keep long-term vision as future direction, not present capability.

## 11. Dependency-aware execution plan

P0:
1. WKS-02 source qualification: rights, lineage, taxonomy, identity, ambiguity, immutable manifest, conflict/exclusion ledger and split plan.
2. WKS-01 DR24 app integration: actual installed app retrieval, native provenance and explicit failures.
3. WKS-03/04: production QC and numerical feature validation; hashes and selection-bias report.
4. WKS-414/427: operator-run evidence workflow, durable jobs and fail-closed missing-cohort state.
5. WKS-05: XGBoost/LightGBM comparison on approved cohort with immutable split/model manifests.
6. WKS-06/07: held-out calibration and measurable abstention.
7. WKS-08: distinct anomaly method and independent evaluation.
8. WKS-09: model-bound SHAP and sanity/stability report.
9. WKS-10: locked independent evaluation and leakage audit.
10. WKS-11/12/13: shared GUI/API/batch pipeline, persisted runs, reports and exports.
11. WKS-14/15: documentary crosswalk, manuals, rights and commercialization status.
12. Exact Windows installer, clean owner/Park test and legal handover.

P1: complete owner-supplied team, budget, financing, market and competitor evidence; no guessed facts.

P2, after Park: CIN MVP; additional surveys; image CNN; RAG; macOS/Linux packaging; GPU/NPU only if measured workload justifies it.

## 12. Definition of Done

Preview 6 is done only when all 15 WKS statuses are reviewed, every functional claim is PASS with exact-release evidence, the labelled cohort is approved, the data-to-model chain is reproducible, GUI/API/batch share the accepted pipeline, reports reproduce from persisted runs, required source-backed checks run rather than skip, clean target-machine acceptance is recorded, Park distribution terms and third-party rights are complete, and the owner approves publication.

Stable is a separate subsequent release decision. It needs its own release review, upgrade path, operational support/backup policy, security review and compatibility evidence.

## 13. Immediate actions

1. Focused code review of #427; it fixes source-probe lifecycle only.
2. Review #428 diagnostic workflow; do not infer 90 physical sources from 129 OIDs/41 IDs. Do not rerun expensive acquisition unless needed and explicitly budget-approved.
3. Consolidate WKS-02 evidence from #388/#389/#377/#379 into one current decision register; do not merge stale-base research PRs as a shortcut.
4. Select one source for rights/lineage review. Do not train before approval.
5. Resolve #407/#409 numerical feature drift from root cause.
6. Complete #253 and #414 as application workflows.
7. Then run model and downstream evaluation.
8. Build exact Windows candidate and perform owner-device acceptance.
9. Close Issue #293 distribution terms before publication.

## 14. Risk register

| ID | Severity | Risk | Mitigation |
|---|---|---|---|
| R-01 | CRITICAL | No approved labelled cohort | Fail-closed WKS-02 decision |
| R-02 | CRITICAL | Catalogue metrics presented as independent truth | Explicit label role and independent evaluation |
| R-03 | HIGH | OID treated as physical identity | Evidence-bearing identity groups |
| R-04 | HIGH | Time/schema semantics mixed | Separate schemas, units and adapters |
| R-05 | HIGH | OOD called anomaly | Distinct method and evaluation |
| R-06 | HIGH | StarEmbed evidence transferred to production | Bind evidence to exact accepted cohort/model |
| R-07 | HIGH | GUI/API/batch diverge | Shared pipeline and parity tests |
| R-08 | HIGH | Binary distributed without legal terms | Issue #293 and written Park license |
| R-09 | MEDIUM | Hosted Windows smoke mistaken for owner acceptance | Clean target-machine test |
| R-10 | MEDIUM | Market/funding estimates treated as verified | Obtain evidence |
| R-11 | MEDIUM | Heavy acquisition spends CI budget without resolving blocker | Run only when decision-relevant |
| R-12 | MEDIUM | Stale PRs merged into current main | Rebase and review current base first |

## 15. Audit limitations

This review used repository files, GitHub workflow metadata, issue/PR bodies and uploaded project documents available on 2026-12-18. It did not acquire new astronomy data, train a model, modify source code or publish a release. The 16-role review is simulated. Recheck current evidence before a release decision.

## 16. Final verdict

ZTF Classifier is an active scientific software prototype with real engineering progress and useful exploratory research. It is not yet a Park-accepted end-to-end scientific product.

The next critical action is not to add more algorithms. It is to approve a lawful, scientifically traceable labelled cohort and connect the validated data-to-model chain to the installed Windows product.

Preview 6 remains NO-GO. Stable remains NO-GO.
