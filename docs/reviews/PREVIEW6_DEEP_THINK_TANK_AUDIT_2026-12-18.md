# Deep Think-Tank Audit — Preview 6
Date: 2026-12-18
Repository: saeed92m/ztf-classifier
Audited main: 175ce097f19174160bfd6a670973f227b18667cd
Acceptance: AP-02-140503, WKS-01–WKS-15, under the current owner-approved scope.
Decision: Preview 6 NO-GO; Stable NO-GO
Review method: structured internal simulation of 16 expert roles, not an external 16-person panel.

## 1. Executive decision

The project has real engineering progress and useful research experiments. It does not yet have an accepted end-to-end scientific workflow in the installed Windows product.

WKS-02 is the critical dependency: no labelled cohort has passed source, rights, lineage, taxonomy, physical-identity, ambiguity and leakage-safe split approval. Therefore a Preview 6 model cannot yet be accepted. Calibration, abstention, SHAP and independent model evaluation cannot be promoted from exploratory experiments to product claims.

No WKS item is PASS in the inspected current acceptance manifest. A green CI job, skipped scientific job, installer build, UI, or documentation file is not scientific acceptance. WKS-14 is documentary-only.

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
- 100,000-light-curve volume as a separate gate.
- CIN runtime implementation.
- macOS/Linux desktop packaging.
- GPU/NPU, heterogeneous compute or C++/Fortran/Rust rewrite.
- Broad Rubin/LSST, TESS, Gaia or JWST adapters.
- RAG, image CNNs, gamification and community network.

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
4. Issue #414 / PR #427: operator-run evidence workflow, durable jobs and fail-closed missing-cohort state.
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

This review used repository files, GitHub workflow metadata, issue/PR bodies, uploaded project documents and previously generated workflow artifacts available on 2026-12-18. It did not acquire new astronomy data, train a model, modify scientific source code or publish a release. Documentation was updated only. The 16-role review is simulated. Recheck current evidence before a release decision.

## 16. Supplemental verification of existing workflow artifacts

### 16.1 Source-backed validation run

Run [50169155546](https://github.com/saeed92m/ztf-classifier/actions/runs/50169155546) completed successfully with four successful jobs:

- `scientific-validation`
- `alerce-live-evidence`
- `alerce-frozen-reference`
- `source-provenance`

The run used the exact code SHA `175ce097f19174160bfd6a670973f227b18667cd`, which was the audited main SHA. However, its branch was `ci/heavy/scientific-validation/recheck-main-20261218`, not `main`. The current package release workflow requires `head_branch == main`; therefore this run is useful source-backed evidence but is not eligible for that release gate.

Three artifacts were independently downloaded and SHA-256 checked:

| Artifact | GitHub artifact ID | ZIP SHA-256 |
|---|---:|---|
| `scientific-validation-external-source-evidence` | 17169703090 | `c66a8810ac41a6701d7a01bb8535e79a152ab31598d1d4a88eae79e722f301f5` |
| `scientific-validation-provenance` | 17169518227 | `a5bfdea3e6e34b632067fa4f5f803b8af56e7d447bc1db115303437e538eb43a` |
| `frozen-reference-evidence-alerce_reference_frozen_20200609` | 17169479299 | `a61e23d8874d12beb487881a2aed9a6ccdd76b09f5861403669ba20fdbf9c94f` |

The frozen ALeRCE archive itself was checked by the workflow against SHA-256 `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878` and MD5 `f0c8c47fb530613718a3cf0c4678a3e4`. The uploaded frozen-reference artifact contains the verification manifest, not the 1.12 GB source archive.

The 150-row live ALeRCE query is not a labelled reference set. It queries `ztf.probability` with `classifier_name=lc_classifier` and `ranking=1`; it therefore contains model predictions. It has eight predicted classes and mixes two classifier versions: 143 rows from `lc_classifier_1.1.13` and seven from `hierarchical_rf_1.1.0`. Do not use these rows as training labels or independent truth.

The accompanying DR24 source subset is object metadata, not a light-curve cohort. The source-probe artifact proves source reachability only. None of these artifacts approves WKS-02.

### 16.2 DR24 full-lightcurve diagnostic

Run [50170283708](https://github.com/saeed92m/ztf-classifier/actions/runs/50170283708) completed on the heavy diagnostic branch at code SHA `27fdff013fd235ae59f8d476ab444e7774ef37b8`. It retrieved:

- 129 DR24 OIDs in 13 batches.
- 52,347 photometric rows.
- Zero missing OIDs, zero zero-epoch OIDs and zero returned-row-count mismatches.
- Finite HMJD, magnitude and magnitude-error values for all returned rows; all magnitude errors were positive.
- 65 OIDs with filter ID 1 and 64 with filter ID 2.

This is a successful raw-acquisition and structural-QC diagnostic. It is not a production QC policy, a feature-validation result, or a model evaluation.

Important limits:

- The light-curve response does not contain `filtercode`; the filtercode/filterid mapping was not verified by this artifact.
- 6,632 of 52,347 rows have non-zero `catflags`. The diagnostic did not establish a production bit-mask policy.
- The run reports no resumed batches. Checkpoint restoration was not exercised.
- The reads were separate live requests, not one atomic source snapshot.
- The 90-entry parent-sample artifact, ID 15459359384, is no longer retrievable. The retained manifest reports 129 candidate OID rows across 41 distinct source IDs. The exact parent-to-candidate mapping cannot now be independently reconstructed. Do not infer a count of unmatched physical sources from 90 versus 41.

The full-lightcurve artifact ZIP, ID 17169918219, has SHA-256 `9e8995dcddcd36b0d846b750b723879aa230bf5c8c970c37a8c0789ed844ac28`.

## 17. Label-source and licensing review

### 17.1 ALeRCE: strongest 15-class candidate, not yet approved

The frozen ALeRCE record declares CC BY 4.0. The audit artifact 16608165253 has ZIP SHA-256 `d56bf9263cd1dfcc4762de2d24770e1af4247a3abd0b3d304ada7ddf8e103be5`. It verifies:

- 123,496 labelled rows, 123,496 unique OIDs and 15 classes.
- No blank OIDs, blank source identifiers, duplicate OID groups or conflicting class labels in the audited table.
- 11 catalogue sources.
- 117,587 unique `(source, id_source)` pairs.
- 5,699 pairs map to multiple ALeRCE OIDs; no OID maps to multiple source pairs.
- The proposed source-pair split key remains unapproved. It is a catalogue crosswalk, not proof of physical-source identity.

The class distribution is highly imbalanced. Counts include 37,901 E, 32,482 RRL, 26,168 QSO and 14,076 LPV, but only 24 SLSN, 94 SNIbc and 328 SNII. Several classes are represented by only one catalogue source. A random object split would not establish cross-catalogue generalization.

The audit identifies 32,320 rows from `GAIADR2VS`. Gaia data are distributed under CC BY-NC 3.0 IGO terms; ESA states that commercial use requires separate authorization. See the [ESA data-use terms](https://www.cosmos.esa.int/web/esdc/terms-and-conditions). The ALeRCE record's CC BY 4.0 declaration does not, by itself, resolve the upstream Gaia component's commercial rights.

Excluding those 32,320 Gaia-derived rows leaves 91,176 candidate rows and retains all 15 classes. This is a promising commercial-cohort candidate, not an approved cohort. Rights for the remaining catalogue sources, source-native identifier fidelity, taxonomy mapping and the group split still require review.

The audit recovered 31,675 Gaia identifier tokens with eight unresolved, and recovered the 1,535 Oh2015 unique tokens. It did not establish exact source-native numeric-ID fidelity. A separate 100-object positional pilot found candidates within one arcsecond for 88 objects; 85 of those had multiple OID candidates. This confirms that positional proximity alone is not a safe identity rule.

The published ALeRCE feature input has 152 features, including ten inferred external/metadata features. It has zero exact-name overlap with the frozen v0.2.0 42-feature schema. The source notebook was not independently executed, and the published split does not provide a reproducible random seed. Do not feed this feature table into the DR24-native 56-slot pipeline without a validated feature contract.

### 17.2 LEAVES and Gaia

The LEAVES DR1 record declares CC BY 4.0. However, Gaia DR3 data have separate CC BY-NC 3.0 IGO terms. Do not use Gaia-derived LEAVES records in a commercial training cohort unless ESA authorization or another valid rights basis is documented.

The existing LEAVES audit still records 81 conflicting ASASSN-V labels, 409 unparseable designations and a 30-row discrepancy between the NADC record total and the audited CSV. These records need quarantine or source-specific adjudication. The 90-entry DR24 diagnostic does not resolve these issues.

### 17.3 StarEmbed

The public StarEmbed/ZTF_40k dataset card declares MIT, and the 2026 PMLR paper describes a public ZTF DR23 dataset with expert-vetted catalogue labels. See the [dataset card](https://huggingface.co/datasets/StarEmbed/ZTF_40k) and [PMLR paper](https://proceedings.mlr.press/v306/banerjee26a.html).

The project audit still identifies an older preparation script that references DR14, while the paper and dataset card identify DR23. This is a provenance discrepancy, not proof that the published Parquet files are DR14. The source audit also does not establish the time scale or heliocentric-correction semantics. The upstream CSPVS/VizieR rights chain must be documented before commercial distribution.

StarEmbed is a seven-class variable-star benchmark. It is useful for exploratory modelling and as a possible external catalogue test for overlapping variable-star classes. It is not a replacement for the 15-class WKS-02 cohort.

### 17.4 Independent evaluation candidates

A 2026 ZTF nuclear-transient dataset reports 12,251 sources, including 6,221 catalogue-classified sources and 6,030 unclassified candidates. Its source-cited labels make it a promising external evaluation candidate for a subset of extragalactic transient classes. It does not cover all 15 classes, and its exact reuse licence and overlap with the training cohort must be checked before use. DOI: [10.5281/zenodo.21628415](https://doi.org/10.5281/zenodo.21628415).

BTSbot v10 is a bright-extragalactic-transient triage dataset with alert images and metadata. It is a different task from 15-class light-curve classification; its dataset licence was not confirmed in this audit. Do not merge its labels into the 15-class cohort.

## 18. Independent verification of StarEmbed model experiments

Three existing model artifacts were downloaded and their ZIP hashes independently verified:

| Seed | Artifact ID | ZIP SHA-256 | XGBoost test macro-F1 | LightGBM test macro-F1 |
|---:|---:|---|---:|---:|
| 42 | 15945303762 | `b0f8e5affbe65387b33fe269f0c6403e54c3be81403d0980c666696001028b39` | 0.7797 | 0.7801 |
| 43 | 15946760478 | `4453070d95b428b60a034a8aeb43b54b5958c34e089e1378e8c7bb1f8be39410` | 0.7931 | 0.7848 |
| 44 | 15946351980 | `b827f3c921bb84860b97995d293078bb590c7e6e4e95416c3c9ecf188a8cae89` | 0.7885 | 0.7838 |

Across the three model seeds, XGBoost macro-F1 is 0.7871 ± 0.0068 and LightGBM macro-F1 is 0.7829 ± 0.0025. The same publisher splits and feature schema were used; this measures model-seed variation, not dataset or source variation.

Additional findings:

- Temperature calibration produced mean top-label ECE of about 0.0078 for XGBoost and 0.0057 for LightGBM. These are exploratory results on the same held-out dataset.
- At nominal 90% split-conformal coverage, marginal test coverage is near 90%, but RRd class coverage is only 42.2–44.6% for XGBoost and 27.7–31.3% for LightGBM. Marginal coverage therefore hides severe class-conditional undercoverage.
- At an 80% target coverage, observed test coverage is about 78.3–79.8%, with selective risk about 3.6–4.5%. This is useful experimental abstention evidence, not product acceptance.
- IsolationForest OOD ROC-AUC is only 0.628–0.638. This is not sufficient evidence for a scientific anomaly-detection claim.
- XGBoost TreeSHAP global feature-rank correlation across two samples is 0.9979–0.9990, with maximum additivity error below 8.2e-6. This is global model-attribution evidence; it does not prove causal or astrophysical explanations and is not integrated into the application.

Two feature-contract issues need correction before any production reuse:

1. The 52-feature experiment contains no period or periodogram features. It uses g/r statistics and requires both bands plus at least 32 valid observations. The curation code also requires valid period metadata even though period is not a model feature. This creates a selection restriction that must be documented and tested.
2. The feature named `chi2_red` is calculated as the mean squared residual divided by measurement error, with residuals measured from the median. It is not the conventional reduced chi-square statistic. Rename it or justify and document the exact definition in a new schema version before reuse.

The seed-42 artifact's `run_manifest.json` does not contain a top-level `model_seed` field. Seed 42 is inferable from the training function's default argument and workflow invocation, but the artifact itself is less self-describing than the seed-43 and seed-44 artifacts. Future manifests must record the model seed explicitly.

These experiments remain exploratory. They do not satisfy WKS-05 through WKS-10 because the cohort is not approved, the test split is from the same dataset/source, and the results are not connected to the installed application.

## 19. Release-gate integrity findings

The release pipeline has important contract gaps:

1. The source-backed run 50169155546 was executed on a dedicated heavy branch at the main code SHA, not on branch `main`. The current package release workflow rejects it. A release-eligible source-backed run must execute on `main` at the exact release SHA.
2. The current `.github/workflows/scientific-validation.yml` uploads three artifacts: `scientific-validation-external-source-evidence`, `frozen-reference-evidence-alerce_reference_frozen_20200609` and `scientific-validation-provenance`. The package `release.yml` also attempts to download `scientific-validation-heavy`, which no current workflow uploads, and requires `ztf_star_embed.acquisition.json` and a `ztf_star_embed` directory that the current scientific workflow does not produce. This is a release-artifact contract mismatch.
3. The Windows Preview 6 publication workflow does not accept an explicit `scientific_validation_run_id`. The runtime evidence builder's `REQUIRED_WORKFLOWS` list does not include Scientific Validation. This does not bind publication to an exact source-backed run.
4. `preview6_release_evidence.py` currently has adapters for only seven of the 15 in-scope WKS claims. Eight claims have no adapter. The current builder fails closed because of these missing adapters, but several of the seven existing adapters assign PASS using partial evidence. In particular, UI-contract evidence is not a persisted scientific report, and documentation files alone do not prove commercialization or third-party rights.
5. The same module's `main()` prints `manifest["development_plan"]`, but the returned runtime manifest does not contain that key. The scope file uses `development_plan_wks`. If all claim adapters are later supplied, the manifest may be written and then the command may terminate with a KeyError.

The package release workflow is manually gated by `publish=true`, an exact release SHA and a successful Scientific Validation run on `main`. The manual gate is appropriate; the artifact contract and source-run binding must be corrected before any future release attempt.

The audit branch CI run [50180345468](https://github.com/saeed92m/ztf-classifier/actions/runs/50180345468) was cancelled. Its dependent jobs were cancelled; this is not evidence of a test failure. Rerun CI after this documentation update.

## 20. Updated execution sequence

1. Approve a WKS-02 candidate only after source-specific rights, source-native identifiers, taxonomy, conflict handling and group-split evidence are complete. The 91,176-row non-Gaia ALeRCE subset is the strongest current 15-class candidate, but it is not approved.
2. Keep ALeRCE live predictions out of the label set. Use catalogue-derived labels with explicit source and confidence tiers.
3. Rebuild and preserve the LEAVES parent sample and source-to-DR24 mapping artifact before any further cross-match claim.
4. Validate DR24 filter/time/flag semantics and feature calculations with independent numerical reference tests.
5. Train XGBoost and LightGBM only on the approved cohort, with source-grouped train/calibration/test roles and immutable manifests.
6. Evaluate calibration, abstention, anomaly detection and SHAP separately. Require class-wise and source-wise metrics.
7. Reserve a genuinely independent source for WKS-10. Use the 2026 nuclear-transient dataset only after its licence and object overlap are checked; use StarEmbed as a seven-class external benchmark only after its provenance and rights review.
8. Correct the release artifact contract and bind Windows publication to a successful source-backed validation run on the exact release SHA.
9. Re-run the exact Windows installer on the owner device and record the clean-machine/Park acceptance evidence.
10. Publish nothing until every WKS claim has accepted evidence and the owner approves the release.

## 21. Independent CPVS scientific-validation blocker

The current project directive reinstates the CPVS reconstructed-candidate versus published-reference discrepancy as a separate, highest-priority scientific-validation workstream. Issue [#170](https://github.com/saeed92m/ztf-classifier/issues/170) was reopened on 2026-12-18. This workstream is **outside** the Preview 6 WKS-01–WKS-15 denominator and does not authorize changes to the Preview 6 DR24 product path, training cohort, production selector, or frozen v0.2.0 baseline.

### Retained-artifact inventory

The retained artifact from workflow run [38635891449](https://github.com/saeed92m/ztf-classifier/actions/runs/38635891449), artifact 11935357767, was downloaded and inspected on 2026-12-18.

- ZIP size: 34,104,786 bytes; SHA-256: `346cd0a22d1490c9d3c5f6ff290ca2377e1c5458895c0c0d4b616b0708630c36`.
- Parent metadata: 781,602 rows and 781,602 unique Seq IDs; SHA-256: `3675b1274f73fcb15d47e7a780f194ef8fa335cd248c6ff53ea4f01559c86591`.
- Candidate table: 741,786 rows and 741,786 unique SourceIDs; SHA-256: `699ff34bcf8dd4b5043eed48384973cb5109fd86ca260f831a502097370238df`.
- All 741,786 candidate IDs are present in the parent Seq set; zero candidate IDs are outside that set.
- The parent metadata has no ZTF-name column. The artifact has no raw Table 4 membership list and no complete parent ZTF-name-to-Seq crosswalk.
- The g/r photometry acquisition logs are empty.
- The retained membership audit contains aggregate counts and a 25-ID candidate-only sample, not the complete published ID set.
- The artifact's reconstruction status is UNRESOLVED; both derivation and audit outcomes are failure.

The historical report records 730,184 published IDs, 730,184 intersection, 11,602 candidate-only IDs, and zero published-only IDs. The downloaded bytes do **not** contain the complete reference membership or name crosswalk needed to independently recompute those membership figures. Therefore the 11,602 discrepancy remains NOT EXPLAINED, and the historical membership counts remain NOT INDEPENDENTLY REVERIFIED by this inventory.

### Required next evidence

1. Obtain or recover the complete Table 4 published object-name list.
2. Obtain the complete Table 2 ZTF-name-to-Seq crosswalk from the same pinned source version.
3. Recover the exact candidate derivation inputs and per-candidate provenance.
4. Trace all candidates to their original source records and compare full object-level IDs.
5. Reproduce the fixed 100-object diagnostic and a predeclared 1,000-object sample from the full parent, including reference members and non-members.
6. Calculate false positives and false negatives against an explicit publisher-reference definition.
7. Perform the full object-level comparison when the exact inputs are available and the run is feasible.
8. Establish a reproducible root cause before changing code or methodology.

No new large acquisition was started. No selector, threshold, model, feature, taxonomy, or baseline was changed. Do not treat the four-field diagnostic as the publisher's proven selection rule.

## 22. Final verdict

ZTF Classifier is an active scientific software prototype with real engineering progress and useful exploratory research. It is not yet a Park-accepted end-to-end scientific product.

The next critical action is not to add more algorithms. It is to approve a lawful, scientifically traceable labelled cohort and connect the validated data-to-model chain to the installed Windows product.

Preview 6 remains NO-GO. Stable remains NO-GO.
