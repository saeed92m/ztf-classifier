# Preview 6 — Owner Execution Kickoff and Parallel Work Controls

**Record date:** 2026-12-12  
**Controlling acceptance source:** AP-02-140503 (original submitted worksheet; do not edit)  
**Delivery target:** Downloadable, installable Windows Preview 6  
**Scope:** All 15 internal traceability items WKS-01–WKS-15  
**Status:** EXECUTION AUTHORIZED; ACCEPTANCE NOT PASSED; RELEASE NO-GO  
**Planning base:** `main@57802a32b3390d39984fd112013b6ef8b0e63fbf`  
**Protected baselines:** Preview 5.5 UI/UX and v0.2.0 scientific baseline

## 1. Owner decisions carried into this execution

1. Preview 6 must demonstrate the full set of 15 worksheet claims in the installed Windows application. A Phase 1-only or feature-only demonstrator is not the final delivery.
2. After Phase 1, provide a Windows installer/build for the Owner to download, install and test on the target machine. Hosted Windows CI and GUI smoke tests do not replace this acceptance.
3. Use only free, publicly accessible data and compute resources. Do not incur paid data, hosted compute, licences or other material costs. If a free resource is insufficient, record the limit and stop that activity rather than silently switching to a paid service.
4. Keep the submitted AP-02-140503 worksheet unchanged. Its four phases are:
   - Phase 1 — 2 months: infrastructure, data acquisition and feature engineering; planned output: development environment, DR24 data access, labelled subset and feature set; stated budget: 1,500 million IRR.
   - Phase 2 — 1 month: model development and initial evaluation; planned output: XGBoost/LightGBM model and initial evaluation; stated budget: 1,200 million IRR.
   - Phase 3 — 2 months: uncertainty, anomaly and validation; planned output: calibrated confidence, abstention, anomaly score and transferability report; stated budget: 1,600 million IRR.
   - Phase 4 — 1 month: dashboard, documentation and commercialization preparation; planned output: live dashboard, documentation and software-registration dossier; stated budget: 1,200 million IRR.
   - Total stated duration: 6 months. Total stated budget: 5,500 million IRR.
   The month-by-month grid in Section 4-2 is blank. Do not invent dates, month allocations or phase overlaps. WKS-14 is documentary traceability to the four submitted phases, budgets, outputs and actual deviations. It is not a software feature.
5. Preserve Preview 5.5 and v0.2.0. Do not alter the frozen 15-class order, 42-feature contract, historical cutoff or model identity to make new data fit.
6. CPVS research is OUT OF SCOPE for Preview 6. Do not include it in this execution plan, the 15-claim acceptance ledger, the Windows build, the Park demonstration or the release gate.
7. GitHub is authoritative for source code, issues, pull requests, CI and release artifacts. Notion is the project knowledge base. Keep both records aligned.
8. No merge, release, tag, publication or external distribution is part of this kickoff. Those actions remain blocked until the complete acceptance evidence and applicable permissions are verified.

## 2. Parallel work model and conflict controls

The work is split into five coordinated lanes. Independent tasks may run in parallel. Tasks with scientific dependencies must wait for their prerequisites.

| Lane | Work | Parallel boundary | Exit evidence |
|---|---|---|---|
| A — DR24 acquisition and data quality | Pinned DR24 HATS queries; bounded sampling; source metadata; failure/missing ledgers; raw payload hashes; QC and feature numerical checks | May run with documentation, Windows packaging and source-register work. Do not alter source selection or production QC policy without evidence and review. | Reproducible source manifest, payload hashes, successful live acquisition, missing/empty/failed accounting, QC and feature validation report |
| B — Labels, taxonomy and provenance | Public-source terms; exact source revision/hashes; source-native identifiers; taxonomy mapping; conflicts/exclusions; identity ambiguity; split design | Can run with A and software hardening. No scientific training until this lane approves an eligible cohort and locked object-group splits. | Approved cohort manifest, rights/attribution record, label and exclusion ledger, identity policy, immutable split hashes |
| C — Models and scientific validation | XGBoost/LightGBM comparison; held-out calibration; uncertainty; abstention; distinct anomaly method; SHAP; independent evaluation | Model code and synthetic/contract tests may proceed in parallel. Real-cohort training waits for Lane B. Calibration waits for a selected model and locked calibration set. Independent evaluation remains untouched until protocol and test manifest are frozen. | Model/data/feature/taxonomy/split hashes; class-wise metrics; calibration and coverage-risk reports; distinct anomaly evaluation; SHAP audit; independent test report |
| D — Product and Windows application | Integrate approved data/model workflow into the frozen desktop UI; API/batch parity; reports/exports; Windows installer; clean-machine tests | Packaging and UI plumbing can proceed while A–C work, but the GUI must show unavailable states honestly. No mock prediction or fake confidence. Integrate scientific functionality only after its contract is approved. | Same accepted workflow through GUI/API/batch; installer; install/launch/uninstall logs; target-machine Owner test |
| E — Documentation, governance and release evidence | User/developer docs; model/data cards; worksheet matrix; phase crosswalk; release notes; checksums; licensing and commercialization checklist; Notion sync | Runs in parallel, but statuses must be refreshed from exact artifacts. Do not turn plans or skipped jobs into PASS. | Documentation matching the shipped build; exact-release evidence manifest; 15-claim matrix; known limitations and hashes |

### Conflict rules

- Do not let two work lanes write the same file or branch at the same time. Use separate branches and focused pull requests.
- Reuse existing PRs and issues. Do not create duplicate work for the same acceptance claim.
- Keep shared contracts versioned. A change to a schema, feature order, taxonomy, QC policy or model interface requires a regression test and an evidence update.
- Use small, bounded, free source queries. Do not pull bulk multi-terabyte archives or start unbounded jobs.
- Keep raw source data and large model artifacts out of Git. Store reproducible manifests, checksums and permitted evidence artifacts.
- A successful CI job proves only the checks it actually ran. A skipped source-backed job is NOT RUN, not PASS.
- An installed application must use real accepted data and model outputs. Fixtures and synthetic data are restricted to software tests and must be labelled as such.

## 3. WKS-01–WKS-15 acceptance ledger

The following IDs are internal traceability aliases. The submitted worksheet remains the controlling source.

| ID | Claim | Required result in the installed product | Current disposition at kickoff |
|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | Select DR24; retrieve real light curves; preserve native IDs, HMJD and photometry; show missing and failed data | PARTIAL — retrieval and checkpoint tests exist; exact source sampling and live acquisition still need acceptance evidence |
| WKS-02 | Traceable data management and labelled public data | Eligible public labels, rights, taxonomy, source IDs, conflicts, exclusions, ambiguity and object-group split manifest | BLOCKED — no approved Preview 6 labelled cohort |
| WKS-03 | Preprocessing and QC | Versioned raw-preserving QC and preprocessing with tested flag, missingness, error, cadence and edge-case rules | PARTIAL — policies remain diagnostic, not approved for production |
| WKS-04 | Scientific feature engineering | Versioned features in the product workflow with independent numeric reference checks and provenance | PARTIAL — DR24-native 56-slot schema is experimental; it is not the frozen v0.2.0 42-feature schema |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | Train/compare both models on the approved cohort; inference in the application; confusion matrix and class metrics | BLOCKED — no accepted cohort or accepted 15-class Preview 6 model |
| WKS-06 | Calibrated confidence and uncertainty | Validated held-out calibration and uncertainty tied to exact model version | NOT VERIFIED — experimental results do not establish the release claim |
| WKS-07 | Abstention | Versioned rejection rule and measured coverage-risk behavior for insufficient evidence | NOT VERIFIED end-to-end |
| WKS-08 | Anomaly detection | Distinct anomaly method and its own evaluation; not a renamed confidence or OOD score | NOT MET — current OOD experiment does not establish astrophysical anomaly detection |
| WKS-09 | Explainability / SHAP | Reproducible explanation for actual accepted model outputs, with sanity and stability checks | NOT VERIFIED on an accepted model |
| WKS-10 | Independent leakage-aware evaluation | Independent objects/sources; locked test manifest; class-wise metrics and leakage audit | BLOCKED — no approved independent evaluation cohort |
| WKS-11 | Installable Windows application and dashboard | Clean Windows install, launch and complete real workflow through GUI | PARTIAL — hosted build evidence exists, but no current owner-accepted Preview 6 installer/test |
| WKS-12 | API and batch processing | Same validated workflow via API and bounded batch; provenance and error states | PARTIAL — DR24 acquisition and API paths are not yet one accepted end-to-end model workflow |
| WKS-13 | Reports and exports | Reproducible scientific reports and machine-readable outputs from persisted runs | PARTIAL — infrastructure exists; accepted model/anomaly/explanation outputs are missing |
| WKS-14 | Four submitted phases and six-month total | Documentary crosswalk to original four phases, duration, budget, outputs and actual deviations | NOT COMPLETE — no new calendar may be invented |
| WKS-15 | Documentation and commercialization preparation | User/developer docs, model/data cards, release notes, licence and registration status, truthful limitations | PARTIAL — update and verify against the exact release build |

A claim becomes PASS only when its required behavior works in the installed application and exact-release evidence is reviewed. A planned feature, test fixture, screenshot, successful build, model metric from an unapproved cohort or green CI is not sufficient.

## 4. Verified repository checkpoint — 2026-12-12

### Repository

- Repository: `saeed92m/ztf-classifier`
- Default branch: `main`
- Main revision inspected: `57802a32b3390d39984fd112013b6ef8b0e63fbf`
- That main revision adds a documentation-only DR24 repeatability addendum to its parent. It does not represent a new scientific data or model result.
- The original Preview 5.5 UI/UX and v0.2.0 baseline remain protected.

### PR #402 — bounded DR24 retrieval and failure history

- Current head at inspection: `1095d39d5a0699c81e9774745b1d0aadef171c78`; open, Draft, unmerged.
- CI run [48793543670](https://github.com/saeed92m/ztf-classifier/actions/runs/48793543670): all 8 engineering jobs passed.
- Test suite log: **909 passed, 14 skipped, 9 warnings; 82% coverage**. JUnit/coverage artifact ID: `16526228338`; ZIP SHA-256: `678ffee2c19054ce0d5623eed7bb9f4cf59c251bfc95be0d1e9384cee197cc91`.
- CodeQL run [48793543801](https://github.com/saeed92m/ztf-classifier/actions/runs/48793543801): passed.
- Product Scope Audit [48793543705](https://github.com/saeed92m/ztf-classifier/actions/runs/48793543705): passed.
- Scientific Validation [48793543894](https://github.com/saeed92m/ztf-classifier/actions/runs/48793543894): contract job passed; the three source-backed jobs were SKIPPED on the pull-request event.
- DR24 workflow [48793543673](https://github.com/saeed92m/ztf-classifier/actions/runs/48793543673): deterministic contract tests passed; the live DR24 sample/retrieval job was SKIPPED.
- Result: strong software-contract evidence for failure-history handling; not a new live DR24 acquisition or full WKS-01 acceptance.

### PR #403 — checkpoint restore and recovery

- Current head at inspection: `5cf0bf01d97ea2c6c69395aebda0719f7e65aa15`; open, Draft, unmerged.
- Exact-head CI [48766825678](https://github.com/saeed92m/ztf-classifier/actions/runs/48766825678): all 8 engineering jobs passed.
- CodeQL [48766825698](https://github.com/saeed92m/ztf-classifier/actions/runs/48766825698) and Product Scope Audit [48766825622](https://github.com/saeed92m/ztf-classifier/actions/runs/48766825622): passed.
- Scientific Validation [48766825663](https://github.com/saeed92m/ztf-classifier/actions/runs/48766825663): contract job passed; source-backed jobs were skipped.
- Partial checkpoint recovery record [DR24_PARTIAL_CHECKPOINT_RECOVERY_2026-12-11.md](https://github.com/saeed92m/ztf-classifier/blob/test/dr24-cross-run-checkpoint-restore-harness/docs/scientific/evidence/DR24_PARTIAL_CHECKPOINT_RECOVERY_2026-12-11.md): 19 existing checkpoints were reused and one deliberately removed batch was queried once; 200/200 OIDs returned; zero missing; 21,365 rows; 20 final checkpoint files verified.
- Limitation: this verifies one missing completed-batch checkpoint recovery. It does not test a failed live batch retry. It does not establish source snapshot atomicity, source identity, a training cohort or scientific model validity.

### Current cross-cutting state

- Existing work is open in PRs #388/#389 (source IDs and rights), #367/#377/#379 (model engine and experimental model), #376/#402/#403 (DR24 acquisition/QC/recovery), #386/#387 (phase and documentation crosswalk), #399 (execution master plan), and #372 (internal 16-role review).
- Reuse and review these workstreams; do not start duplicates.
- The Windows build review recorded on Issue #158 on 2026-12-10 passed hosted-runner build, WebView2 smoke, silent install/launch/uninstall and checksums, but skipped live DR24 smoke, installer artifact upload and pre-release publication. No installer was available for Owner download from that run.
- Preview 5 remains the latest published pre-release at the last confirmed release check. Preview 5.5 is the Owner-accepted local UI baseline, not a Preview 6 acceptance result.
- Current Preview 6 overall disposition: **NO-GO**. No WKS claim is promoted to PASS by this kickoff.

## 5. Sixteen-role internal review and control decisions

This is a simulated internal review using the project's 16 defined roles. It is not evidence that 16 external specialists participated.

| Role | Current challenge | Control for this execution |
|---|---|---|
| 1. Chief Scientist / PI | Do not equate catalogue labels with astrophysical truth | Every scientific claim names its source, taxonomy, cohort and limitations |
| 2. ZTF survey-data specialist | Live DR24 acquisition was skipped in latest PR CI | Use source-backed runs and preserve exact DR24 metadata and hashes |
| 3. Variable/transient astrophysicist | No demonstrated astrophysical anomaly detector | Keep anomaly separate from OOD and classifier confidence |
| 4. Astronomical statistics / time-series specialist | Sampling and QC can bias cadence, magnitude and class representation | Quantify selection effects before approving QC and features |
| 5. Astroinformatics / big-data specialist | Multi-run source sampling is not yet fully repeatable | Separate deterministic sample construction, fixed-OID retrieval and checkpoint-resume tests |
| 6. Cross-match / catalogue specialist | Positional matches do not establish physical identity | Preserve multiple candidates, ambiguity and source-group lineage |
| 7. AI / ML scientist | Existing seven-class experiment is not the accepted 15-class model | Do not promote experimental model metrics to WKS-05 |
| 8. Benchmark / validation specialist | No approved independent test cohort exists | Freeze group/time/source splits before selection, calibration or final evaluation |
| 9. Scientific software architect | Frozen 42-feature baseline and experimental feature schemas differ | Keep model registries and contracts separate |
| 10. Backend / platform engineer | DR24 acquisition is not the accepted full model workflow | Make GUI, API and batch call the same approved application service |
| 11. MLOps / DevOps / security | A skipped source job is not a pass; release artifact is missing | Require exact-head manifests, artifact hashes and least-privilege workflows |
| 12. QA / reliability engineer | Checkpoint recovery does not test every failure path or owner machine | Add failed-batch retry and target-Windows acceptance |
| 13. Scientific UX/UI designer | UI presence does not prove a usable scientific workflow | Preserve Preview 5.5 and show true status, uncertainty and failure reasons |
| 14. Product manager | The user requires the complete worksheet in the installed app | Keep all 15 claims visible in the acceptance ledger |
| 15. Documentation specialist | Docs must match the shipped build and exact evidence | Update docs and Notion from verified release artifacts |
| 16. Independent evaluator / Red Team | No independent scientific evaluation is established | Challenge every PASS against exact artifacts and tests |

## 6. Immediate work order

1. Review and reconcile current open PRs against the controlling acceptance matrix. Identify superseded branches and exact next evidence; do not merge.
2. Close WKS-01 retrieval gaps: inspect sidecar/manifest behavior in #402, finish the relevant source-backed DR24 test through an authorized workflow path, preserve sample identity and record repeatability limits.
3. Continue WKS-02 rights, labels, source ID and conflict work. Keep ambiguous records visible. Do not approve a cohort until every required source and split rule passes.
4. Complete WKS-03 and WKS-04 raw-preserving QC and independent feature numeric checks. Keep diagnostic policies unapproved until sensitivity and edge tests pass.
5. Prepare WKS-05 using the existing group-aware engine, but do not train on an unapproved cohort. Use free CPU resources only.
6. After model acceptance, complete WKS-06/07 on separate calibration evidence; then WKS-08/09 with distinct anomaly and SHAP validation; then WKS-10 on the locked independent test cohort.
7. In parallel, continue WKS-11/12/13 product and installer work. The app must display NOT_AVAILABLE or NOT_VERIFIED where scientific functions are not accepted; never fill the interface with invented outputs.
8. Complete WKS-14/15 crosswalks, manuals, API documentation, data/model cards, licence notices and release evidence. Synchronize Notion.
9. After Phase 1 evidence is complete, prepare a Windows installer/build for the Owner. Record download URL, SHA-256, install/launch/uninstall logs and test instructions. The Owner performs final target-machine GUI acceptance.
10. Publish Preview 6 only after all applicable claims pass in the same exact release revision and the full release gate is reviewed.

## 7. Release gate

Release remains NO-GO until:
- all 15 WKS claims have reviewed status and exact-release evidence;
- each functional claim works in the installed application;
- the labelled cohort, model, feature schema, calibration, anomaly method and independent evaluation are approved and immutable;
- GUI, API, batch, report and export paths use the same validated workflow;
- exact-release CI, scientific validation, CodeQL, product-scope and Windows build checks pass, with no required source-backed job skipped;
- the Windows installer has verified hashes and a completed Owner target-machine test;
- release notes, upgrade/install instructions, limitations, licensing and applicable distribution conditions are documented.

No deadline or completion percentage is asserted by this kickoff. Completion is measured by acceptance evidence, not by elapsed time or number of open PRs.


## 8. DR24 public-release semantics and provenance boundary

The term **Public Data Release 24** must not be interpreted as **Public Survey-only observations**.

The official DR24 release notes state:
- Program ID 1 identifies Public Survey single-exposure products in g and r.
- Program IDs 2 and 3 identify Private Survey products in g, r and i that entered DR24 after the applicable proprietary period.
- DR24's Objects Table includes seed sources based on reference-image catalogs built from all observing programs.
- `ngoodobsrel` and `nobsrel` count epochs included in the DR24 released light-curve holdings. `ngoodobs` and `nobs` can include unreleased epochs from all programs.
- The collapsed metrics in the Objects Table can use unreleased epochs from all programs.

Primary source: [ZTF DR24 Release Notes, Sections 2, 3 and 10](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf).

**Execution consequence:** the current WKS-01 source target is the publicly accessible DR24 release product, not a claim that every returned observation originated in the Public Survey. The current bounded adapter records object ID, filter ID, field ID, readout-channel ID, coordinates, epoch count and native epoch data; it does not carry an explicit Program ID in its current returned-record contract. Therefore:
- Do not claim Public Survey-only provenance for this workflow.
- Preserve the DR24 release identity and every available native field/filter/epoch attribute.
- Where the survey program cannot be determined from the returned product, record it as UNKNOWN; do not infer it from filter ID.
- If the product requirement later narrows to Program ID 1 only, implement and validate a source-backed program filter before making that claim.
- Use `ngoodobsrel` as a released-data reachability filter, not as evidence that the underlying reference-catalogue metrics use only public-program observations.

This clarification does not make DR24 access non-public. It prevents a false statement about the original observing program and keeps the release lineage auditable.


## 9. ALeRCE endpoint status and labelled-data boundary

The project does **not** use a raw direct PostgreSQL connection to ALeRCE.

Verified repository contracts:
- `pyproject.toml` pins the official `alerce==2.3.1` Python client.
- The application adapter calls the client `query_objects()` method for object acquisition.
- The reference benchmark uses the TAP endpoint `https://tap.alerce.online/tap`, the `ztf` schema, a deterministic query capped at 150 rows, and `reference_only: true`.
- The current ALeRCE migration guide says that the direct database connection was frozen on 2026-07-07 and is expected to be removed around October 2026. The API and current Python client are unaffected. TAP is the recommended path for SQL-style queries. For ZTF tables, the guide says to use schema `ztf`; the ZTF tables in `alerce_tap` were not yet ready at the time of the guide.

Official migration guide: [ALeRCE — Accessing data through TAP](https://science.alerce.online/services/accessing-data-tap/).  
TAP endpoint and schema metadata: [ALeRCE TAP](https://tap.alerce.online/tap).

### Frozen ALeRCE labelled dataset

Zenodo record 4279623 is an openly accessible 1.1 GB archive. It contains the ALeRCE light-curve classifier labelled set, associated features and classifier outputs, with data through 2020-06-09. The published classifier uses 15 classes. Its labelled set was assembled from several upstream catalogues, including TNS, MILLIQUAS, Oh et al., Roma-BZCAT, SIMBAD, ASAS-SN, CRTS, LINEAR and Gaia DR2.

Sources:
- [Zenodo 4279623](https://zenodo.org/records/4279623)
- [Sánchez-Sáez et al. 2021 — Table 1 and labelled-set definition](https://doi.org/10.3847/1538-3881/abd5c1)
- [ALeRCE classifier taxonomy](https://science.alerce.online/alerce-pipeline/)

**Rights and scientific boundary:**
- The Zenodo record is open-access. This alone does not clear all upstream catalogue terms or commercial redistribution rights.
- Keep the per-source rights review in WKS-02. Do not treat the archive as a rights-cleared production training cohort until those terms are verified.
- ALeRCE live predictions remain a reference-system output, not independent ground truth.
- Do not use the historical ALeRCE output probabilities as labels for a new production model without a separate, approved scientific protocol.
- Keep the frozen 2020 benchmark separate from live ALeRCE monitoring and record exact dataset hashes and taxonomy versions for any future use.
