# Preview 6 — Park Acceptance Worksheet Evidence Matrix

- Date: 2026-11-28
- Status: **NOT READY — evidence ledger only**
- Controlling source: Park acceptance worksheet AP-02-140503, uploaded as `261007-091750-354.docx`
- Audited base revision for this update: `main@fe1b7d910b9d09f96322fe7b334b1a61c0ea7bbe`; current PR #329 head before synchronization: `1577d7a01d62c216f80091d6eecca63c75b1b68e`. Earlier evidence sections are historical unless a later addendum explicitly supersedes them.
- Delivery format: Founder-selected Windows installable GitHub pre-release
- Scope rule: This matrix maps worksheet claims only. It does not import requirements from the separate technical dossier.

This file is an evidence ledger. A requirement is not accepted because a UI exists, a test uses a fixture, a workflow is green, or a release package builds. Each claim needs working product behavior and evidence that can be inspected and reproduced.

## 1. Worksheet claims and acceptance evidence

| ID | Worksheet claim | Source | Minimum evidence required | Current status at audited revision |
|---|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | 2-4, 2-10 | Real DR24 retrieval; source-native identifiers; release/schema/query metadata; payload hashes; explicit missing/empty/failed states | **PARTIAL** — final-head Windows smoke retrieved three pinned OIDs (417 epochs total); all three source-payload SHA-256 values matched pinned expected hashes. A two-OID batch returned both OIDs with no missing IDs. No labelled DR24 cohort is connected. |
| WKS-02 | Traceable data management and labelled public data | 2-10 | Pinned public label source/version and hashes; source IDs; taxonomy and label provenance; reproducible dataset construction; processing/exclusion records; rights and reuse status | **PARTIAL** — LEAVES DR1 source bytes/hash, taxonomy and exclusion audit are recorded. The source has 81 conflicting ASASSN-V labels, 409 unparseable ASASSN-V designations and a 30-row discrepancy between the NADC record total and audited CSV. Gaia-derived rows have separate CC BY-NC terms. A training-ready labelled dataset has not yet been approved. The bounded DR24 positional pilot is additional diagnostic evidence, not a worksheet requirement to cross-match every training object to DR24. |
| WKS-03 | Preprocessing and quality control for irregular/noisy light curves | 2-6, 2-10 | Versioned time/photometry semantics; documented QC policy; missingness and exclusion ledger; tests for irregular sampling, bad errors, flags and edge cases | **PARTIAL** — `strict_clean` was exercised in the final-head live HATS smoke; unit, API and browser tests cover both `strict_clean` and `likely_usable`. Both policies remain experimental and are not production-approved. |
| WKS-04 | Scientific feature engineering | 2-6, 2-10 | Versioned feature schema; reproducible extraction from eligible DR24 curves; numerical tests; feature provenance and output hashes | **PARTIAL — PR #329** — experimental 56-slot `ztf-dr24-native-feature-v1` schema passed unit/API tests and final-head live extraction for three pinned OIDs. The live report records input and canonical output hashes. Independent numerical reference validation remains pending; this schema is not compatible with v0.2. |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | 2-6, 2-10 | Train and evaluate XGBoost and LightGBM on a pinned labelled dataset; compare class metrics and confusion matrices; use source-group-aware splits; record model/data/feature hashes | **BLOCKED** — no approved pinned labelled cohort and no DR24-trained XGBoost/LightGBM comparison are evidenced. Recovery of the original v0.2.0 artifact is a separate historical task, not a Preview 6 worksheet gate; any new model must have its own identity and lineage |
| WKS-06 | Calibrated confidence and uncertainty | 2-4, 2-6, 2-10 | Calibration fitted only on a held-out calibration split; reliability and calibration metrics; uncertainty output tied to model version | **PARTIAL / NOT VERIFIED for DR24** — calibration/conformal components exist in the v0.2 software contracts; no verified DR24 model workflow is evidenced |
| WKS-07 | Abstention when evidence is insufficient | 2-4, 2-6, 2-10 | Explicit, versioned abstention rule; measurable coverage/risk trade-off; tests for low evidence, missing features and out-of-domain inputs | **NOT VERIFIED end-to-end** — interface/diagnostic components do not prove an operational DR24 abstention workflow |
| WKS-08 | Anomaly detection | 2-4, 2-6, 2-10 | A distinct anomaly method and output; validation against a declared evaluation design; clear separation from classifier confidence and OOD scores | **NOT MET** — model documentation states that scientific anomaly evidence remains `not_evaluated`; OOD is not a substitute |
| WKS-09 | Explainability, including SHAP evaluation | 2-6, 2-7, 2-10 | SHAP computation on the accepted model/data; reproducible per-object or cohort explanations; sanity and stability checks; limitations | **NOT VERIFIED** — no end-to-end SHAP evidence is present in the inspected release evidence |
| WKS-10 | Independent, leakage-aware scientific evaluation | 2-6, 2-10 | Predeclared split by physical source identity; independent evaluation data; class-wise and aggregate metrics; calibration/abstention/anomaly results; limitations and provenance | **NOT VERIFIED** — no source-backed independent evaluation report is evidenced |
| WKS-11 | Installable application and analytical dashboard | 2-5, 2-10 | Windows installer; clean-machine install and launch; dashboard executes the accepted scientific workflow, not only raw-data viewing; user-visible failure states | **PARTIAL — PR #329** — final-head Windows installer built. Hosted runner passed frozen-app self-test, WebView2 GUI smoke, silent install, launch, uninstall, checksum and artifact upload. The installer is unsigned but checksummed. Park target-machine acceptance remains outstanding; dashboard is not the complete scientific workflow. |
| WKS-12 | API and batch processing | 2-5, 2-10 | API and batch paths invoke the same validated pipeline; authentication/error contracts; deterministic outputs and provenance | **PARTIAL** — final-head live smoke verified the single-OID feature endpoint and two-OID raw batch retrieval. The generic ALeRCE analysis and job routes still reject `dr24_native`; a validated DR24 batch-to-model path is not evidenced. |
| WKS-13 | Reports and exports | 2-5, 2-10 | Reproducible reports and machine-readable exports from persisted analysis results, including model/data provenance and limitations | **PARTIAL** — report/export infrastructure exists; full accepted model/anomaly/explainability outputs are not evidenced |
| WKS-14 | Four phases and six-month delivery plan | 4-1 | Phase outputs mapped to working artifacts and acceptance evidence; schedule and deviations recorded | **NOT COMPLETE** — phases are defined in the worksheet; completion evidence for all phase outputs is absent |
| WKS-15 | Documentation and commercialization preparation | 4-1 | User/developer documentation, limitations, reproducibility records, packaging and a documented commercialization/registration preparation status | **PARTIAL — PR #329** — DR24 feature contract, Preview 6 Quick Start/User Manual and a NO-GO release-notes draft are added; Park distribution terms and full worksheet evidence remain outstanding |

## 2. Four-phase acceptance structure

| Worksheet phase | Planned output in worksheet | Evidence required before claiming completion | Current status |
|---|---|---|---|
| Phase 1 — infrastructure, data and feature engineering (2 months) | Development environment, DR24 access, labelled subset, feature set | Reproducible DR24-to-labelled-data lineage; QC/feature manifests; numerical feature tests | **NOT COMPLETE** |
| Phase 2 — main model (1 month) | Baseline and XGBoost/LightGBM model with initial evaluation | Model artifact and manifest; split manifest; metrics; reproducible training/evaluation report | **NOT COMPLETE** |
| Phase 3 — uncertainty, anomaly and validation (2 months) | Calibrated confidence, abstention, anomaly score and transferability report | Calibration/coverage-risk results; separate anomaly evaluation; SHAP evidence; independent leakage-aware validation | **NOT COMPLETE** |
| Phase 4 — dashboard, documentation and commercialization preparation (1 month) | Live dashboard, documentation and software-registration preparation | Installed Windows app runs the accepted end-to-end workflow; API/batch/report/export evidence; user and technical documentation | **NOT COMPLETE** |

The phase durations above are copied from worksheet Section 4-1. They are not claims that the project has completed those durations or outputs.

## 3. Verified implementation boundaries

The following source files were inspected at the audited main revision:

- `src/ztf_classifier/application/observations.py` — Git blob `70de2b4b40e1046d1b59ab398eaac505385290ee`.
- `src/ztf_classifier/io/dr24_lightcurve.py` — Git blob `e789e6de1cdc6522aae5345ea37c72e68b8752ea`.
- `src/ztf_classifier/features/pipeline.py` — Git blob `7e286981c965ef3d4d55eb6eb323942d7083de97`.
- `src/ztf_classifier/preprocessing/lightcurve.py` — Git blob `aca397f34652c2420d0334135cacbf2bbc07a986`.
- `src/ztf_classifier/domain/source_identity.py` — Git blob `7469f066874169da10645dccca9ce2a8c19085d0`.
- `src/ztf_classifier/models/inference.py` — Git blob `c8358b314b079aeb0e8a4683b7e60f42edec8bfe`.
- `docs/MODEL_CARD.md` — Git blob `c6b6d9252c310d24870c33eab85d03284c4cf781`.
- `docs/DATA_CARD.md` — Git blob `1a06c78b8bd1633f986cd991aac0e0074cda31bc`.

Verified facts:

1. DR24 HATS retrieval preserves native HMJD and native photometry. PR #329 adds experimental QC policies and feature extraction on a working copy. It does not convert time, normalize photometry, group OIDs or feed model inference. The QC policies are not production-approved.
2. The v0.2 feature extractor requires `mjd`, `fid`, `mag` and `magerr`. A direct column rename from DR24 is not a validated scientific transformation.
3. The source-identity module defines identity and association contracts. It does not perform cross-matching.
4. The frozen v0.2 feature contract contains 42 features. The model card describes a 150-object, 15-class ALeRCE reference-label benchmark. It does not establish population-level performance.
5. The original production model artifact is tracked as unavailable/blocked in Issue #282. A lab-smoke artifact or interface test is not a substitute.
6. The model card explicitly states that scientific-anomaly evidence is `not_evaluated`. OOD scores must remain a separate output.

### PR #329 candidate implementation (not yet merged)

- Adds `src/ztf_classifier/features/dr24_native.py` and registers a separate `dr24_native` backend.
- Adds `POST /v1/dr24/objects/{objectid}/features` with source, release, policy, threshold, input-hash and feature-order provenance.
- Adds a DR24 Explorer feature action. The action reports `NOT_EVALUATED` and does not call a model.
- Adds unit and API tests for HMJD semantics, QC policies, single-OID identity, no ALeRCE fallback and missing-value handling.
- Adds a browser integration test for feature execution and workspace restoration.
- Extends the pinned live DR24 API smoke test to exercise the feature endpoint for three source-backed OIDs. Final-head Windows workflow run `46181039910` passed. The report records 417 epochs, three matching payload hashes, three input hashes and three canonical feature-output hashes. Classification remains `NOT_EVALUATED`.
- Builds a separate Preview 6 installer and uploads artifact `15277973645` (174,395,131 bytes). The installer SHA-256 is `13d3cc4f6141b2fcfa5200e0ee4866f985ef2235f5dfa28d7548284b96011eeb`; the report SHA-256 is `526b85bffda3fd856ac8d3768fc0b1a980005ddbe8d1691ffe0e74152bd46ca2`. Both were independently recomputed from the downloaded artifact. The build used PR merge ref `9bd42e43784733627ce28ab8a245f2d9eb07a23e`, which identifies PR head `ec649c04856d59ca59bafd9560efa1e4065cbd0a`. No tag or release is created.

### Exact-head engineering and build evidence — 2026-11-28

- PR #329 head: `ec649c04856d59ca59bafd9560efa1e4065cbd0a`.
- CI run `46181039867`: all jobs passed. The test suite reported **813 passed, 14 skipped, 9 warnings**, with **82% coverage**.
- The 14 skips were inspected from the JUnit artifact. Three modules skipped because benchmark/raw-cache artifacts were absent; seven legacy inference tests skipped because the legacy production artifact/shared inputs were unavailable; three opt-in DR24/browser tests and one opt-in Zubercal live test were not enabled in the general suite. The dedicated DR24 browser and Windows live-source workflows ran separately.
- DR24 Batch Workbench UI Contract run `46182862136`: passed. It verifies that `likely_usable` reaches the API, appears in result metadata and remains selected after workspace navigation. It also checks the selector is paired with the feature action.
- Product Scope Audit run `46182862074`: passed. CodeQL run `46182862069`: passed. Scientific Validation workflow run `46182862066`: workflow completed, but source-backed scientific jobs were skipped. This is not scientific validation.
- Windows Desktop Preview Build run `46182862146`: passed live HATS smoke, desktop runtime tests, JavaScript syntax, Ruff, one-folder build, frozen-app self-test, WebView2 GUI smoke, PDF generation, installer build, silent install/launch/uninstall, checksum and artifact upload.
- Candidate artifact: `15278452616`; size 174,436,032 bytes. Installer SHA-256: `4f65c2f67c8f452208b278b819d1f3935621271dee59d2e027d22d581320d9b4`. The artifact manifest reports `UNSIGNED_CHECKSUMMED`. The smoke report SHA-256 is `612435cae91d50436c06819164bf0212cf4bc862347090f80a914f864fa2615c`.
- The live report verifies three pinned OIDs and a two-OID batch (417 epochs). All three payload hashes match their pinned expected values. It does not establish a labelled cohort, model performance or classification. All feature results explicitly report `NOT_EVALUATED`.
- The Windows publish job was skipped. PR #329 remains Draft and open. No tag or release was created.

These checks verify engineering behavior and a hosted Windows candidate build. They do not replace the Park target-machine acceptance or the scientific acceptance gates.

## 4. Preview 6 release blockers

PR #329 adds a source-native DR24 feature-only path and a Preview 6 Windows candidate build. Exact-head engineering CI, the browser contract and hosted Windows installer workflow passed. These changes improve the evidence for WKS-01, WKS-03, WKS-04, WKS-11, WKS-12 and WKS-15. They do not satisfy the scientific model, independent evaluation, calibration, abstention, anomaly, explainability or Park acceptance gates.

These blockers must be resolved with evidence. Do not lower acceptance criteria to make a workflow green.

1. Complete verification of the source-native DR24-to-feature path. PR #329 implements a single-OID feature-only route with explicit HMJD/native-photometry semantics and provenance. Exact-head live HATS evidence, independent numerical reference checks and a production-approved QC policy remain required.
2. Qualify at least one public labelled dataset for the claimed training/evaluation use. Pin its version and hashes; record source IDs, taxonomy, label provenance, exclusions, processing and rights. A cross-match to DR24 is required only if a specific product claim asserts that a labelled training record is the same astrophysical source as a DR24 object; do not impose that join as a general WKS-02 gate.
3. Produce an evaluated classifier using a traceable dataset. Recover and authenticate the original baseline artifact if claiming `baseline_v0.2`; otherwise use a clearly new model version and lineage.
4. Implement and evaluate calibration, uncertainty and abstention on held-out data.
5. Implement a distinct scientific anomaly workflow. Do not relabel OOD as anomaly detection.
6. Execute SHAP explanations on the accepted model and validate the outputs.
7. Run independent, leakage-aware evaluation and publish a reproducible report with limitations.
8. Extend the new feature-only desktop/API path into the accepted end-to-end model workflow, batch execution, persisted results, reports and exports. PR #329 does not implement those remaining stages.
9. Complete exact-head CI, the Preview 6 Windows installer build/install/launch/uninstall, and the Park target-machine clean Windows acceptance run. Hosted Windows CI is necessary evidence but does not replace Park acceptance.
10. Resolve written Park evaluation/distribution terms before distributing a binary. Issue #293 records that proprietary ownership is approved but the limited evaluation/demo terms are not yet approved or published.
11. Verify the Preview 6 Windows installer, checksum, manuals and install/launch/uninstall on the exact PR head. PR #329 prepares a distinct Preview 6 tag, asset names and release-notes path. The release job requires explicit confirmation of all 15 worksheet claims and written Park terms. Do not publish while the release notes are marked NO-GO.

## 5. Scope decisions

- This matrix uses the Park acceptance worksheet as the controlling source. The separate technical dossier must not be silently merged into worksheet acceptance claims.
- The worksheet does not state a 100,000-light-curve minimum. Do not mark such a target as a worksheet gate.
- The worksheet does not name StarEmbed or immutable historical ALeRCE verification as specific release gates. General labelled-data and independent-evaluation requirements still apply.
- CPVS reconstruction, including the +11,602 candidate discrepancy, is excluded from the Preview 6 critical path by the Founder direction recorded in Issue #158. Its scientific status remains unresolved. Do not claim that it is fixed.
- DR24 raw retrieval alone is not evidence of successful model training, classification, calibration, anomaly detection or independent validation.
- The Windows installer is the Founder-selected delivery format. It does not reduce the scientific or product scope in the worksheet.

## 6. Release decision

**Current decision: NO-GO for Preview 6.**

Preview 6 may be published only after all applicable worksheet claims in its release notes have working end-to-end evidence, exact-head CI and Windows checks pass, clean-Windows acceptance is recorded, and the limited Park evaluation/distribution terms are approved in writing.

Preview 5 remains immutable. No Preview 6 tag, release, installer distribution or scientific PASS claim is created by this evidence matrix.


## Current PR-head verification addendum — 2026-11-28

Current PR #329 head: `fbd2403153cb92b2a9f16e21d9c46350cf309851`.

Exact-head workflows:
- CI: run `46183798481` — success.
- CodeQL: run `46183798483` — success.
- Product Scope Audit: run `46183798494` — success.
- Scientific Validation: run `46183798512` — workflow success; the immutable historical-reference, source-provenance, independent benchmark and DR24/ALeRCE source-backed jobs were skipped. These are not scientific passes.
- DR24 Batch Workbench UI Contract: run `46183798585` — success.
- Windows Desktop Preview Build: run `46183798492` — Windows runtime, bounded live DR24 smoke, installer build, silent install/launch/uninstall, checksum and artifact upload succeeded. The publish job was skipped.

Current Windows candidate artifact:
- Artifact ID: `15279600251`; size 174,459,392 bytes.
- Artifact archive SHA-256: `4dde81a17172f510faf3671aa949378b20b980ad5868405d8c9f5e8f626d1ef6`.
- Expires 2026-12-12 20:10 UTC.
- This is a temporary workflow artifact, not a GitHub Release.

The scientific disposition remains NOT VERIFIED. The DR24 feature action reports `NOT_EVALUATED`; it does not execute a classifier. No Preview 6 release is authorized by these engineering checks.

## 7. External labelled-source identity audit — 2026-11-29

This section records a source-metadata audit. It does not mark any scientific acceptance claim as passed.

### StarEmbed ZTF_40k

- The published schema identifies `sourceid` as a **Catalina Surveys DR1 (CSDR1) source identifier**, not a ZTF DR24 `objectid`.
- The dataset provides coordinates (`ra`, `dec`), seven variable-star labels, per-band light-curve arrays and the train/validation/test/anom splits.
- Therefore, direct string equality between StarEmbed `sourceid` and DR24 `objectid` is invalid as an association rule.
- A DR24 object-level association requires a documented positional/catalog cross-match, uncertainty-aware matching, ambiguity handling and retained unmatched records. This is **not required** merely to train and test a standalone model on StarEmbed's own ZTF light curves, because each StarEmbed row already carries its own within-dataset source identity and labels. The association must not be inferred from a label or approximate identifier.
- The repository manifest uses `revision: resolve_at_acquisition`. The acquisition code resolves the current Hub commit SHA and constructs all five file URLs from that immutable SHA. This is an acceptable bootstrap only when the resulting evidence manifest is retained and independently checked for the resolved commit, exact URLs, sizes and SHA-256 values before training. A mutable branch name alone is not acceptable provenance.
- The current Hugging Face dataset page displays MIT license metadata and reports 42,585 rows (560 MB). This supports the repository manifest's stated license field at the page level, but the exact dataset revision, its file inventory and any upstream component restrictions still need to be pinned and reviewed before redistribution.

### ZTF BTS cross-match catalog

- The public `hombit/ztf-bts-xmatch` catalog reports approximately 10.3k rows and includes `ZTFID`, coordinates and spectroscopic `type`, plus cross-matched catalog fields.
- Its dataset card describes the catalog as ZTF BTS cross-matched with other catalogs, but its description is incomplete (TODO). The evidence reviewed here does not establish a complete license/redistribution grant or prove a one-to-one relation between every `ZTFID` and the DR24 HATS `objectid`.
- Treat this as a candidate transient-label source only. Before use, pin its exact revision, verify license/terms, inspect all class values and missingness, resolve `ZTFID` to DR24 object identities with a documented exact/positional procedure, and retain ambiguous/unmatched cases.
- BTS selection and spectroscopic follow-up define a selected transient population. Do not interpret it as a representative sample of all DR24 sources.

### Consequence for Preview 6

- StarEmbed is a credible candidate for a **standalone ZTF variable-star benchmark**. It is not yet a DR24-linked cohort, and its raw light curves have not yet been shown to pass the project's canonical preprocessing/feature contract. BTS is a candidate transient reference cohort, subject to its own source and identity audit.
- Keep variable-star and transient datasets as separate model/evaluation domains unless a validated taxonomy and cross-domain evaluation justify combining them.
- Do not start training, fit calibration, select thresholds, or claim independent validation until immutable source pins, rights, object associations, split isolation and feature compatibility are verified.
- This audit improves the source-selection decision only. WKS-02, WKS-05, WKS-06, WKS-07, WKS-08, WKS-09 and WKS-10 remain unverified or blocked.

## 8. Corrected StarEmbed integration interpretation — 2026-11-29

The source-ID audit must not be interpreted as a requirement to cross-match StarEmbed to DR24 before any use.

- StarEmbed's own records contain ZTF multi-band light curves, within-dataset CSDR1 source IDs, coordinates, seven expert-vetted variable-star labels and the publisher-defined train/validation/test/anom splits. These fields are sufficient to define an independent, standalone ZTF light-curve benchmark without joining its IDs to DR24 HATS objectid.
- A positional/catalog cross-match is required only if a task needs to assert that a StarEmbed record and a DR24 HATS record are the same astrophysical object, or to measure overlap/leakage between those sources. Such a join must remain a separate, auditable artifact.
- The current repository contains a StarEmbed acquisition plan and a downloader that resolves the Hub revision at acquisition and records the resolved revision. This is useful for reproducible source capture. It is not, by itself, a raw-light-curve parser, canonical feature adapter, model-training pipeline, or independent classifier evaluation.
- The current dr24_native feature backend is explicitly experimental, uses a separate schema, includes only g/r (not i), and reports classification_status=NOT_EVALUATED. It is not compatible with the frozen 42-feature v0.2 model contract. A StarEmbed-trained model cannot be connected to DR24 until a shared input representation is scientifically specified and tested on both sources.
- The anom split contains publisher-defined out-of-distribution classes that are disjoint from the seven in-distribution training classes. This can support a benchmark-specific OOD detection evaluation if used only as a held-out evaluation set. It does not, by itself, establish scientific rare-event discovery or general anomaly detection across the full DR24 population.
- The next StarEmbed engineering task is therefore to implement a source-faithful parser and deterministic feature/input adapter for all four splits, verify object-level split isolation and duplicate records, pin revision and file hashes, and then evaluate a separately versioned seven-class model. DR24 transfer evaluation must be a distinct experiment with explicit feature parity and no cross-source identity assumptions.

This correction changes the recommended implementation path, not the acceptance result. No classifier, calibration, OOD detector, scientific anomaly detector or DR24 transfer result is claimed as implemented.

### Repository implementation audit — StarEmbed path

- `src/ztf_classifier/validation/adapters.py` defines a five-file acquisition plan (two train shards plus validation, test and anom).
- `src/ztf_classifier/validation/acquisition.py` resolves `resolve_at_acquisition` through the Hugging Face dataset-info API, validates that expected files exist at the resolved revision, downloads them and records acquisition evidence. This is source capture, not model training.
- `src/ztf_classifier/validation/runner.py` reads an externally prepared CSV/Parquet prediction table. It computes metrics from existing truth/prediction columns; it does not parse StarEmbed light curves, create features, fit a classifier, or generate predictions.
- The existing seven-class manifest declares StarEmbed labels and splits, but the repository has no verified end-to-end raw-StarEmbed-to-model training/inference path in the audited tree.
- The acquisition path therefore provides a reproducible starting point. It does not satisfy the model-training, inference, calibration, abstention or scientific evaluation claims by itself.
- StarEmbed provides MJD arrays, magnitude arrays, magnitude-error arrays and delta-time arrays. DR24 native extraction currently uses HMJD and native DR24 magnitudes. Time and photometry semantics must be reconciled in a new, explicit model input contract; do not silently rename MJD to HMJD or claim direct parity.


## 9. Historical current-head and founder installation update — 2026-11-29 (superseded)

> This section records an earlier PR head and is retained for audit history. Use Section 10 for the current PR head and current evidence.

This addendum supersedes earlier statements that the current exact-head CI or Windows installer checks were still running. Historical evidence above remains historical and must not be used as current-head evidence.

### Current pull-request state

- PR #329 remains open and Draft.
- Current PR #329 head: `c804b6cf78ad3054b812e30a341bc585dcc8eddf`.
- PR #332 remains open and Draft. Its current head is `438c1170038e9ef28af5bfdedf9c3f6560574592`.
- Neither PR is merged. No Preview 6 tag or GitHub Release exists.

### Exact-head engineering evidence for PR #329

- CI run [46247369649](https://github.com/saeed92m/ztf-classifier/actions/runs/46247369649): all eight jobs completed successfully — Format Check, Lint, Cumulative Lifecycle Gate, Test Suite, Runtime Smoke Tests, Build & Verify Package, Dependency Audit and CI Gate.
- Test Suite result recorded for this head: 815 passed, 14 skipped, 9 warnings; coverage 82%. Skipped tests are not passes.
- CodeQL run [46247369550](https://github.com/saeed92m/ztf-classifier/actions/runs/46247369550): success.
- Product Scope Audit run [46247369529](https://github.com/saeed92m/ztf-classifier/actions/runs/46247369529): success.
- DR24 Batch Workbench UI Contract run [46247369600](https://github.com/saeed92m/ztf-classifier/actions/runs/46247369600): success.
- Scientific Validation run [46247369522](https://github.com/saeed92m/ztf-classifier/actions/runs/46247369522): the benchmark/lifecycle contract job passed. Source-provenance acquisition, historical ALeRCE reference verification, DR24/ALeRCE source-backed evidence and other source-backed jobs were skipped. This workflow result is not scientific model validation.

### Exact-head Windows evidence for PR #329

- Windows Desktop Preview Build run [46247369564](https://github.com/saeed92m/ztf-classifier/actions/runs/46247369564): completed successfully.
- The hosted Windows job passed desktop runtime checks, JavaScript syntax, Ruff, one-folder build, frozen-app self-test, WebView2 GUI smoke, PDF generation, installer build, silent install, launch, uninstall, manifest/checksum generation and artifact upload.
- The live DR24 HATS smoke step was **SKIPPED** because the run did not receive the explicit heavy-data opt-in. The build manifest correctly records `dr24_live_smoke_status=NOT_RUN`.
- The GitHub publication job was skipped. No public release was created.
- Hosted artifact ID: `15305136630`; size: 174,460,145 bytes; archive SHA-256: `16b439861a8f75c462028da6dd92526013a0ed8bd48e6ebabcee5b2696b04ba9`; expiry: 2026-12-13 09:37 UTC.
- The extracted installer SHA-256 was independently verified as `4ef80c3ab5ffb635c78a3e933a7279fab4b6c04a1a143fa90c1b2e27e98ede91`. The installer is unsigned and checksummed. A checksum does not authenticate the publisher.

### Founder-reported installation

On 2026-11-29, the Founder reported that Preview 6 was downloaded and installed on the Founder’s laptop and that the initial experience was good.

This is user-reported installation and initial-use feedback. It is not an independently inspected test record. The Windows version/build, device configuration, installer hash checked on the device, restart, update/uninstall, data-preservation and full scientific workflow results were not supplied in that report.

Therefore:
- record the Founder’s initial installation as **USER-REPORTED PASS — INSTALL/INITIAL USE ONLY**;
- do not mark G11 or G13 PASS;
- retain the hosted Windows checks as separate CI evidence;
- complete the clean-machine workflow and data-preservation acceptance before release.

### Current scientific and product boundary

The current Preview 6 candidate provides bounded raw DR24 lookup, light-curve display, raw-preserving diagnostic QC, descriptive summaries, provenance-aware JSON export and an experimental 56-slot source-native feature action. The feature action is limited to one OID and one filter, uses an experimental QC policy, and reports `classification_status=NOT_EVALUATED`. It does not invoke a classifier.

The current candidate does not provide an accepted DR24 labelled cohort, a validated DR24 classifier, calibrated probabilities, an operational abstention policy, validated scientific anomaly detection, end-to-end SHAP explanations, or independent/temporal model evaluation. Do not show these as available capabilities or imply that the Park scientific phases are complete.

### PR #332 current-head checks

For PR #332 head `438c1170038e9ef28af5bfdedf9c3f6560574592`:
- CI run [46247932420](https://github.com/saeed92m/ztf-classifier/actions/runs/46247932420): all eight jobs passed.
- CodeQL run [46247932396](https://github.com/saeed92m/ztf-classifier/actions/runs/46247932396): success.
- Product Scope Audit run [46247932458](https://github.com/saeed92m/ztf-classifier/actions/runs/46247932458): success.
- Scientific Validation run [46247932499](https://github.com/saeed92m/ztf-classifier/actions/runs/46247932499): benchmark/lifecycle contract passed; source-backed acquisition and historical-reference jobs were skipped.
- PR #332 remains Draft and unmerged. These checks do not establish scientific validation.

### Release decision

**NO-GO remains in force.**

The Founder’s installation feedback improves desktop usability evidence. It does not close the scientific gaps. Keep both PRs Draft until their review conditions are met. Do not publish Preview 6 until every applicable worksheet claim has end-to-end evidence, the full installed workflow passes on a clean Windows system, scientific gates pass, and written Park evaluation/distribution terms are approved.


## 10. Latest exact-head verification and release decision — 2026-11-29

### Repository integration state

- Current main: `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`.
- PRs #332 (external-acquisition scope guard), #333 (DR24 metadata-only/fail-closed contract), #335 (heterogeneous-computing Phase 0 design), and #336 (Handbook/roadmap/documentation synchronization) are merged.
- PR #329 remains OPEN / DRAFT. Current head: `10aec8f79aa18855f03f8f6bbcb7738259456d6e`.
- No Preview 6 tag or GitHub Release exists.

### Exact-head engineering evidence for PR #329

- CI run [46277853378](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853378): all eight jobs passed — Format Check, Lint, Cumulative Lifecycle Gate, Test Suite, Runtime Smoke Tests, Build & Verify Package, Dependency Audit and CI Gate.
- Test Suite: **822 passed, 14 skipped, 9 warnings**. Skipped tests are not passes.
- CodeQL run [46277853331](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853331): passed.
- Product Scope Audit run [46277853342](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853342): passed.
- DR24 Batch Workbench UI Contract run [46277853368](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853368): passed.
- Scientific Validation run [46277853428](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853428): the benchmark/lifecycle contract passed. Source provenance acquisition, DR24/ALeRCE source-backed evidence and historical ALeRCE reference verification were skipped. This is not scientific model validation.

### Exact-head Windows evidence

- Windows Desktop Preview Build run [46277853468](https://github.com/saeed92m/ztf-classifier/actions/runs/46277853468): the hosted Windows job passed.
- The frozen application self-test and real WebView2 GUI smoke passed.
- The NSIS installer built. Silent install, installed-app self-test, GUI smoke, launch and uninstall passed. The test also verified that uninstall preserved user data.
- The installer checksum and build manifest were generated. The installer is **UNSIGNED_CHECKSUMMED**; checksum integrity is not publisher authentication.
- Artifact ID: `15316079760`; size: 174,472,771 bytes. Archive SHA-256: `81ae6ef9497cd8d66a5762837a5345ef3b8c789e3575f6c45dccf625a065fbad`.
- This is a temporary Actions artifact, not a GitHub Release.
- The live DR24 HATS smoke was **SKIPPED** because the run did not receive explicit `run_heavy=true`. The manifest records `dr24_live_smoke_status=NOT_RUN`.
- The GitHub publish job was skipped. No Preview 6 tag or release was created.

### Current acceptance status

The current Preview 6 candidate provides desktop packaging, a local API, raw DR24 lookup, descriptive diagnostics, provenance-aware export and experimental single-OID/single-filter feature extraction. It does **not** invoke a classifier. The feature response remains `classification_status=NOT_EVALUATED`.

The following worksheet requirements remain blocked or unverified:
- WKS-02: pinned labelled public data and source-to-DR24 identity associations.
- WKS-03/WKS-04: production-approved QC and independently validated feature semantics.
- WKS-05: accepted XGBoost/LightGBM training and evaluation. The original frozen v0.2.0 production artifact is still unavailable; a replacement must have a new identity and lineage.
- WKS-06/WKS-07: DR24 calibration, uncertainty and measurable abstention.
- WKS-08: distinct scientific anomaly method and evaluation.
- WKS-09: model-bound SHAP evidence and stability checks.
- WKS-10: independent, leakage-aware and temporal evaluation.
- WKS-11/WKS-12/WKS-13: the installed dashboard, API, batch, reports and exports do not yet execute the accepted scientific model workflow.
- WKS-14/WKS-15: four-phase outputs, complete technical documentation and commercialization preparation are not complete.

### Scope and source hierarchy

- The worksheet contains 15 mapped claims (WKS-01 to WKS-15).
- The worksheet's 15 claims (WKS-01–WKS-15) are the sole Preview 6 acceptance basis. Clean Windows target testing and written distribution terms are separate product/publication controls, not additional worksheet claims.
- Worksheet AP-02-140503 requires traceable labelled public data. It does **not** set a fixed 100,000-light-curve minimum. Do not apply a numeric threshold from another project document as a Preview 6 acceptance gate.
- Evaluate any candidate labelled source, including BTS or StarEmbed, only against WKS-02: explicit data-use rights, pinned version and hash, label provenance, identity association to DR24, ambiguity accounting and leakage-safe evaluation. Do not assume either source is approved or suitable before those checks pass.
- The currently approved data paths do not yet provide a verified, independently labelled DR24 cohort at the required scale. ALeRCE outputs remain reference-system labels, not independent astrophysical ground truth. Do not promote model-generated labels to ground truth.
- The live data workflows require explicit manual authorization. No heavy data acquisition was run for this exact-head verification.

### Release decision

**NO-GO for publishing Preview 6.**

The engineering candidate is ready for further controlled product work, not for scientific or Park acceptance. Keep PR #329 Draft and preserve the release-note NO-GO marker until all applicable worksheet claims have end-to-end evidence, the worksheet claims are supported by complete, verified evidence, the full installed workflow passes on a clean Windows target, and written Park evaluation/distribution terms are approved.

Preview 5 remains immutable. No scientific PASS, Park acceptance or public Preview 6 release is claimed.


## 11. Project Owner scope reset and current-head status — 2026-11-30

### Controlling acceptance scope

- Worksheet AP-02-140503 and its 15 mapped claims WKS-01–WKS-15 are the sole acceptance basis for Preview 6.
- The separate 100,000-light-curve target from the older technical dossier is deferred until after Preview 6. It is not a Preview 6 gate.
- CPVS reconstruction, StarEmbed research, CIN runtime, cross-platform packaging and heterogeneous-computing implementation are deferred unless a specific worksheet claim directly requires a bounded part of that work.
- WKS-02 still requires a lawful, pinned, traceable labelled public dataset, explicit label provenance and reproducible source-to-DR24 identity association. No candidate source is approved until rights and matching are verified.
- Recovery of the original v0.2.0 production artifact is not a separate Preview 6 acceptance requirement. Do not substitute it with a reconstructed model. A new model must have a distinct version and complete lineage.

### Exact-head evidence reset

- Current main: `fe1b7d910b9d09f96322fe7b334b1a61c0ea7bbe`.
- PR #329 synchronized code head: `50c58f016ecc52ae7395d537898f887cf815a65b` (merge commit parents: main `fe1b7d910b9d09f96322fe7b334b1a61c0ea7bbe` and pre-sync PR head `1577d7a01d62c216f80091d6eecca63c75b1b68e`).
- The previously reported CI run 46309046420 was executed on parent head `ca6adea340f69f607510eb70a51898f6a0886971`, not on `1577d7a01d62c216f80091d6eecca63c75b1b68e`.
- Exact-head checks on `50c58f016ecc52ae7395d537898f887cf815a65b` all completed successfully: CI 46316592621 (8/8 jobs; 824 passed, 14 skipped, 9 warnings), CodeQL 46316592592, Product Scope Audit 46316592677, DR24 UI Contract 46316592648, Scientific Validation 46316592710 and Windows Desktop Preview Build 46316592601.
- Scientific Validation passed only benchmark/lifecycle contract checks. Source provenance, immutable historical ALeRCE and DR24/ALeRCE source-backed jobs were skipped. The 14 pytest skips include 7 legacy production-inference tests (missing v1.0 artifacts/shared inputs), 3 missing benchmark/raw-input tests, 3 gated live DR24 tests and 1 gated Zubercal test. Skipped tests are not PASS.
- The Windows artifact records `dr24_live_smoke_status=NOT_RUN` and `signature_status=UNSIGNED_CHECKSUMMED`; the publish job was skipped. Hosted install/launch/uninstall is not clean Park target-machine acceptance.
- The latest PR head is `3e020966feb9aa236f6bb3796eaa2c6d6b034fb7`. All six workflows were rerun on this exact head and passed: CI `46318892347`, Windows Desktop Preview Build `46318892367`, DR24 Batch Workbench UI Contract `46318892412`, Product Scope Audit `46318892461`, CodeQL `46318892533`, Scientific Validation `46318892524`.
- Exact-head CI: 824 passed, 14 skipped, 9 warnings. The warnings include numerical edge-case warnings (degrees of freedom / invalid values), a single-label confusion-matrix warning, and a Starlette/httpx deprecation. Skipped tests are not PASS.
- Exact-head Scientific Validation: benchmark/lifecycle contract job passed; source provenance, DR24/ALeRCE source-backed evidence and immutable historical ALeRCE jobs were skipped. This is not scientific model validation.
- Exact-head Windows build and hosted install/launch/uninstall smoke passed. Live DR24 single-/multi-OID smoke was skipped; manifest records `dr24_live_smoke_status=NOT_RUN` and `signature_status=UNSIGNED_CHECKSUMMED`; publish job was skipped.
- Exact-head Windows artifact ID `15333501710`, 174,446,473 bytes, expires 2026-12-13. ZIP SHA-256 `6a3bcc76fa5301b4a6a3a2d3b9856b0374d30012add5f8edd503470954d072e5`.
- No scientific PASS, Preview 6 tag, GitHub Release or Park acceptance is claimed.

### Current blockers

WKS-02 remains unverified. WKS-03/WKS-04 remain experimental pending approved QC and independent numerical feature validation. WKS-05 through WKS-10 remain blocked or unverified for training, calibration, abstention, anomaly, SHAP and independent evaluation. WKS-11 through WKS-13 remain incomplete for the full installed scientific workflow. WKS-14/WKS-15 remain incomplete for phase evidence, documentation and commercialization preparation.

**Decision: NO-GO for Preview 6 publication until every applicable worksheet claim has end-to-end, inspectable evidence and the publication controls are confirmed.**


### Verified Windows artifact for synchronized code head

- Artifact ID 15332985438; 9 files; 174,457,255 bytes; expires 2026-12-13.
- ZIP SHA-256: `f2bf0ef1dece441f46099c81cd9126b04219adea5ab41a88eeabe8916961e570`.
- Installer SHA-256: `a6d14bd7602f60f822f30834f74c251c3870952408965a4ae4824eeec558a76c`; independently recomputed from the ZIP and matched manifest and SHA256SUMS.
- Manifest source commit `c497911c936463c2a3939df2fad3d7970f8ed6bd` is a signature-verified GitHub PR test merge commit with parents main `fe1b7d9...` and PR code head `50c58f...`; provenance is consistent.


### Latest exact-head refresh — 2026-11-30

The latest branch head `3e020966feb9aa236f6bb3796eaa2c6d6b034fb7` is documentation-only relative to the tested code head. All six exact-head workflows have now completed successfully on this latest head (run IDs listed above). The latest Windows artifact is temporary and unsigned; it is not a GitHub Release.


## 12. Latest exact-head verification — 2026-11-30

### Repository state

- Main: `fe1b7d910b9d09f96322fe7b334b1a61c0ea7bbe`.
- PR #329 head: `80fd2ce6d5bcad696593c95484c2551d62ed4b0b`.
- PR #329 remains OPEN / DRAFT. It is 123 commits ahead and 0 behind main; GitHub reports mergeable=true. Mergeability is not acceptance.
- The two commits after `3e020966feb9aa236f6bb3796eaa2c6d6b034fb7` modify only the lifecycle record and this evidence matrix. No executable source, model, data, dependency or workflow policy changed in those two commits.

### Exact-head engineering evidence

All six workflows completed successfully on exact head `80fd2ce6d5bcad696593c95484c2551d62ed4b0b`:

- CI [46323070252](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070252): all 8 jobs passed. Test Suite: **824 passed, 14 skipped, 9 warnings**; total coverage **83%**.
- CodeQL [46323070814](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070814): passed.
- Product Scope Audit [46323070261](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070261): passed.
- DR24 Batch Workbench UI Contract [46323070251](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070251): passed. This is the deterministic offline browser contract.
- Scientific Validation [46323070266](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070266): benchmark/lifecycle contract job passed. Immutable historical ALeRCE, source-provenance acquisition, and DR24/ALeRCE source-backed jobs were skipped. This is not scientific model validation.
- Windows Desktop Preview Build [46323070255](https://github.com/saeed92m/ztf-classifier/actions/runs/46323070255): hosted Windows runtime, installer, install, launch and uninstall job passed. The live DR24 single-/multi-OID smoke was skipped. The publish job was skipped.

### Artifact evidence

- Windows Actions artifact ID: `15335252023`.
- Size: 174,470,133 bytes.
- Archive SHA-256: `f193d2450abfff5544ea8c271fea4e63b83fbc12bb8b5fe306c1a933c7ddd474`.
- Expires: 2026-12-13.
- The artifact is temporary and unsigned/checksummed; it is not a GitHub Release.
- The current exact-head build did not run live DR24 acquisition. Its manifest must therefore record `dr24_live_smoke_status=NOT_RUN`. Do not carry forward earlier live-smoke results as if they were produced by this exact head.

### Acceptance disposition

- WKS-01 remains **PARTIAL**. Earlier bounded DR24 source-backed evidence exists on an earlier code head. The exact-head Windows run above did not repeat live retrieval.
- WKS-02 remains **NOT VERIFIED**. The DR24 metadata probe has no labels. LEAVES DR1 is the primary conditional candidate: NADC marks the public record CC BY 4.0, but the audited CSV has a 30-row discrepancy against the published total and 81 ASASSN-V cross-band conflicts; the ZTF component is CPVS-derived and excluded; Gaia-derived rows have a separate CC BY-NC 3.0 IGO notice; and ASAS-SN/Gaia labels are catalogue-derived rather than uniform spectroscopic truth. The non-variable sample is a control sample, not confirmed negative truth. No DR24 identity association has run. The 150-object v0.2 ALeRCE benchmark remains reference/weak labels, not independent astrophysical ground truth.
- WKS-03/WKS-04 remain **PARTIAL / EXPERIMENTAL**. The 56-slot DR24 feature schema and QC policies are not production-approved; independent numerical reference validation remains outstanding.
- WKS-05 through WKS-10 remain **BLOCKED or NOT VERIFIED** for accepted XGBoost/LightGBM training, calibration, abstention, distinct anomaly evaluation, SHAP and independent leakage-aware evaluation.
- WKS-11 through WKS-13 remain **PARTIAL** because the installed application does not execute the accepted scientific model workflow.
- WKS-14/WKS-15 remain **NOT COMPLETE / PARTIAL** for phase outputs, documentation and commercialization preparation.

### Think-tank review disposition

This is a role-based multidisciplinary review record, not a claim that 16 external people voted. The relevant seats converge on the following controls:

1. Chief Scientist, ZTF specialist, variable/transient astrophysicist and time-series statistician: do not convert the DR24 metadata probe into labels or approve experimental HMJD/native-photometry features as model inputs without independent numerical and photometric validation.
2. Astroinformatics and cross-match specialists: preserve OID/filter/field/quadrant identity; require explicit confirmed, ambiguous and unmatched association outcomes before grouping physical sources.
3. ML and benchmark-validation specialists: do not train or score against ALeRCE predictions as if they were independent truth. A reference-agreement experiment must be labelled as such and kept separate from independent scientific evaluation.
4. Architecture, backend, MLOps, QA and UX seats: keep source selection explicit, fail closed, and do not expose classification, calibrated probabilities or anomaly outputs while the model path is not validated.
5. Product, documentation and Red Team seats: retain the NO-GO release marker, publish only verified evidence, and correct stale acceptance statements before merge.

### Next controlled action

Resolve WKS-02 before dependent model work. Prioritize a rights-cleared ASAS-SN-only LEAVES subset: reconcile the official NADC CSV bytes/hash against the previously audited file; exclude the CPVS-derived ZTF component and Gaia rows unless their rights are clarified; preserve the 81 conflicting ASASSN-V IDs as ambiguous; verify label provenance; then run a bounded, reproducible DR24 OID association with confirmed, ambiguous and unmatched outcomes. A 100-object pilot is diagnostic only, not an accepted cohort. The source-by-source decision and 16-role review are recorded in [WKS-02 Label-Source Audit](WKS02_LABEL_SOURCE_AUDIT_2026-11-30.md). Do not trigger heavy external acquisition until the approved workflow's resource bounds, query limits, expected storage and retry behavior have been reviewed. Do not substitute BTS, StarEmbed, CPVS or model-generated labels without a new written scope decision.

**Release decision: NO-GO.** No Preview 6 merge, tag, public release, scientific PASS or Park acceptance is claimed.


## 13. Additional bounded source evidence — 2026-11-30

### Execution provenance and scope incident

- Run: [Scientific Validation 46367971294](https://github.com/saeed92m/ztf-classifier/actions/runs/46367971294).
- Trigger branch: `ci/heavy/preview6-wks02-leaves-match-20261130`.
- Triggering this branch unintentionally activated the repository's broad `ci/heavy/**` Scientific Validation jobs. The WKS-02 workflow was separate.
- Code version in the acquired evidence: `8fce1580b558657ad338765f89892e3b1b60143c`.
- The registry/lifecycle contract, DR24/ALeRCE source-backed evidence, source-provenance probe and immutable historical ALeRCE reference jobs all completed successfully. The run completed at 2026-11-30T06:46:18Z; no cancellation is now required.
- This run was not an approved WKS-02 dataset acquisition. Its results are retained as bounded source-reachability evidence only.

### DR24 Objects Table evidence

- Retrieved 150 unique OIDs from the DR24 Objects Table HATS secondary index.
- Query method: deterministic lexicographic first 150 OIDs, not a random or representative sample.
- All 150 rows came from one HATS partition: `Norder=3 / Dir=0 / Npix=257`.
- Returned columns: `oid`, `ra`, `dec`, `ngoodobsrel`. No class labels were returned.
- `ngoodobsrel`: 57/150 rows are zero; median 1; mean 26.13; maximum 119. A returned object row does not prove that a usable light curve exists.
- Response SHA-256: `4cc5827cd077252ceca99af587e4091e5cb5b4e7ca00a45d0d3a07bbfaaa52c7`.
- Query manifest SHA-256: `6293b2e0a47798c2ba400e78807c9123d8905f9139b387896576065a67999d4c`.
- Partition manifest SHA-256: `6e3a51185fede2660bd0d0479fc85270fcb6215e50b75c6c5d781b1341122806`.

**Disposition:** WKS-01 source reachability is demonstrated. WKS-01 remains PARTIAL because this is metadata-only retrieval from one partition; it does not demonstrate representative DR24 light-curve retrieval or installed-application acquisition.

### ALeRCE reference-system evidence

- Retrieved 150 unique OIDs from `ztf.probability`, filtered to `classifier_name='lc_classifier'` and `ranking=1`.
- Eight predicted classes appeared: Periodic-Other 53, E 25, LPV 23, YSO 20, CEP 14, RRL 11, CV/Nova 3 and SNIa 1.
- The response contains two classifier-version values: `lc_classifier_1.1.13` (143 rows) and `hierarchical_rf_1.1.0` (7 rows). This mixed-version result needs source interpretation before model/reference comparison.
- Probability range: 0.15336–0.773356; mean 0.37856; 119/150 values are below 0.5. These are reference-system outputs, not calibrated project probabilities or independent ground truth.
- Response SHA-256: `5ecdeff0edc52bd7ba920acdf2a28847aa0ed7826d48c15671b1c3db493b8e7d`.
- Query manifest SHA-256: `ffcc10bdf4e1d443e1d5d9a4ca62a6dae24686975f944a87c55d98e0717a5eb5`.
- VOTable SHA-256: `3de34ed2ae2059f6b37ff76c92775932ba43f5c1a5f748b7c508a6639e89a4ea`.

**Disposition:** ALeRCE endpoint reachability and a 150-row reference snapshot are demonstrated. This is not a labelled training cohort, not independent validation, and not a calibration result.

### Source-provenance probe

- IRSA DR24 release documentation: HTTP 200, `REACHABLE`.
- ALeRCE TAP capabilities endpoint: HTTP 200, `REACHABLE`.
- Probe SHA-256 values and retrieval timestamps are preserved in artifact `15353770176`.

**Disposition:** reachability only. It does not establish scientific validity.

### Separate WKS-02 workflow result

- Intended WKS-02 run [46367971325](https://github.com/saeed92m/ztf-classifier/actions/runs/46367971325) failed in a unit test because the fixture has seven data rows and the test expected six.
- Failure occurred before NADC download. No official LEAVES CSV was downloaded and no DR24 cone search was executed.
- The expected row count was corrected in the PR #338 branch. Heavy workflow triggers were separated into `ci/heavy/scientific-validation/**`, `ci/heavy/dr24-api/**` and `ci/heavy/wks02/**` to prevent cross-triggering.

### Frozen historical ALeRCE snapshot integrity

- Artifact: `15354045403` (`frozen-reference-evidence-alerce_reference_frozen_20200609`).
- Archive: `files_for_lc_classifier_SanchezSaez2020.tar.gz`.
- Publisher snapshot MD5: `f0c8c47fb530613718a3cf0c4678a3e4`.
- Publisher snapshot SHA-256: `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`.
- Three required members were present: `ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv`, `features_for_lc_classifier_20200609.csv`, and `labeled_set_lc_classifier_SanchezSaez_2020.csv`.
- This verifies the frozen publisher archive checksum and member inventory. It does not independently validate the model, reproduce the benchmark metrics, or establish astrophysical ground truth.

### Acceptance impact

- WKS-01: PARTIAL; source endpoint and metadata query are reachable, but no representative light-curve retrieval or installed workflow evidence.
- WKS-02: NOT VERIFIED; no LEAVES-to-DR24 OID candidate association has run.
- Model training, calibration, abstention, anomaly detection, SHAP and independent evaluation remain unverified.
- No model, label, taxonomy or acceptance criterion changed.
- No scientific PASS, Preview 6 acceptance or Park approval is claimed.


## 14. CI format-gate false pass — 2026-11-30

### Finding

- The Format Check job in PR #329 run `46368874445` and PR #338 run `46369097724` used a shallow checkout and fetched the base branch with `--depth=1`.
- Both logs report `fatal: origin/main...HEAD: no merge base`.
- Because the failing `git diff` was inside process substitution, the shell continued with an empty file list and printed `No changed Python source/test files require formatting validation.`, then exited successfully.
- Therefore those Format Check successes did **not** validate the changed Python files. Do not count them as format evidence.
- The Ruff lint command also omitted `scripts/research`, so the new WKS-02 research script was outside lint coverage.

### Corrective change

- The CI workflow now checks out full history (`fetch-depth: 0`), fetches the base branch without truncation, computes `git merge-base` explicitly, and fails if the merge base cannot be resolved.
- The format path set now includes `scripts/research/**/*.py`.
- Ruff lint now includes `scripts/research`.
- Regression test `tests/test_ci_format_scope.py` asserts these workflow requirements.
- The fix and cycle record were added to both PR #329 and supporting PR #338 branches.

**Status:** VERIFIED on exact PR #329 head `71716de1a9a14f794f0f3f7ed9b087c52804a38d` by push CI run [46426675851](https://github.com/saeed92m/ztf-classifier/actions/runs/46426675851). The corrected Format Check resolved the merge base and listed 17 changed Python files; Ruff reported all 17 already formatted. Ruff lint, lifecycle gate, full test suite and runtime smoke also passed on that same head. PR #338 independently verified the same correction on head `27bfd4daed77df94417079b92efe83389c29219c`: run [46427272767](https://github.com/saeed92m/ztf-classifier/actions/runs/46427272767) passed Format Check, Ruff lint and lifecycle gate; its full test suite was still running at this matrix update. The previous false-green Format Check runs remain invalid evidence.


## 15. WKS-02 official LEAVES and DR24 candidate association — 2026-11-30

### Official source and byte-level provenance

- NADC record: https://nadc.china-vo.org/res/r100962/?lang=en
- NADC record explicitly lists CC BY 4.0. Attribution, a licence link and an indication of changes are required.
- LEAVES DR1 is described by NADC as compiled from ASAS-SN, Gaia DR3 and ZTF DR2. It contains nine variable-star classes and a non-variable class.
- Official downloaded CSV size: 34,523,288 bytes.
- Official downloaded CSV SHA-256: `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`.
- This hash exactly matches the previously audited supplied CSV.
- Audit: 1,112,515 rows; 1,100,564 unique IDs; 13 distinct Class strings; zero null cells; zero exact duplicate rows; 81 IDs with conflicting class labels.
- The 13 Class strings comprise 10 published leaf classes and three Gaia-derived parent labels. The parent labels are not treated as additional leaf classes.
- All 81 conflicting IDs are ASASSN-V. 409 ASASSN-V identifiers could not be parsed by the strict coordinate-name parser. Both sets are excluded from the eligible sample.
- 474,813 unique ASASSN-V IDs remain eligible: one consistent class label and parseable J2000 coordinates.
- The fixed sample contains 100 IDs, seed `20261130`. It is not stratified: 55 SR, 13 EW, 12 EA, 7 ROT, 6 RRAB, 4 M and 3 RRC. Match yield from this sample is not a population-wide estimate.

### DR24 candidate-search result

- Workflow: [46380072693](https://github.com/saeed92m/ztf-classifier/actions/runs/46380072693), completed SUCCESS.
- Artifact: [15358188348](https://github.com/saeed92m/ztf-classifier/actions/runs/46380072693/artifacts/15358188348), ZIP SHA-256 `1bc8e2ed4c58acf22f86f997a16768dc69c3ea85cd8f78e7e069229256b903d7`.
- Manifest SHA-256: `a2f646cac7984d46903792673fbf9cddac7c355ea46bc594d2f913a7a53020b6`.
- Fixed sample CSV SHA-256: `524e34e348d96f7760638519285323b26ca6913d0f4d331e0441cf0c70918322`.
- Candidate CSV SHA-256: `34ce3ea2e5417ea76857ce4472a18f337df628580afef18cdc0c2ebfe3f67142`.
- Official source download, parser tests, exact hash reconciliation, 100-unique-ID guard, dependency installation, 100-source DR24 query, artifact upload and fail-closed query-error gate all passed.
- DR24 Objects Table returned 701 unique OID candidates for 64 of the 100 source IDs. 36 sources had no candidate within 10 arcsec.
- 164 candidates are within 1 arcsec; 162 of these have `ngoodobsrel > 0`. Across all 701 candidates, 121 have `ngoodobsrel = 0`.
- Candidate states: 44 sources have multiple candidates within 1 arcsec; 14 have multiple candidates in the 1–10 arcsec envelope; 5 have one candidate within 1 arcsec plus additional candidates within 10 arcsec; 1 has a single candidate within 1 arcsec; 36 have no candidate within 10 arcsec.
- No DR24 OID candidate is shared by two different source IDs in this fixed sample.
- The source-to-candidate table retains all OIDs, source IDs, source class, source bands, coordinates, separation, `ngoodobsrel`, and ambiguity indicators. No nearest-only join is applied.

### Scientific interpretation and remaining work

- **Status: PARTIAL.** This is a reproducible positional candidate association to the DR24 Objects Table, not confirmed physical identity.
- DR24 OIDs are per filter, field and quadrant. Multiple OIDs near one source may be valid survey records for the same astrophysical source. They must be grouped only with an explicit, tested rule.
- The search uses J2000 coordinates decoded from ASASSN-V designations. No proper-motion propagation was applied.
- This run did not retrieve DR24 Lightcurves rows, validate photometry/cadence, confirm physical identity, train a model, or create a complete labelled DR24 training cohort.
- The fixed sample is not stratified and is strongly weighted toward SR. Do not generalize its match rate to the full LEAVES source.
- Next: retrieve bounded Lightcurves records for the retained close candidates, inspect OID filter/field/quadrant grouping and photometric coverage, and independently adjudicate a small sample. Preserve all ambiguous and unmatched records.


## 15. DR24 API live HATS smoke — 2026-11-30

### Verified execution

- Workflow: [DR24 API Live Smoke run 46397171792](https://github.com/saeed92m/ztf-classifier/actions/runs/46397171792).
- Branch: `ci/heavy/dr24-api/preview6-live-smoke-20261130`.
- Code revision: `c8c9cb526cca0714f9b1b9a3fd772921f1050bce`, based on PR #329 head `d70974cd0d102795e5df829bca2bef9a98dd1d6b`; the only branch-specific source change adds `api/schemas.py` to the live-smoke workflow path filter.
- Result: **1 passed** in 72.71 seconds, 1 warning.
- Artifact: `dr24-api-live-smoke`, ID `15369655191`, ZIP SHA-256 `3c7db1c8d18e960462680e02441b5da6830d4d91343cb635e26a230345650239`.

### Retrieved evidence

Three single-object requests succeeded through FastAPI to IRSA ZTF DR24 Lightcurves HATS. All returned epoch counts matched the catalog counts and the predeclared payload SHA-256 values:

| OID | Filter | Epochs | Payload SHA-256 |
|---:|---|---:|---|
| 264114400013085 | g | 78 | `735ee15135670a1a28b03b76edfb394e9c0c193d528f3da56ebb593468baf2a0` |
| 264214400000912 | r | 123 | `a37f6fa2ee91009805b6fab3a5563b793cba9e84f6a82ec333bae507442c70ae` |
| 278115200026587 | g | 216 | `03d865e1ce0dc76c721eb09534f0441370c45d4fbb1fffb715e5433899d2ed5f` |

- Total retrieved epochs: **417**.
- A batch request for the first two OIDs returned both requested OIDs; no OIDs were missing.
- The source-native feature endpoint ran with `strict_clean`. It selected 71, 115 and 191 epochs, respectively, and emitted input/output hashes under feature schema `ztf-dr24-native-feature-v1`.
- Every feature response explicitly reported `classification_status=NOT_EVALUATED`.

### Acceptance interpretation

This upgrades WKS-01 evidence from metadata-only reachability to a successful, bounded API-to-HATS light-curve retrieval for three known OIDs, with payload hashes, source-native fields and a batch request. It does not yet demonstrate discovery or association for an arbitrary labelled cohort, comprehensive missing/empty/error behavior, or Park clean-machine acceptance.

The feature endpoint provides limited WKS-03/WKS-04 implementation evidence only. Its QC policy and feature schema remain experimental; no time conversion, color correction, OID grouping or model inference is performed. No classification performance is established.

**Status:** WKS-01 remains PARTIAL pending broader source/edge-state coverage and end-to-end product acceptance. WKS-03 remains PARTIAL. WKS-04 remains NOT VERIFIED for accepted model use. Preview 6 remains NO-GO.


## 16. Source-backed reference and frozen archive evidence — 2026-11-30

### Workflow execution

- Scientific Validation run: [46397171786](https://github.com/saeed92m/ztf-classifier/actions/runs/46397171786).
- Code revision: `c8c9cb526cca0714f9b1b9a3fd772921f1050bce`, based on PR #329 head `d70974cd0d102795e5df829bca2bef9a98dd1d6b).
- All four jobs passed: benchmark/lifecycle contract, source provenance, DR24/ALeRCE source-backed evidence, and immutable historical ALeRCE archive verification.
- External evidence artifact: `15368021928`, SHA-256 `f305f2adc4744ee5f9edc69f0b4b48862ce29ec54261e6b8d30d0c4329951446`.

### DR24 Objects Table metadata

- 150 unique OIDs, selected deterministically by lexicographic OID order from one HATS partition.
- Returned columns: `oid`, `ra`, `dec`, `ngoodobsrel`; no class labels or light curves.
- `ngoodobsrel`: median 1, mean 26.1267, maximum 119; 57/150 rows have zero.
- Response SHA-256: `4cc5827cd077252ceca99af587e4091e5cb5b4e7ca00a45d0d3a07bbfaaa52c7`.
- This verifies a bounded catalog metadata query only. The selection is not representative.

### ALeRCE reference predictions

- 150 unique OIDs and 8 predicted classes.
- Class distribution: Periodic-Other 53, E 25, LPV 23, YSO 20, CEP 14, RRL 11, CV/Nova 3, SNIa 1.
- Classifier versions: `lc_classifier_1.1.13` 143 rows; `hierarchical_rf_1.1.0` 7 rows.
- Probability range 0.15336–0.773356; mean 0.378558; 119/150 below 0.5.
- Response SHA-256: `5ecdeff0edc52bd7ba920acdf2a28847aa0ed7826d48c15671b1c3db493b8e7d`.
- These are live ALeRCE reference predictions, not independent ground truth and not calibrated probabilities from this project.

### Frozen historical ALeRCE archive

- Artifact: `15369421447`.
- Archive MD5: `f0c8c47fb530613718a3cf0c4678a3e4`.
- Archive SHA-256: `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`.
- All three required archive members are present.
- This verifies the publisher snapshot's bytes and member inventory only.

**Acceptance interpretation:** source-backed reachability and frozen archive integrity are now reproducible. These results do not train or validate the Preview 6 model, establish labels, calibration, abstention, anomaly detection or SHAP, or satisfy Park acceptance. WKS-01 remains PARTIAL; WKS-02 is addressed separately by the LEAVES candidate-association pilot.


## 17. Heavy workflow namespace isolation — 2026-11-30

### Finding

A push to `ci/heavy/dr24-api/preview6-live-smoke-20261130` also triggered the Scientific Validation heavy jobs because the workflow still accepted the broad `ci/heavy/**` branch pattern. Run [46397171786](https://github.com/saeed92m/ztf-classifier/actions/runs/46397171786) completed all four jobs, but the cross-trigger was not intended.

### Correction

- Scientific Validation workflow-level push branches now use only `ci/heavy/scientific-validation/**`.
- All three heavy job conditions use the exact `refs/heads/ci/heavy/scientific-validation/` prefix.
- The regression test requires three scoped job conditions and rejects the broad `refs/heads/ci/heavy/` prefix.
- The same workflow and regression test correction is present on PR #338.

**Status:** VERIFIED on PR #338 head `582cdb58cf09853cf5b3015472f14fe7b1abe344` by CI run [46424485191](https://github.com/saeed92m/ztf-classifier/actions/runs/46424485191), which passed Format, Ruff lint, lifecycle, tests, runtime smoke, package verification, dependency audit and CI gate. WKS-02 branch run [46424633726](https://github.com/saeed92m/ztf-classifier/actions/runs/46424633726) executed the WKS-02 workflow without triggering Scientific Validation. This change prevents unrelated WKS-02 and DR24 API branch pushes from starting Scientific Validation heavy acquisition.


## 15. Exact-head CI skipped-test and warning audit — 2026-11-30

PR #329 head `f708b83751644dce915ef296619f8d87f6774a2c`, CI run [46400882563](https://github.com/saeed92m/ztf-classifier/actions/runs/46400882563), completed with **826 passed, 14 skipped, 9 warnings**. Overall coverage was 83%. The test job took 126.07 seconds.

### Skipped tests — not counted as passes

- 3 benchmark/data-dependent collection skips: frozen feature/benchmark artifact or raw detection cache was not present.
- 7 production inference tests: the legacy v1.0 artifact or shared model inputs were unavailable. This is not equivalent to the recorded v0.2.0 scientific baseline. No production inference evidence is claimed from these tests.
- 4 opt-in integration skips: live DR24 HATS API smoke, browser batch UI, batch live HATS parity and live Zubercal adapter parity were not enabled.

The exact test names, reasons and impacts are recorded in `configs/process/cycles/ci-skipped-tests-20261130.json`.

### Warnings — retained for review

- 1 Starlette/httpx test-client deprecation warning.
- 2 NumPy small-sample warnings (degrees of freedom and invalid scalar division).
- 4 Astropy Lomb–Scargle false-alarm probability warnings for edge cases.
- 2 scikit-learn confusion-matrix warnings where a fold contains a single label.

These warnings did not fail CI, but must not be hidden. The numerical warnings require scientific edge-case review. The confusion-matrix warning requires fixed class-label shape. The deprecation warning is technical debt.

**Acceptance impact:** 826 executed tests passed, but the 14 skips leave benchmark, model-artifact and live-integration evidence gaps. This CI run does not establish model validation or Preview 6 scientific acceptance.


## 16. WKS-02 test-collection false green — 2026-11-30

PR #338 CI run [46417048048](https://github.com/saeed92m/ztf-classifier/actions/runs/46417048048) passed Format Check, Ruff lint and the lifecycle gate, but failed the test suite: **823 passed, 1 failed, 14 skipped, 9 warnings**.

The failure was `tests/research/test_wks02_dr24_lightcurve_probe.py::test_probe_selection_enforces_hard_maximum`. The test expected ten OIDs from one source, but the selector intentionally chooses at most two OIDs per source to preserve source diversity. The test fixture is corrected to use twenty distinct sources, one OID each. The selector policy was not weakened.

A separate workflow issue was found: the WKS-02 workflow used `unittest` to invoke a module whose tests are plain pytest functions. That command could pass while collecting zero tests. The workflow now installs pinned `pytest==9.1.1` and explicitly runs both WKS-02 test modules with `python -m pytest -q`.

The heavy WKS-02 run [46417174647](https://github.com/saeed92m/ztf-classifier/actions/runs/46417174647) started before this correction. Its preflight test step is not accepted as complete test evidence. A new heavy run is required after the current run finishes.

**Status:** test fixture and workflow corrected, not yet verified. WKS-02 remains NOT VERIFIED; no physical identity is confirmed.


## 18. WKS-02 source, OID grouping and Lightcurves evidence — 2026-11-30

### Latest verified workflow and artifact

- Workflow: [46427082638](https://github.com/saeed92m/ztf-classifier/actions/runs/46427082638), SUCCESS.
- Branch: `ci/heavy/wks02/preview6-oid-grouping-20261130`.
- Code revision: `a81288c583d96ae9bebd5ad3ef5802bc5640a037`.
- Artifact: [15384915440](https://github.com/saeed92m/ztf-classifier/actions/runs/46427082638/artifacts/15384915440).
- Artifact SHA-256: `b3f4fbf83f81d1a8a2521b3d03e6b3b505596f31c074e7197c4773eff5c3deda`.
- All workflow steps passed: deterministic tests, source download/hash, source audit, 100-source candidate search, diverse-source Lightcurves probe, same-filter OID-pair probe, both manifest validators and fail-closed gates.
- Artifact includes source audit JSON, 490-row exclusion CSV, fixed sample CSV, candidate OID CSV, diverse-source probe JSON/CSV and same-filter pair probe JSON/CSV. It excludes the source CSV and raw lightcurve rows.

### LEAVES source provenance and coverage

- NADC LEAVES DR1 record: `https://nadc.china-vo.org/res/r100962/?lang=en`; license CC BY 4.0.
- NADC describes LEAVES as combining ASAS-SN, Gaia DR3 and ZTF DR2. It reports 977,953 variable-star light curves and 134,592 non-variable light curves.
- Official label CSV: 34,523,288 bytes; SHA-256 `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`; exact match with the previously audited supplied file.
- CSV audit: 1,112,515 rows; 1,100,564 unique IDs; 13 distinct Class strings; zero null cells; zero exact duplicate rows; 81 IDs with conflicting labels.
- The NADC page's reported light-curve total is 1,112,545, which is 30 greater than the CSV row count. The cause is unresolved. Do not silently reconcile these counts.
- Namespace counts: `ASASSN-V` 475,303; `ZTFJ` 477,947; `GaiaID` 12,722; `AP` 134,592.
- The current pilot uses only ASASSN-V. The other 625,261 IDs are not yet included in the DR24 association pilot. The 100-source pilot is not representative of all LEAVES.
- The 13 class strings comprise 10 published leaf classes and three parent labels (EB, LPV, RR); the parent labels are not additional leaf classes.
- ASASSN-V: 81 conflicting IDs and 409 unparseable designations are excluded. The separate exclusion ledger has 490 rows: 81 `CONFLICTING_CLASS_LABELS` and 409 `UNPARSEABLE_COORDINATE_DESIGNATION`. All records retain source ID, namespace, reason, classes, bands and source row count.
- Eligible ASASSN-V IDs: 474,813. Fixed sample: 100 IDs, seed `20261130`; not stratified.

### DR24 Objects Table candidate search

- 701 unique OIDs for 64/100 source IDs; 36 had no candidate within 10 arcsec.
- 164 OID rows lie within 1 arcsec across 50 source IDs: 6 have one OID, 44 have multiple OID records.
- Of the 44 multi-OID source IDs, 24 include two filter codes, 14 include three filter codes, and 6 have multiple OIDs in one filter.
- Filter counts among the 164 rows: 83 `zg`, 65 `zr`, 16 `zi`.
- No OID candidate was shared by two different source IDs in this fixed sample.

### Diverse-source Lightcurves probe

- Requested 10 OIDs; returned 10; missing 0; query errors 0.
- Filter distribution: 7 `zg`, 3 `zr`.
- Total epochs: 3,668; 3,096 have `catflags=0`; 572 have non-zero `catflags`.
- Retrieved epoch counts match Objects Table metadata for all 10 OIDs.
- All epochs have finite HMJD, finite magnitude and positive finite magnitude error.
- Maximum source-designation-to-lightcurve-position separation: 0.9806 arcsec.
- Per-OID raw payload SHA-256 values are retained in the manifest; raw rows are not included.

### Same-filter OID-pair grouping probe

- Requested 10 OIDs for five sources (two `zg` OIDs per source); returned 10; missing 0; query errors 0.
- All five pairs have different field IDs and readout-channel IDs:
  - J000619.30-033036.7 (RRC): 396/24 vs 1389/59; pair separation 0.0537 arcsec.
  - J020329.02-061735.8 (RRAB): 349/60 vs 400/7; 0.0343 arcsec.
  - J041715.98+665756.8 (M): 836/4 vs 1843/41; 0.1332 arcsec.
  - J043105.11-192843.4 (ROT): 303/1 vs 1296/44; 0.0707 arcsec.
  - J060049.34-073904.6 (SR): 357/54 vs 1402/26; 0.0341 arcsec.
- Pair-probe epochs: 3,189; 2,834 have `catflags=0`; 355 have non-zero `catflags`.
- Each OID's good-epoch count matches Objects Table `ngoodobsrel`.
- Maximum separation of the ten individual lightcurve positions from the J2000 source designations: 0.4034 arcsec.

IRSA documents that ZTF objects are defined per filter, field and quadrant. A single astrophysical source can map to multiple OIDs across filters and field/quadrant boundaries. The five same-filter pairs have different field IDs and readout channels and very close positions. This supports the interpretation that multiple OID records are often repeated survey representations of the same sky source, not separate astrophysical sources.

### Scientific interpretation and remaining limits

**WKS-02 status: PARTIAL.** The evidence verifies a reproducible public source download, hash reconciliation, source audit, explicit exclusions, fixed-sample positional candidate search, bounded DR24 Lightcurves retrieval and a same-filter OID grouping diagnostic.

The manifests explicitly retain `identity_confirmed=false`. The sample is non-stratified and covers only ASASSN-V. No proper-motion propagation or Gaia/TNS/spectroscopic adjudication was performed. Close positions and different field/quadrant OIDs do not independently confirm physical identity. The other LEAVES namespaces are not yet cross-matched. No complete labelled DR24 cohort, model training, evaluation, calibration, abstention, anomaly evaluation, SHAP or independent validation is established.

Sources:
- NADC LEAVES DR1 record: `https://nadc.china-vo.org/res/r100962/?lang=en`
- IRSA ZTF DR24 Lightcurves HATS tutorial: `https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/`
- ZTF DR24 release notes: `https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf`



## Think Tank Session 16 — claim-specific validation decision — 2026-12-01

**Decision:** Preview 6 requires claim-specific scientific and product validation for WKS-01–WKS-15. It does not require completion of all scientific research in the wider project. This decision follows the official worksheet AP-02-140503, especially Section 2-10, which states that capabilities not yet implemented or validated remain development-plan items and must not be presented as confirmed capabilities before successful testing.

**Governance:** The 16-seat review was conducted as simulated specialist perspectives using the project Think Tank charter. It is not a meeting or sign-off by 16 external experts. The Project Owner retains final authority.

### Review conclusions

1. A successful CI workflow, UI control, fixture test, data retrieval or installer build does not by itself prove scientific behavior.
2. Each worksheet claim requires evidence that matches the claim, from the working product, with reproducible tests and provenance.
3. Preserve v0.2.0, Preview 5, the frozen 42-feature contract and existing class order. Any new Preview 6 model requires separate model identity and lineage.
4. Positional source association and light-curve retrieval do not prove physical identity.
5. The current DR24 feature-only action reports NOT_EVALUATED; it is not a classifier.
6. Skipped scientific jobs are NOT RUN / NOT VERIFIED, never PASS.
7. Do not add acceptance gates from the separate technical dossier or future roadmap unless they directly map to the worksheet or are strictly required for secure, reproducible, installable and usable Windows delivery.
8. No Preview 6 release based on CI alone. End-to-end installed workflow, clean Windows acceptance, release materials and written Park evaluation/distribution terms remain required.

### Sixteen specialist perspectives

- Chief Scientist: scientific claims must match demonstrated results; no discovery or accuracy overclaims.
- ZTF data specialist: pin release/query metadata, source-native identifiers, hashes and explicit retrieval failure states.
- Variable/transient astrophysicist: catalogue labels are not automatically physical truth; preserve ambiguous cases.
- Astrostatistics/time-series specialist: validate irregular sampling, flags, errors and time semantics.
- Astroinformatics/data engineer: preserve source versions, schemas, hashes, row/object grain and exclusion ledgers.
- Cross-match specialist: positional matches are candidates, not confirmed identities.
- ML scientist: WKS-05 requires actual XGBoost and LightGBM training/evaluation, not feature extraction alone.
- Scientific validation specialist: use source-group-aware splits and independent evaluation; preserve v0.2.0.
- Software architect: keep DR24-native experimental features separate from the frozen v0.2 contract.
- Backend engineer: API and batch must use the same validated pipeline and deterministic provenance.
- MLOps/security specialist: CI is engineering evidence; skipped scientific jobs are not passes.
- QA/reliability specialist: hosted Windows smoke does not replace target-machine acceptance.
- Scientific UX specialist: dashboard must expose scientific results, uncertainty and failure states.
- Product specialist: describe Preview 6 as experimental; do not imply production proof.
- Documentation specialist: synchronize manuals, model/data lineage, limitations and release notes.
- Independent Red Team: challenge each PASS with artifact, test, exact revision and reproducible command.

### Claim-level execution order

| Work package | Claims | Required work |
|---|---|---|
| A — source/data foundation | WKS-01, WKS-02 | Complete eligible label-source qualification and source-to-DR24 association; preserve exclusions and unmatched/ambiguous records. |
| B — preprocessing/features | WKS-03, WKS-04 | Approve QC policy; test edge cases; independently validate DR24 feature numerics and provenance. |
| C — model | WKS-05 | Train and compare XGBoost and LightGBM on a pinned eligible labelled cohort; record model/data/feature/split hashes and class-wise metrics. |
| D — model behavior | WKS-06–WKS-10 | Validate calibration, uncertainty, abstention, distinct anomaly detection, SHAP and independent leakage-aware evaluation. |
| E — product integration | WKS-11–WKS-13 | Integrate the accepted pipeline into the Windows app/dashboard, API/batch and reproducible reports/exports. |
| F — delivery | WKS-14, WKS-15 | Map four phase outputs to evidence; synchronize documentation, release materials and commercialization preparation. |

Work packages may run in parallel only where upstream interfaces and data contracts are stable. WKS-03/04 numerical and QC test preparation can proceed while WKS-02 is being completed. Do not claim downstream scientific acceptance before upstream evidence exists.

### Updated exact-head evidence snapshot — 2026-12-01

- PR #329 head: `6c78c5b42ff847eaf20d4b06af293505b6a9fb67`, open and Draft.
- PR #329 CI, CodeQL, Product Scope Audit, DR24 UI contract and hosted Windows build succeeded on that head.
- Windows runtime, installer build, silent install, launch and uninstall passed on the hosted runner. Artifact SHA-256: `5a71972091f851000ff83d7438516583f77db8997109eb7b47c1f125bbcf7a68`.
- PR #329 Scientific Validation ran only benchmark/lifecycle contract tests. Historical-reference, source-provenance and source-backed DR24/ALeRCE jobs were skipped. This is not scientific model validation.
- PR #338 head: `09c38a7c4f0d465a975da5035b6e229ff8ed7231`, open and Draft; its CI and CodeQL succeeded.
- Latest WKS-02 stratified pilot: 90 sources; 47 with DR24 positional candidates; 470 candidate OIDs; 41 sources have a candidate within 1 arcsec; 47 within 10 arcsec; 43 have no candidate within 10 arcsec. This remains a bounded association pilot, not accepted physical identity or a complete training cohort.
- No Preview 6 tag or release exists. Preview 5 remains the latest published preview.

**Disposition:** NO-GO. Continue only the WKS-mapped work above. Do not merge or publish until the acceptance evidence and distribution requirements are met.


## Exact-head verification — 2026-12-01

This addendum records the latest inspected GitHub Actions evidence for PR #329. It does not change any worksheet acceptance criterion or claim a scientific PASS.

- PR #329 head: `7f8e1190d85c267c8fde028becc7aba591b50212`; PR remains OPEN / DRAFT.
- CI run [46603263832](https://github.com/saeed92m/ztf-classifier/actions/runs/46603263832): all 8 jobs passed — Format Check, Lint, Cumulative Lifecycle Gate, Test Suite, Runtime Smoke Tests, Build & Verify Package, Dependency Audit and CI Gate.
- CodeQL run [46603263863](https://github.com/saeed92m/ztf-classifier/actions/runs/46603263863): passed.
- Product Scope Audit run [46603263897](https://github.com/saeed92m/ztf-classifier/actions/runs/46603263897): passed.
- DR24 Batch Workbench UI Contract run [46603264023](https://github.com/saeed92m/ztf-classifier/actions/runs/46603264023): passed.
- Scientific Validation run [46603263821](https://github.com/saeed92m/ztf-classifier/actions/runs/46603263821): benchmark and cumulative lifecycle contract job passed. The following jobs were skipped: immutable historical ALeRCE reference, source provenance acquisition/scientific gate readiness, and DR24/ALeRCE source-backed evidence. These skipped jobs are NOT RUN / NOT VERIFIED. This workflow is not a scientific model-validation PASS.
- Windows Desktop Preview Build run [46603263910](https://github.com/saeed92m/ztf-classifier/actions/runs/46603263910): Windows runtime, installer, frozen application self-test, WebView2 GUI smoke, silent install/launch/uninstall, checksum and artifact upload passed. The bounded live DR24 single-/multi-OID smoke and GitHub pre-release publication jobs were skipped.
- Windows artifact ID: `15464409524`; size 174,445,603 bytes; archive SHA-256 `f9c5d2cfa14d3dbc04b00b907cadbe99762deec4891ef91f5ddbe73eed9b5837`; expires 2026-12-15 08:13 UTC. This is a temporary workflow artifact, not a GitHub Release.
- Current disposition remains **NO-GO**. The latest run does not close WKS-02, WKS-05–WKS-10, full end-to-end WKS-11–WKS-13, or the four phase outputs in WKS-14. WKS-01/WKS-03/WKS-04 still require the bounded live source evidence and/or independent numerical validation identified above. Park clean-machine acceptance and written evaluation/distribution terms remain outstanding.

## Worksheet-only release-gate correction — 2026-12-01

The Preview 6 Windows publication workflow previously required a successful same-commit Scientific Validation run and downloaded generic DR24/ALeRCE source evidence plus the frozen historical ALeRCE reference. The controlling worksheet AP-02-140503 does not identify the frozen historical ALeRCE reference as a Preview 6 acceptance claim. Requiring it in the Windows publish job imported an unrelated historical-validation requirement into the worksheet release path.

The release job now validates `docs/acceptance/PREVIEW6_ACCEPTANCE_EVIDENCE_MANIFEST.json` directly. The validator requires:
- exactly WKS-01 through WKS-15;
- every claim status to be `PASS`;
- at least one evidence record per claim;
- a non-empty evidence reference;
- a lowercase 64-character SHA-256 digest; and
- an evidence source revision equal to the exact release commit.

The bounded live DR24 smoke remains required for WKS-01. Manual Park acceptance, written distribution terms and third-party rights confirmation remain explicit publication conditions. The Preview 6 release notes remain `DRAFT — NO-GO`.

The new manifest records the inspected current states. It deliberately marks no WKS claim as `PASS`. Therefore the release gate remains closed. This change corrects the release criteria; it does not complete the scientific or product work.

The separate historical ALeRCE reference and broader scientific validation work remain preserved as independent project records. They are not deleted or declared invalid. They are simply not additional Preview 6 worksheet gates.

**Validation status:** PENDING exact-head CI and regression checks. No merge, tag, release or distribution is authorized.


## Worksheet wording clarification — labelled training data and DR24 association — 2026-12-01

A direct re-read of worksheet Section 2-10 (pages 5–6) shows that the proposal uses public labelled datasets for model training and requires dataset versions, object identifiers, label provenance and processing history to be recorded. It separately identifies ZTF DR24 as the primary observation-data input. The worksheet does **not** explicitly require every labelled training record to be positionally or physically cross-matched to a DR24 HATS OID.

Therefore:
- WKS-01 remains responsible for real ZTF DR24 ingestion and source provenance.
- WKS-02 is responsible for a traceable, pinned, rights-qualified public labelled dataset and reproducible dataset construction.
- A DR24 cross-match is required only when a specific claim asserts identity or overlap between a labelled source record and a DR24 object. Positional candidates alone never prove physical identity.
- StarEmbed may be assessed as a standalone labelled ZTF light-curve dataset for WKS-02/WKS-05 if its revision, data integrity, taxonomy, split isolation, time semantics and rights are verified. It does not become a DR24 catalogue by doing so.
- LEAVES remains a candidate source. Its 81 conflicting labels, 409 unparseable ASASSN-V identifiers, 30-row source-record discrepancy and separate Gaia-derived rights terms must remain explicit. No automatic label resolution or rights assumption is allowed.

This correction removes an acceptance condition that was not stated in the worksheet. It does not approve any dataset or change the current WKS-02 status, which remains PARTIAL.


## Additional Preview 6 execution evidence — 2026-12-01

This addendum corrects earlier wording that described the DR24 smoke as a final-head Windows smoke. The two successful runs below are separate. Neither is a public release or a same-commit release acceptance.

### WKS-01, WKS-03, WKS-04 and WKS-12 — bounded live DR24 API smoke

- Workflow: [DR24 API Live Smoke run 46612455928](https://github.com/saeed92m/ztf-classifier/actions/runs/46612455928)
- Event/branch: push on `ci/heavy/dr24-live-smoke/preview6-wks01-20261201`
- Tested source commit: `b32ee26bded9006b44cd0c412205874e46b3b06d`
- Result: PASS for this bounded API smoke.
- Three pinned OIDs were retrieved.
- Total returned epochs: 417.
- Two-OID batch request returned both OIDs.
- All three raw payload SHA-256 values matched the pinned expected values.
- DR24-native feature extraction ran with `strict_clean`.
- Classification status for all three OIDs: `NOT_EVALUATED`.
- Artifact ID: `15468479344`; archive SHA-256: `e1803eb4f1ff31ba0db20cecc289801cfb76405acf65a028e9100213882569fb`.
- Report SHA-256: `6bb2f70d2829b90c96a2aef59b6ee2b37d0e9542e7e0e3ae54dfc4a888590b07`.

This proves bounded live acquisition, provenance hashing, two-OID batch retrieval and feature extraction. It does not prove full-catalogue ingestion, model classification or scientific accuracy. The tested commit is not the Windows build commit or a release commit.

### WKS-11, WKS-13 and WKS-15 — Windows Preview 6 packaging

- Workflow: [Windows Desktop Preview Build run 46612333388](https://github.com/saeed92m/ztf-classifier/actions/runs/46612333388)
- PR head: `51f3459a02eb1e2f3316eecccafb6a4f0385a17f`
- Checked-out PR merge ref in the build manifest: `c3af0f123caaf1da25df201d04b129caef97885a`
- Result: Windows runtime, frozen self-test, WebView2 GUI smoke, installer build, silent install, launch and uninstall all PASS.
- Desktop version: `0.1.0-preview.6`; Python package version: `1.0.1`.
- Installer: `ZTFClassifier-0.1.0-preview.6-Setup.exe`.
- Installer SHA-256: `89bbdbda2f3185ccfcd2cc00bbd849bd983bf19068a4596f60e6195918e53fd0`.
- Artifact ID: `15469054938`; size: 174,463,117 bytes; archive SHA-256: `393b7defc6abde463ba9bfc95941ecdd512eff6bf767e6e0de41780d26368771`.
- Signature status: `UNSIGNED_CHECKSUMMED`.
- User Manual and Quick Start PDFs are included.
- The Windows build's embedded live DR24 smoke is `NOT_RUN`; the separate API smoke above does not change that field.
- This is a temporary workflow artifact, not a GitHub Release. It expires 2026-12-15 09:12 UTC.

### Current gate disposition

The PR remains OPEN / DRAFT. The ordinary CI test suite still fails because one regression assertion refers to the previous Windows workflow's Scientific Validation artifact-download step, which the worksheet-only release-gate correction removed. The assertion is removed in this commit. Exact-head CI and Windows build must run again.

WKS-01, WKS-03, WKS-04, WKS-11, WKS-12, WKS-13 and WKS-15 remain PARTIAL. No model classification, calibration, abstention, anomaly detection, SHAP or independent model evaluation has been demonstrated. No WKS claim is marked PASS. Preview 6 remains NO-GO.


## Exact-head verification and source audit refresh — 2026-12-01

This update records completed checks after the previous matrix snapshot. It does not mark any worksheet claim PASS.

### PR #329 — exact candidate build and engineering checks

- PR head: `543d20906f38e8b7a9645a1b197def2bfb6afa0a`; PR remains OPEN / DRAFT.
- CI run [46614692211](https://github.com/saeed92m/ztf-classifier/actions/runs/46614692211): all 8 jobs passed. Test Suite: 831 passed, 14 skipped, 9 warnings; coverage 83%. The skips remain NOT RUN / NOT VERIFIED.
- CodeQL [46614691991](https://github.com/saeed92m/ztf-classifier/actions/runs/46614691991): passed.
- Product Scope Audit [46614691879](https://github.com/saeed92m/ztf-classifier/actions/runs/46614691879): passed.
- DR24 Batch Workbench UI Contract [46614691875](https://github.com/saeed92m/ztf-classifier/actions/runs/46614691875): passed.
- Scientific Validation [46614691868](https://github.com/saeed92m/ztf-classifier/actions/runs/46614691868): workflow conclusion success; source-backed validation jobs were skipped. This is not a scientific model-validation PASS.
- Windows Desktop Preview Build [46614691926](https://github.com/saeed92m/ztf-classifier/actions/runs/46614691926): passed on PR merge commit `7fc0900809fac35cb1a1314055e5a0de949a9641`, built from PR head `543d209...`.
- Verified Windows artifact: ID `15470772813`; archive SHA-256 `e02f8c3ea11aff53bed89c2b9ec96e77cf1f19780846511224cb5d03a0797a87`; temporary artifact expires 2026-12-15 09:25 UTC.
- Installer: `ZTFClassifier-0.1.0-preview.6-Setup.exe`; SHA-256 `e750dedf105506caa65d6a0a2cd035b0df7a42183395f502f07c8a9e24c80420`.
- Desktop version `0.1.0-preview.6`; Python package `1.0.1`. Frozen self-test and installed WebView2 GUI smoke both report PASS. Silent install, launch and uninstall passed.
- Build manifest records `dr24_live_smoke_status=NOT_RUN` and `signature_status=UNSIGNED_CHECKSUMMED`. The Windows publication job was skipped. This is not a GitHub Release and not target-machine acceptance.

### PR #340 — pinned StarEmbed source audit

- PR head: `50154c5cd0c97376c6eb6732d470058269e1c5eb`; PR remains OPEN / DRAFT.
- Dedicated source audit [46615079358](https://github.com/saeed92m/ztf-classifier/actions/runs/46615079358) completed successfully on this exact PR head.
- Dataset revision: `33046797fb619f93a991aa4e38a9dc36f27e2d24`; acquisition evidence verified all five Parquet hashes. Evidence artifact ID `15471555527`; archive SHA-256 `088a7192788b09b7614e71fc0cb0b93fba8f4afccb067c51f57b83b2de47de85`.
- Raw source snapshot: 42,585 rows, 42,583 unique source IDs; audit status FAIL because one duplicate source ID occurs within Train and one source ID leaks between Train and Test.
- The derived group-safe candidate excludes duplicate occurrences and applies the declared 32-valid-observation rule. Candidate rows: Train 27,996; Validation 3,967; Test 7,953; OOD/anom 1,039. All seven ID classes remain in each supervised split and all ten OOD labels remain in anom.
- Compared with the paper's Table 1 ID counts, candidate deltas are Train -5, Validation -1, Test -4. The audit attributes six exclusions to point-level quality after the paper's g/r-presence counts and four duplicate occurrences to group isolation. Original Parquet and publisher splits remain unchanged.
- Candidate status is `READY_FOR_FEATURE_ADAPTER`, not an accepted training dataset. Overall source status is `CANDIDATE_WITH_EXCLUSIONS`; raw source status remains FAIL.
- Time semantics: StarEmbed uses `mjd`; the audit records DR23 light-curve MJD as exposure-start time, while DR24 `hmjd` is heliocentric-based MJD at exposure midpoint. The source time scale is not specified in the StarEmbed card/paper. No conversion was applied; compatibility is NOT_EQUIVALENT and model transfer to DR24 is NOT_VERIFIED.
- The dataset card declares MIT, but third-party rights review remains open. No model training, calibration, abstention, anomaly evaluation, SHAP or independent model evaluation was performed.

### Current disposition

Engineering CI and hosted Windows packaging are verified on the latest PR #329 candidate. The bounded live DR24 API smoke remains evidence from a separate commit and is not embedded in this Windows build. WKS-02 remains PARTIAL; WKS-05 remains BLOCKED; WKS-06 through WKS-10 remain unverified/not met; WKS-11 through WKS-15 remain partial or incomplete. No WKS claim is PASS. Keep both PRs OPEN / DRAFT. No merge, tag, publication or distribution is authorized by this evidence update.


## WKS-02 think-tank re-review — StarEmbed provenance and rights (2026-12-01)

A role-based review by the 16 project specialist perspectives was performed using the current source-audit artifact and public upstream documentation. This is a simulated charter-based review, not a meeting or sign-off by 16 external specialists.

**Decision:** Continue StarEmbed as a WKS-02 candidate, but do not approve it for training yet.

New finding:
- StarEmbed paper Section III states ZTF DR23.
- The public StarEmbed repository's dataset README identifies `query_csdr1_from_ztf.py` as the ZTF/CSDR1 cross-match script.
- That script sets the input HATS source to `ztf_dr14/ztf_source`.
- This may be a stale or exploratory script. It does not prove that the released Hugging Face Parquet data came from DR14. The released data's actual source-release lineage is not yet reconciled.

Rights review:
- The paper describes a permissive reuse licence; the Hugging Face card declares MIT.
- IRSA terms say most public data have no usage restrictions.
- CDS terms require compliance with the licence for the specific VizieR catalogue. The exact CSPVS catalogue licence and upstream rights chain still require confirmation.
- Do not treat the MIT card alone as proof that every upstream component is sublicensed under MIT.

Time semantics:
- The dataset stores `mjd`; the paper does not specify the time scale or correction.
- ZTF DR23 documentation distinguishes GUI MJD exposure-start timestamps from HJD/HMJD exposure-midpoint timestamps.
- DR24 HMJD is heliocentric-based and exposure-midpoint. No conversion was applied; transfer remains NOT_VERIFIED.

**Required next action:** obtain or reconstruct the actual dataset-generation lineage for the released Parquet revision, inspect the CSPVS/VizieR table-specific licence, and record a project-level rights decision. Until then, WKS-02 remains PARTIAL / NOT VERIFIED and WKS-05 remains BLOCKED. No training has started.

References:
- StarEmbed paper: https://arxiv.org/html/2510.06200
- StarEmbed dataset card: https://huggingface.co/datasets/StarEmbed/ZTF_40k
- StarEmbed source README: https://github.com/skai-institute/StarEmbed/blob/master/src/datasets/ZTF/README.md
- StarEmbed source query script: https://github.com/skai-institute/StarEmbed/blob/master/src/datasets/ZTF/query_csdr1_from_ztf.py
- ZTF DR23 release notes: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr23/ztf_release_notes_dr23.pdf
- IRSA data-use terms: https://irsa.ipac.caltech.edu/data_use_terms.html
- CDS legal terms: https://cds.unistra.fr/legals/


## StarEmbed MJD range evidence — 2026-12-01

Run [46625056659](https://github.com/saeed92m/ztf-classifier/actions/runs/46625056659) on the pinned dataset revision reports g MJD 58202.2578125–59829.49609375, r MJD 58197.125–59829.515625, and i MJD 58214.359375–59341.40234375. No epoch exceeds MJD 59830, the DR14 public cutoff used by the diagnostic. This is compatible with DR14 coverage, but it does not prove DR14 origin or independently support the paper's DR23 claim. The public builder script also points to DR14. Source lineage remains NOT_VERIFIED.

The first delta_t check used one assumed array offset and is superseded. The audit now tests both offsets, signed/absolute MJD differences, and elapsed-time-from-first alternatives. Do not rely on the preliminary mismatch counts from run 46625056659; review the new report before interpretation. WKS-02 remains PARTIAL; no model training is authorized from this candidate yet.


## Session 17 — Preview 6 release-scope review — 2026-12-01

**Review method:** simulated 16-seat, role-based review using the ZTF Classifier Think Tank charter and current repository evidence. This was not a live meeting and is not external expert sign-off.

**Question:** Must all 15 mapped WKS items be PASS before an interim Preview 6 release?

**Finding:** No. AP-02-140503 Section 2-10 states that capabilities not implemented or validated must remain in the development plan. The four-phase schedule describes staged development; it does not make every later-phase capability a claim of this Phase 1 demonstrator. The current DR24 UI/API explicitly report `NOT_EVALUATED` and do not invoke a classifier.

**Release profile:** `PHASE_1_FEATURE_ANALYSIS_DEMONSTRATOR`.

**Preview 6 claims requiring PASS evidence:** WKS-01, WKS-03, WKS-04, WKS-11, WKS-12, WKS-13, WKS-15.

**Development-plan items, not PASS:** WKS-02, WKS-05, WKS-06, WKS-07, WKS-08, WKS-09, WKS-10, WKS-14.

The model-related items remain development plan because this release does not include a labelled training cohort or classifier. The StarEmbed source audit remains a separate candidate investigation. No StarEmbed data or trained model is packaged.

**Do not weaken the acceptance criteria** for any claimed capability. Every claimed item must have exact-release-commit evidence. The UI, API, report, README and release notes must not imply classification, calibrated probabilities, abstention, anomaly detection, SHAP or independent model validation.

### Release-gate engineering correction

The previous committed-manifest validator required each evidence record's `source_revision` to equal the SHA of the commit containing that same manifest. That condition is self-referential: changing the manifest changes the commit SHA. It cannot be satisfied reliably.

The committed manifest is now a scope manifest. Exact commit binding is delegated to a runtime evidence manifest generated after the Windows build. The runtime manifest must bind:
- `desktop-build-manifest.json` source commit;
- `dr24-live-smoke.json` code revision and PASS status;
- same-commit successful CI, CodeQL, Product Scope Audit and DR24 UI Contract runs;
- SHA-256 hashes of the installer, documentation, smoke report and runtime manifest assets.

The scope validator rejects self-referential `source_revision` fields. The release workflow remains fail-closed until claimed WKS statuses are PASS and the runtime evidence validator succeeds.

**Decision:** implement the scoped Phase 1 release profile. Publication remains NO-GO until the claimed WKS evidence and owner confirmations pass.


## WKS-02 separate StarEmbed audit — final update 2026-12-01

The separate source-audit PR #340 completed a revised full-snapshot run [46626979512](https://github.com/saeed92m/ztf-classifier/actions/runs/46626979512), code revision `9c666ad7e8910ab8439d124346d312cdafd00d59`. Artifact ID `15479110079`; archive SHA-256 `c310cdcbe00077187dc49423abf0080d252c0e9f1f867d0aeda4ab53be3a8aa8`.

- Raw snapshot: **42,585 rows / 42,583 unique IDs; FAIL**. One duplicate source ID within Train and one Train/Test leakage remain in the raw snapshot.
- Group-safe candidate: Train 27,996; Validation 3,967; Test 7,953; separate `anom` 1,039. Supervised total 39,916; all splits total 40,955.
- g/r presence totals match paper Table 1. The supervised candidate is 10 records below paper totals: Train -5, Validation -1, Test -4. Six exclusions follow quality filtering; four duplicate occurrences are removed for split isolation.
- Candidate status is `READY_FOR_FEATURE_ADAPTER`, not accepted training data.

The revised `delta_t` diagnostic compared 39,728,378 pairs. Both offset-0 and offset-1 elapsed-from-first-MJD alternatives had zero mismatches. Adjacent signed-gap alternatives mismatched 35,022,377 pairs (offset 0) and 32,796,199 pairs (offset 1). The observed pattern is consistent with elapsed time from a first-epoch reference, but both offsets match, so exact array alignment remains ambiguous. The audit retains `ARRAY_ALIGNMENT_AND_SIGN_CONVENTION_NOT_SPECIFIED`.

No epoch exceeds MJD 59830 (DR14 cutoff) or 60614 (DR23 cutoff). The range is compatible with DR14 coverage but does not prove DR14 origin. The paper claims DR23 while the public builder script points to DR14; exact source-release lineage remains NOT_VERIFIED. Source time scale and heliocentric correction remain unknown. No MJD/HMJD conversion is applied.

CSDR1 labels are catalogue labels, not per-object spectroscopic confirmations. The dataset card declares MIT, but rights review remains open. No model training or evaluation was performed.

**WKS-02 remains DEVELOPMENT_PLAN and is not a Preview 6 release blocker.** The dataset and any model trained from it are excluded from Preview 6. This separate audit does not change the release profile or the frozen v0.2.0 baseline.

## Current Owner-Mission Acceptance Update — 2026-12-06

**Controlling source:** the submitted Park worksheet AP-02-140503, `261007-091750-354.docx`. This document remains unchanged. WKS-01–WKS-15 are internal traceability aliases mapped to the worksheet; they are not labels printed in the original form. The 2026-12-06 Owner Mission Order requires Phase Alpha A0–A12 first, Phase Beta after Alpha exit, then final acceptance against all WKS items. It supersedes earlier Preview 6-only scope restrictions where they conflict.

### Current WKS status

| ID | Worksheet claim / source section | Status | Current verified evidence | Remaining acceptance gap |
|---|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion — 2-4, 2-10 | PARTIAL | Main run [47548653762](https://github.com/saeed92m/ztf-classifier/actions/runs/47548653762): 5/5 OIDs, 2,069 epochs, zero missing OIDs; catalogue epoch counts matched. PR #376: 129 OIDs and 52,347 epochs with 129/129 payload counts matched. | The 200-OID sky-stratified run [47634131903](https://github.com/saeed92m/ztf-classifier/actions/runs/47634131903) failed during full-lightcurve acquisition and produced no artifact; logs are unavailable. A v3 manifest-name defect has been fixed on PR #385, but exact-head CI is pending. No representative source-backed population sample is accepted. |
| WKS-02 | Traceable data management and labelled public data — 2-10 | BLOCKED | ALeRCE audit artifact 16005168367: 123,496 rows, 15 classes, no blank labels or exact duplicate rows; 5,699 namespaced source-ID pairs map to multiple DR24 OIDs. LEAVES audit records 81 ASASSN-V label conflicts. | No approved labelled cohort. ALeRCE exact numeric ID fidelity is NOT_VERIFIED (261 rows/258 tokens unresolved after a Gaia TAP 503 batch). StarEmbed lineage/rights remain unresolved; BTS reuse terms remain unverified. |
| WKS-03 | Preprocessing and QC for irregular/noisy light curves — 2-6, 2-10 | PARTIAL | Raw DR24 HMJD and photometry were preserved in bounded probes. PR #376 compared strict-clean and likely-usable policies on 129 OIDs. | 33/129 OIDs changed selected epochs/features between policies. No production QC policy is approved. Time/photometry semantics, flags, missingness and selection effects require complete validation. |
| WKS-04 | Scientific feature engineering — 2-6, 2-10 | PARTIAL | Frozen v0.2.0 schema has 42 features. DR24 experimental schema has 56 slots. | Keep schemas separate. The 129-OID experiment has about 52.8% null feature slots. Independent numerical reference validation and feature-by-feature unit/missingness tests remain incomplete. |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation — 2-6, 2-10 | BLOCKED for accepted cohort | Three-seed seven-class StarEmbed experiment exists: XGBoost Macro F1 0.7871 ± 0.0068; LightGBM 0.7829 ± 0.0025. | StarEmbed is not an approved 15-class cohort; source lineage and upstream rights remain unresolved. No accepted 15-class model comparison exists. Train only after A5 and A6 pass. |
| WKS-06 | Calibrated confidence and uncertainty — 2-4, 2-6, 2-10 | PARTIAL — experimental only | StarEmbed temperature calibration and conformal coverage results exist. | RRd class-conditional coverage is weak. No calibration evidence on an approved cohort/model. |
| WKS-07 | Abstention when evidence is insufficient — 2-4, 2-6, 2-10 | PARTIAL — experimental only | StarEmbed selective coverage/risk measurements exist. | No accepted coverage-risk curve, per-class risk or operational abstention policy on an approved cohort. |
| WKS-08 | Anomaly detection — 2-4, 2-6, 2-10 | NOT MET | StarEmbed OOD ROC-AUC is weak (0.628–0.638). | OOD detection is not astrophysical anomaly discovery. A distinct anomaly hypothesis, evaluation population, method and validation are absent. |
| WKS-09 | Explainability, including SHAP — 2-6, 2-7, 2-10 | PARTIAL — experimental only | StarEmbed SHAP rank stability 0.9979–0.9990; additivity error below 8.2e-6. | These are experimental model results, not accepted-model explanations. Sanity, perturbation, subgroup and scientific-interpretation checks remain. |
| WKS-10 | Independent, leakage-aware scientific evaluation — 2-6, 2-10 | BLOCKED | Group-safe StarEmbed split experiments exist. | No approved cohort, independent cross-survey holdout or independent astrophysical truth. No full independent evaluation report. |
| WKS-11 | Installable application and analytical dashboard — 2-5, 2-10 | PARTIAL | Preview 5.5 was installed and its UI/UX accepted by the Owner. Hosted Windows installer/build checks exist in prior workflow artifacts. | The latest GitHub Release remains `desktop-v0.1.0-preview.5`; Preview 5.5 is an accepted local/workflow-artifact baseline, not the latest GitHub Release. The installed product does not yet execute the accepted end-to-end scientific workflow. Clean-machine Park acceptance remains outstanding. |
| WKS-12 | API and batch processing — 2-5, 2-10 | PARTIAL | Local API and raw DR24 batch retrieval contracts exist; bounded 2-OID and 5-OID retrieval probes succeeded. | GUI/API/Batch do not yet invoke the same accepted model, calibration, abstention and anomaly pipeline. End-to-end consistency and job lifecycle evidence remain. |
| WKS-13 | Reports and exports — 2-5, 2-10 | PARTIAL | Report and JSON export infrastructure exists. | No accepted model/anomaly/SHAP results are available to populate a complete scientific report. Provenance and limitations must be attached to the final persisted analysis. |
| WKS-14 | Four phases and six-month delivery plan — 4-1, 4-2 | PARTIAL | Worksheet 4-1 specifies four phases of 2, 1, 2 and 1 months (six months total). PR #386 drafts a four-phase evidence crosswalk. | The month-by-month grid in 4-2 is blank. Do not invent start dates, overlaps or named responsibilities. Phase output completion remains unverified. |
| WKS-15 | Documentation and commercialization preparation — 4-1; cross-cutting 2-11 | PARTIAL | User/developer/API/installation/release documents exist in part. PR #387 drafts the documentation and commercialization crosswalk. | Full documentation and registration evidence are incomplete. Section 2-11 marks activity permit, e-Namad, R&D permit and software registration as required/selected; the form itself is not proof that certificates have been issued. Data rights, distribution terms and NO-GO release conditions remain. |

### Cross-cutting worksheet obligations

1. **Section 2-11 — permits and product-release requirements:** track the activity permit, e-Namad, R&D permit and software registration separately. The checked boxes in the submitted worksheet are owner-declared requirements, not proof of issuance. Record certificate number, issuing authority, validity and evidence when available.
2. **Section 4-1 — phase outputs:** preserve the four phases, their submitted names, durations, budgets and outputs. A phase is not complete because its name appears in a plan.
3. **Section 4-2 — schedule:** the submitted month grid is blank. Do not infer dates or overlaps. WKS-14 remains PARTIAL until the Owner supplies or approves the missing schedule details.
4. **CPVS:** the 11,602/11,604 candidate discrepancy remains a separate scientific audit under the Owner's 2026-12-02 decision. It is not a Preview 6 acceptance blocker if excluded by the official worksheet. Do not claim it is resolved.
5. **Preview 5.5 UI/UX:** preserve the Owner-accepted interface baseline. A UI acceptance does not prove scientific workflow acceptance.

### Current execution and release decision

- Main: `71ff2db08a21cab533a42497ad01ba257988609b`.
- 423 branches; 363 PR records; 28 open PRs (22 Draft); 188 merged; 147 closed without merge; 9 open issues.
- Main CI, CodeQL and Product Scope Audit passed. Main Scientific Validation passed only its benchmark/lifecycle contract; DR24/ALeRCE source-backed evidence, immutable historical ALeRCE and source-provenance jobs were SKIPPED.
- PR #372 contains the current Alpha gate matrix and 16-role internal review; its exact-head CI is still in progress.
- PR #385 contains the v3 manifest-name regression fix and manual-only heavy-workflow trigger; exact-head CI is still in progress. One heavy run started before the trigger change and remains in progress.
- PR #388 exact-head ALeRCE audit is still in progress; the previous audit artifact is not final.
- No WKS item is PASS. No Phase Alpha exit, Beta implementation, Preview 6 release or scientific acceptance is claimed.

**Release decision: NO-GO.** Do not publish or distribute Preview 6 until every applicable WKS item has operational evidence, exact-head CI and Windows acceptance pass, scientific gates pass, and required Park distribution terms are approved.
