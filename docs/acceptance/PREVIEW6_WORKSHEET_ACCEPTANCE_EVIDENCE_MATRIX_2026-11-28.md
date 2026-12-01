# Preview 6 — Park Acceptance Worksheet Evidence Matrix

- Date: 2026-11-28
- Status: **NOT READY — evidence ledger only**
- Controlling source: Park acceptance worksheet AP-02-140503, uploaded as `261007-091750-354.docx`
- Audited repository revision: `main@1f6f38bd83ccd3c09215e8e3dd0b9ea893c33e2d`
- Delivery format: Founder-selected Windows installable GitHub pre-release
- Scope rule: This matrix maps worksheet claims only. It does not import requirements from the separate technical dossier.

This file is an evidence ledger. A requirement is not accepted because a UI exists, a test uses a fixture, a workflow is green, or a release package builds. Each claim needs working product behavior and evidence that can be inspected and reproduced.

## 1. Worksheet claims and acceptance evidence

| ID | Worksheet claim | Source | Minimum evidence required | Current status at audited revision |
|---|---|---|---|---|
| WKS-01 | Public ZTF DR24 light-curve ingestion | 2-4, 2-10 | Real DR24 retrieval; source-native identifiers; release/schema/query metadata; payload hashes; explicit missing/empty/failed states | **PARTIAL** — bounded native HATS retrieval exists; current adapter explicitly does not normalize or feed the model |
| WKS-02 | Traceable data management and labelled public data | 2-10 | Pinned label source/version; source IDs; taxonomy and label provenance; reproducible association to DR24 records; retained unmatched/ambiguous cases | **NOT VERIFIED** — repository benchmark is 150 ALeRCE-labelled objects; a full labelled DR24 training cohort and source-to-DR24 association are not evidenced |
| WKS-03 | Preprocessing and quality control for irregular/noisy light curves | 2-6, 2-10 | Versioned time/photometry semantics; documented QC policy; missingness and exclusion ledger; tests for irregular sampling, bad errors, flags and edge cases | **PARTIAL** — v0.2 preprocessing exists for internal MJD/fid/mag/magerr; DR24 HATS remains native HMJD/photometry and is not yet connected to that pipeline |
| WKS-04 | Scientific feature engineering | 2-6, 2-10 | Versioned feature schema; reproducible extraction from eligible DR24 curves; numerical tests; feature provenance and output hashes | **NOT VERIFIED for DR24** — frozen 42-feature v0.2 extractor exists, but its input contract is not proven equivalent to DR24 HATS |
| WKS-05 | XGBoost/LightGBM classification and initial evaluation | 2-6, 2-10 | Train and evaluate XGBoost and LightGBM on a pinned labelled dataset; compare class metrics and confusion matrices; use source-group-aware splits; record model/data/feature hashes | **BLOCKED** — original `baseline_v0.2` artifact is unavailable in accessible repository evidence (Issue #282); no validated DR24-trained model or comparative XGBoost/LightGBM evaluation is evidenced |
| WKS-06 | Calibrated confidence and uncertainty | 2-4, 2-6, 2-10 | Calibration fitted only on a held-out calibration split; reliability and calibration metrics; uncertainty output tied to model version | **PARTIAL / NOT VERIFIED for DR24** — calibration/conformal components exist in the v0.2 software contracts; no verified DR24 model workflow is evidenced |
| WKS-07 | Abstention when evidence is insufficient | 2-4, 2-6, 2-10 | Explicit, versioned abstention rule; measurable coverage/risk trade-off; tests for low evidence, missing features and out-of-domain inputs | **NOT VERIFIED end-to-end** — interface/diagnostic components do not prove an operational DR24 abstention workflow |
| WKS-08 | Anomaly detection | 2-4, 2-6, 2-10 | A distinct anomaly method and output; validation against a declared evaluation design; clear separation from classifier confidence and OOD scores | **NOT MET** — model documentation states that scientific anomaly evidence remains `not_evaluated`; OOD is not a substitute |
| WKS-09 | Explainability, including SHAP evaluation | 2-6, 2-7, 2-10 | SHAP computation on the accepted model/data; reproducible per-object or cohort explanations; sanity and stability checks; limitations | **NOT VERIFIED** — no end-to-end SHAP evidence is present in the inspected release evidence |
| WKS-10 | Independent, leakage-aware scientific evaluation | 2-6, 2-10 | Predeclared split by physical source identity; independent evaluation data; class-wise and aggregate metrics; calibration/abstention/anomaly results; limitations and provenance | **NOT VERIFIED** — no source-backed independent evaluation report is evidenced |
| WKS-11 | Installable application and analytical dashboard | 2-5, 2-10 | Windows installer; clean-machine install and launch; dashboard executes the accepted scientific workflow, not only raw-data viewing; user-visible failure states | **PARTIAL** — Preview 5 installer and Windows CI smoke exist; Preview 5 DR24 UI is a raw/descriptive workflow, not the complete data-to-model workflow; actual clean-machine acceptance is outstanding |
| WKS-12 | API and batch processing | 2-5, 2-10 | API and batch paths invoke the same validated pipeline; authentication/error contracts; deterministic outputs and provenance | **PARTIAL** — API/batch infrastructure exists; integration with the complete accepted DR24 model workflow is not evidenced |
| WKS-13 | Reports and exports | 2-5, 2-10 | Reproducible reports and machine-readable exports from persisted analysis results, including model/data provenance and limitations | **PARTIAL** — report/export infrastructure exists; full accepted model/anomaly/explainability outputs are not evidenced |
| WKS-14 | Four phases and six-month delivery plan | 4-1 | Phase outputs mapped to working artifacts and acceptance evidence; schedule and deviations recorded | **NOT COMPLETE** — phases are defined in the worksheet; completion evidence for all phase outputs is absent |
| WKS-15 | Documentation and commercialization preparation | 4-1 | User/developer documentation, limitations, reproducibility records, packaging and a documented commercialization/registration preparation status | **PARTIAL** — Preview 5 guides exist; they do not document the complete worksheet workflow |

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

1. DR24 HATS retrieval preserves native HMJD and native photometry. It does not convert time, apply an approved catflags policy, normalize photometry, group OIDs or feed model inference.
2. The v0.2 feature extractor requires `mjd`, `fid`, `mag` and `magerr`. A direct column rename from DR24 is not a validated scientific transformation.
3. The source-identity module defines identity and association contracts. It does not perform cross-matching.
4. The frozen v0.2 feature contract contains 42 features. The model card describes a 150-object, 15-class ALeRCE reference-label benchmark. It does not establish population-level performance.
5. The original production model artifact is tracked as unavailable/blocked in Issue #282. A lab-smoke artifact or interface test is not a substitute.
6. The model card explicitly states that scientific-anomaly evidence is `not_evaluated`. OOD scores must remain a separate output.

## 4. Preview 6 release blockers

These blockers must be resolved with evidence. Do not lower acceptance criteria to make a workflow green.

1. Implement and test a provenance-preserving DR24-to-feature path. Do not silently rename HMJD to MJD or treat native photometry as ALeRCE-corrected photometry.
2. Pin a public labelled dataset and implement an auditable association process. Keep ambiguous and unmatched associations visible.
3. Produce an evaluated classifier using a traceable dataset. Recover and authenticate the original baseline artifact if claiming `baseline_v0.2`; otherwise use a clearly new model version and lineage.
4. Implement and evaluate calibration, uncertainty and abstention on held-out data.
5. Implement a distinct scientific anomaly workflow. Do not relabel OOD as anomaly detection.
6. Execute SHAP explanations on the accepted model and validate the outputs.
7. Run independent, leakage-aware evaluation and publish a reproducible report with limitations.
8. Integrate these exact workflows into the desktop dashboard, API, batch execution, reports and exports.
9. Complete exact-head CI, Windows build/install/uninstall tests, and a clean Windows acceptance run.
10. Resolve written Park evaluation/distribution terms before distributing a binary. Issue #293 records that proprietary ownership is approved but the limited evaluation/demo terms are not yet approved or published.
11. Update the Windows release workflow for Preview 6. The current workflow still hardcodes the Preview 5 tag, asset names and release-notes path. Do not reuse or overwrite the immutable Preview 5 tag.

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


## 17. LEAVES DR1 source and g/r-only DR24 association pilot — 2026-11-30

### Official source and provenance

- Official NADC record: https://nadc.china-vo.org/res/r100962/?lang=en
- DOI: `10.12149/100962`; public sharing; explicit license CC BY 4.0.
- Citation: Yu, C. (2024), *An Expandable Light Curve Dataset for Automatic Classification of Variable Stars (LEAVES), DR1*, National Astronomical Data Center.
- Downloaded CSV: 34,523,288 bytes; SHA-256 `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`; exact match to the previously audited copy.
- CSV: 1,112,515 rows; 1,100,564 unique IDs; 13 distinct class strings; zero null cells; zero exact duplicate rows.
- 81 IDs have multiple labels; all 81 are ASASSN-V and excluded from the fixed sample.
- 475,303 unique ASASSN-V IDs; 409 unparseable; 474,813 eligible single-label IDs.
- Fixed sample: 100 IDs, seed `20261130`; classes SR 55, EW 13, EA 12, ROT 7, RRAB 6, M 4, RRC 3; source bands v 57 and g 43. This is not stratified or representative.

### Publisher-count and taxonomy discrepancies

The NADC record reports 977,953 variable-star light curves and 134,592 non-variable light curves (1,112,545 total), across nine variable classes plus non-variable. The label CSV contains 1,112,515 rows, **30 fewer** than the publisher total.

The CSV contains 13 distinct class strings: `CEP, DSCT, EA, EB, EW, LPV, M, Non-var, ROT, RR, RRAB, RRC, SR`. The additional `EB`, `LPV` and `RR` strings are not in the record's stated nine variable classes. No parent/leaf mapping has been applied. Both discrepancies remain unresolved.

### 100-source DR24 candidate association

- Workflow run: [46398497014](https://github.com/saeed92m/ztf-classifier/actions/runs/46398497014).
- Branch: `ci/heavy/wks02/20261130-leaves-dr24-pilot`.
- Result: success; zero query errors.
- 100 source IDs; 64 had one or more DR24 candidates within 10 arcsec; 36 had none.
- 701 unique DR24 OIDs retained.
- Objects Table filtercode counts: `zg` 292, `zr` 311, `zi` 98.
- Per-source status: 1 single candidate within 1 arcsec; 44 multiple candidates within 1 arcsec; 5 with one within 1 arcsec plus other candidates within 10 arcsec; 14 multiple candidates from 1–10 arcsec; 36 none within 10 arcsec.
- No nearest-only join. Candidate separations and all OIDs were retained. Identity remains unconfirmed.

### g/r-only Lightcurves retrieval

- Artifact: `15368473654`; ZIP SHA-256 `43172f910d55570714dc97bf52c6c1ac88f4e66c888a87f43f15f0c2df40cebc`.
- Ten requested OIDs; ten returned; zero missing; zero query errors.
- Selection required `filtercode in {zg, zr}`, separation within 1 arcsec and `ngoodobsrel > 0`.
- Eligible g/r candidates: 146; eligible i-band candidates excluded from this probe: 16.
- Selected: 7 g and 3 r; no i-band OIDs.
- Total raw epochs: 3,668; good epochs under the recorded finite-value, positive-error and `catflags == 0` rule: 3,096.
- All ten returned epoch counts matched HATS metadata. Per-OID raw-series SHA-256 values are in the artifact.
- All records explicitly set `identity_confirmed=false`.

### Acceptance interpretation

This is a successful, reproducible, bounded source-integrity and g/r-only candidate/retrieval pilot. It does not resolve the 30-row publisher count difference, the extra class labels, the 81 conflicted IDs, or positional identity ambiguity. The 100-object sample is not a training cohort. No model training, calibration, abstention, anomaly detection or SHAP validation occurred.

**Status:** WKS-02 PARTIAL. The dataset may be used for further investigation only; do not approve it as a production training cohort yet.


## 18. Latest WKS-02 stratified association and retrieval evidence — 2026-12-01

### Exact workflow evidence

- Workflow: [WKS-02 LEAVES DR24 Candidate Association](https://github.com/saeed92m/ztf-classifier/actions/runs/46591449169).
- Branch: `ci/heavy/wks02/stratified-sample-20261201`.
- Result: workflow completed successfully; evidence artifact: [wks02-evidence.zip](https://github.com/saeed92m/ztf-classifier/actions/runs/46591449169).
- Artifact ID: `15459359384`; archive SHA-256: `72a3c88c325bd81a46ef9890434ee696ba32a9d4da0f13c6f84cba47c6f26f7a`.
- LEAVES DR1 source: 1,112,515 CSV rows; 1,100,564 unique IDs; SHA-256 `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`; DOI `10.12149/100962`; source record states CC BY 4.0.
- Stratified sample request: 100; actual sample: 90; 9 eligible ASASSN-V classes × 10 objects. The smaller actual sample reflects source exclusions; it is not a 100-object PASS.
- Exclusions: 81 conflicting class IDs and 409 unparseable coordinate IDs. These remain excluded; no automatic label or coordinate repair was applied.
- DR24 Objects Table: 90 sampled sources; 47 with one or more candidates; 470 candidate rows / 470 unique DR24 OIDs; zero query errors.
- Positional results: 41/90 have a candidate within 1 arcsec; 47/90 within 10 arcsec; 43/90 have no candidate within 10 arcsec. All candidate rows and separations are retained; nearest-only selection is not used.
- Lightcurve probes: diverse probe returned 10/10 OIDs and 3,668 epochs; same-filter pair probe returned 10/10 OIDs and 3,189 epochs; zero missing OIDs and zero query errors in both probes.
- These results verify bounded source retrieval and candidate association only. They do not prove physical identity, provide a complete labelled DR24 cohort, or establish training-label validity. The source labels remain catalogue-derived, and the 30-row publisher/CSV count difference and class-taxonomy discrepancies remain unresolved.

### Acceptance decision

**WKS-02 remains PARTIAL — NOT ACCEPTED.** The stratified sample improves class coverage over the earlier non-stratified pilot, but it does not resolve source-level identity, taxonomy, publisher-count discrepancies, or the unmatched population. No model training was performed.

The PR #338 CI and CodeQL workflows passed on head `268074c51d7cea56dda02bc4a7523f692cb0397e`. Its Scientific Validation workflow passed only the lightweight benchmark/lifecycle contract job; the immutable-reference, source-provenance and source-backed DR24/ALeRCE jobs were skipped. The separate WKS-02 evidence workflow above is not a substitute for those jobs or for scientific model validation.

**No acceptance claim is promoted to PASS by this update. Preview 6 remains NO-GO.**
