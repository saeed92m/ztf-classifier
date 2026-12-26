# Preview 6 independent acceptance-evidence review

**Review date:** 2026-12-26  
**Repository baseline:** `main` at `8ff7798431e4d81caf2492b8e8e0f9e2796fcf7a`  
**Scope:** Technical and scientific claims in the Preview 6 acceptance worksheet. Budget and schedule are outside this review.

## Executive verdict

**Preview 6 remains NO-GO.** The repository contains substantial implementation and reproducible research artifacts. The available evidence does not establish all 15 worksheet claims in the installed application. This report separates source acquisition, experimental weak-label results, scientific acceptance, and security status.

No v0.2.0 baseline artifact, feature schema, class order, taxonomy, threshold, or production data was changed in this review.

## Verified source-backed evidence

### DR24 and ALeRCE acquisition

- PR #441 exact head: `31780abaed5089fa14e17996938284329c122905`.
- Scientific Validation run: [51118831760](https://github.com/saeed92m/ztf-classifier/actions/runs/51118831760). All four jobs passed: benchmark/lifecycle contracts, DR24/ALeRCE source-backed evidence, source provenance, and immutable historical ALeRCE reference.
- External evidence artifact: `17574015300`; SHA-256 `3183368f0dc641309153930b736efcbef9a86556dd1d40ef8ba402ff020e7c54`.
- The artifact records 150 DR24 metadata OIDs and 150 ALeRCE reference OIDs with query and response hashes.
- Separate bounded production ALeRCE acquisition run `50915260156` passed with 150 rows and 150 unique OIDs from ZTF survey `sid=0`, classifier `lc_classifier_BHRF_forced_phot` v2.2.0.

These runs establish bounded source acquisition and provenance. They do not establish that ALeRCE internal numeric OIDs are DR24 IDs or that a physical-source crosswalk exists.

### DR24 full-lightcurve retrieval and cross-run checkpoint restore

- The guarded dispatcher is now present on `main` at workflow blob `5bbae54c8f2e42fe2574c2c4356ccee87dcd2bac`.
- Main-push workflow run: [51441521022](https://github.com/saeed92m/ztf-classifier/actions/runs/51441521022). Its single job and every step passed, including exact source checkout, artifact restore, resume, epoch-column normalization and byte-stability assertions.
- Evidence artifact: `17708498946`; ZIP SHA-256 `13c52768ca756795e25e54578f79792d5cf6d1ac5362862ed917ae67465a2013`.
- The restored acquisition is bound to source commit `2e70aa4e6f6e7a2be6681b89d134c8a22b419a0d`, sample digest `e6e396f49e5fe7b81099f377b322ad872dcf6885c051b2a35dd867b03ee63f87`, and sample-manifest digest `e4fe191fe7107ebdb78e3a40fd7539a2de12efaad07b95fccb0d90c63fa8e058`.
- All 200 requested OIDs were returned. There are 20/20 completed batches, 20 catalog queries, 20 query attempts, zero missing OIDs, and zero failed batches. The cross-run resume did not increase query counts.
- The artifact contains 21,365 epoch rows and 200 per-object summaries. Every epoch payload row is retained; no row filtering or photometric normalization was applied. The QC report is explicitly diagnostic-only.
- Independent local inspection of the downloaded ZIP verified all 20 checkpoint SHA-256 values and all five output hashes (summary, epochs, QC, progress, run metadata). The epoch CSV has 21,365 rows; the per-object summary totals the same number.
- QC distribution: 200/200 objects returned, zero empty light curves, 102 objects have 1–9 epochs, 42 have 10–49, and 56 have 50 or more. The raw epoch table contains 19,720 rows with `catflags=0`; flagged rows were retained. All 21,365 HMJD, magnitude and magnitude-error values are finite, and all magnitude errors are positive.
- The source snapshot is `NOT_ATOMIC_ACROSS_LIVE_BATCH_READS`. The output is `COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL`; no row filtering, photometric normalization or model inference was performed. These QC counts are descriptive, not approved production masks.

This closes the cross-run checkpoint-restore engineering sub-check for WKS-01. It does not complete WKS-01, approve production QC masks, establish source identity, or approve a training cohort.

### Spatial cross-match diagnostic

- PR #446 exact head: `2fef4f6ac5ee6a71237473d0e0d3001e26d5f27b`.
- Exact-head push Scientific Validation run: [51292282164](https://github.com/saeed92m/ztf-classifier/actions/runs/51292282164). All four jobs passed.
- External artifact: `17644059831`; SHA-256 `ad74edd4f31913bc6cedc8c1d7e8d5d9e217b9f15ceaf834a025c7750a30795b`.
- The sample contains 150 DR24 OIDs from 150 distinct HEALPix partitions. The ALeRCE spatial query returned 1,058 unique OIDs.
- At 1 arcsec, 3 candidate pairs were found across 2 DR24 OIDs. At 2 and 3 arcsec, 4 pairs were found across the same 2 DR24 OIDs. One DR24 OID has multiple positional candidates. Only one pair is one-to-one in this sample.
- The independent positive control passed.

The artifact correctly records `identity_mapping_status=NOT_ESTABLISHED`. Positional proximity is not a permanent source-ID crosswalk or proof of physical identity. WKS-02 remains unaccepted.

## Experimental ALeRCE cohort and models

### Cohort artifact

- Build run: `50696463551`; artifact: `17394762538`.
- ZIP SHA-256: `67674a3410dbb6fba225cc6d0316ba6b610c521c0a2c962d35825cae1cd6ce70`.
- 123,496 labelled OIDs and 117,591 source groups.
- Splits: 98,735 train / 12,347 validation / 12,379 internal test.
- Zero overlap of the declared source-group keys across splits.
- 142 ZTF-candidate features and 152 reconstructed ALeRCE features. Neither schema maps to the frozen v0.2 42-feature schema.
- 26 frozen benchmark OIDs occur in the ALeRCE labelled set; 27 OIDs are excluded after source-group closure.
- Eight Gaia DR2 numeric-ID rows remain unresolved. Numeric source-ID fidelity is `NOT_VERIFIED`.
- Grouping by `(source, exact id_source)` is a split-leakage control. It does not prove physical identity across catalogues.
- Labels are catalogue-derived weak references, not independent astrophysical ground truth.

Cohort status: `CANDIDATE_COHORT_BUILT_REQUIRES_SCIENTIFIC_REVIEW`.

### Model artifact

- Training run: `50698696688`; artifact: `17395733611`.
- ZIP SHA-256: `c02a90f102e7840e06b1293c673b0004552edf3a6bba7ccf8f5220a0cb0ab284`.
- All 13 internal artifact hashes match the manifest.
- XGBoost weak-label test macro-F1: 0.725760; balanced accuracy: 0.713546.
- LightGBM weak-label test macro-F1: 0.716618; balanced accuracy: 0.690911.
- Fourteen classes were trained. SLSN was quarantined because support was only 20 train / 2 validation / 2 test groups.
- Temperature scaling, confidence abstention, and global split-conformal diagnostics were produced. The conformal coverage claim is marginal, not class-conditional.
- This artifact's SHAP additivity status is `NOT_PERFORMED`.

### Later SHAP and calibration experiment

- PR #440 parent training run: `50814275384`; artifact: `17444476498`.
- ZIP SHA-256: `aaefb0d71bd39c8fbff1429bf6f1733a6e340c1228d00a9e4efe33e325783484`.
- All 13 internal artifact hashes match the manifest.
- SHAP raw-margin additivity passed on the same 192-row sample for both models with absolute tolerance `1e-4`. Maximum absolute residual: XGBoost `1.3352e-5`; LightGBM `6.57e-14`.
- Temperature-fit and conformal/abstention calibration use disjoint source-group partitions in this experiment.

These are reproducible experimental weak-label results. They are not independent astrophysical evaluation. The models are not compatible with the frozen v0.2 model contract and must not enter production.

### Anomaly detection

The Isolation Forest output is labelled `EXPLORATORY_NO_LABELLED_ANOMALY_GROUND_TRUTH`. It is not a validated scientific anomaly detector.

## Security status

### Pillow

PR #448's patched candidate was built from upstream fix commit `f1d7ae17507a9131ee5f7599dd045a6ef4d40e08`. Its ImageMath regression suite passed 26/26 on both platforms. The candidate remains a temporary CI artifact. Both production locks on `main` still pin Pillow 13.0.0.

### LightGBM

PR #452 contains LightGBM quarantine checks for the two locks currently on `main`. On exact head `fa85de479e86b38ae93e8233c08d83cddb135626`, both platform quarantine jobs passed. The full dependency audits failed on Pillow CVE-2026-137940. The LightGBM containment workflow does not claim a clean full audit.

The default locks on `main` still contain LightGBM 4.7.0 and Pillow 13.0.0. PR #452 is Draft and not merged. WKS-05 still requires a verified XGBoost/LightGBM comparison; containment must not waive it.

### XGBoost cross-platform parity

Issue/PR #449 remains open. The Windows frozen OOF parity failure remains unresolved. No model, baseline, feature, or threshold change is approved as a workaround.

## Independent evidence update — 2026-12-26

### DR24 epoch-level QC and band audit

Independent inspection of checkpoint-restore artifact `17708498946` (run `51441521022`) adds these bounded findings:

- The epoch table contains 21,365 rows across 200/200 requested OIDs.
- `catflags == 0` selects 19,720 rows. A further 1,575 rows have bit 15 set.
- Seventy rows have another non-zero flag while bit 15 is clear: flag values 1 (40 rows), 8 (4), 16 (22), 32 (3), and 524 (1).
- For all 200 OIDs, the count of `catflags == 0` rows matches the Objects Table `ngoodobsrel` value exactly.
- The sample contains 60 g-band, 95 r-band and 45 i-band objects. The current native feature path supports g/r; i-band objects must remain outside that path unless a separately validated i-band contract is added.
- Of the 155 g/r objects, 75 meet the 10-epoch basic-feature threshold and 56 meet the 30-epoch periodicity threshold under both diagnostic row-selection policies tested.
- The artifact does not expose a per-epoch public/private program identifier. The inspection therefore does not establish that every retained epoch belongs to the public survey.

These results describe this 200-object sample. They do not approve a production QC mask, a complete cohort, or a full-dataset eligibility rule.

### XGBoost serialized-model portability and training parity

The exact-tree diagnostic on PR #449 produced a fresh canonical reconstruction from the frozen v0.2 inputs. It is not recovery of the original historical serialized weights.

- Diagnostic run: `51756149403`; 10/10 workflow jobs passed.
- Artifact: `17836883654`; ZIP SHA-256 `04b03c6ea947f82ad7660799051b71514e349747490d94db40fb48b9c86331cc`.
- Manifest SHA-256: `ab186573497df72cada357425f0bcfe8585caa0f7fdabd702bb82a8dad1120ac`.
- Reference-prediction SHA-256: `eb833f6403593baf5117c66f7696d6fc9bfdc764f6e53c9a6e786223fa1be52b`.
- The new artifact loaded and passed prediction checks on Linux and Windows within absolute tolerance `1e-6`.
- Within-host repeat training produced identical model-hash pairs in 20/20 repeats on each operating system.
- Independently trained cross-platform `hist` models differed in 22,470/22,500 tree dumps, with 9 validation-label mismatches and maximum probability delta 0.0931268.
- The diagnostic `exact` models differed in 22,458/22,500 tree dumps, with 3 validation-label mismatches and maximum probability delta 0.0794334.

This establishes tested serialized-artifact portability and within-host repeatability. It does not identify the native cross-platform training root cause. Production remains on `hist`; no model, baseline, feature, fold or threshold change is justified.

### Exact-head audit and CI update

- PR #453 head before this evidence update: `f5be867198729624bcf801baae151f61037ace83`.
- PR CI run `51939863281`: Format, Lint, Lifecycle, Test Suite, Runtime Smoke and Build/Verify passed. Dependency Audit failed; CI Gate failed.
- Push CI run `51939860478`: the same six engineering stages passed; Dependency Audit and CI Gate failed.
- Scientific Validation run `51939863273`, Product Scope Audit run `51939863285`, and CodeQL run `51939863324` passed. The Scientific Validation result is contract-level evidence, not source-backed acceptance of all worksheet claims.
- The dependency audit on the main-based PR #453 head reports both LightGBM 4.7.0 / `CVE-2026-92786` and Pillow 13.0.0 / `CVE-2026-137940`.
- Independent raw-artifact inspection of PR #452's exact-head containment run `51917082878` found 113 Ubuntu dependencies and 162 Windows dependencies. LightGBM is absent from both reports; each report contains exactly one finding, Pillow 13.0.0 / `CVE-2026-137940`. This verifies containment in those two locks only. Main remains unchanged and still contains both vulnerable pins.

PR #453 remains Draft and unmerged. This update changes documentation only; it does not change code, dependencies, datasets, model artifacts, v0.2.0, acceptance criteria or release status.

## Acceptance disposition

| Claim | Evidence disposition |
|---|---|
| WKS-01 DR24 ingestion | Partial: 200-object live DR24 retrieval and cross-run checkpoint restore passed with 21,365 raw epochs; production QC and full installed workflow acceptance remain incomplete |
| WKS-02 labelled cohort and identity | Blocked: weak-label cohort exists; numeric ID fidelity and physical cross-source identity are not established |
| WKS-03 quality control | Partial: QC code and bounded evidence exist; approved production masks and complete evidence remain outstanding |
| WKS-04 feature engineering | Partial: experimental 142/152-feature pipelines exist; no validated mapping to v0.2 42-feature schema |
| WKS-05 model comparison | Experimental comparison exists; security and independent scientific acceptance remain open |
| WKS-06 calibration | Experimental temperature scaling exists; independent acceptance is not established |
| WKS-07 abstention | Experimental confidence/conformal diagnostics exist; independent risk-coverage acceptance is not established |
| WKS-08 anomaly detection | Not accepted: no labelled anomaly ground truth |
| WKS-09 explainability | Experimental SHAP additivity passed on one sample; scientific interpretation and independent evaluation remain open |
| WKS-10 independent validation | Not accepted: no independent evaluation approval |
| WKS-11 installed application | Partial: hosted Windows build/install smoke evidence exists; complete installed scientific workflow acceptance is not established |
| WKS-12 API and batch processing | Partial: acquisition/API pieces exist; accepted model workflow is not integrated end-to-end |
| WKS-13 reports and outputs | Partial: source and experiment reports exist; complete accepted scientific reporting is not established |
| WKS-14 phase traceability | Documentation exists; full claim-to-deliverable crosswalk still needs review |
| WKS-15 documentation and distribution | Partial: docs and installer artifacts exist; security and release gates remain open |

## Required invariants

1. Keep v0.2.0 frozen: 150 objects, 15 benchmark classes, 42 features, model artifact and historical cutoff.
2. Keep ALeRCE labels described as weak catalogue references, not ground truth.
3. Keep all unverified identifiers quarantined. Never promote positional matches to confirmed identity.
4. Keep unsupported classes out of model claims until source-group support is adequate.
5. Keep SHAP, calibration, abstention and anomaly evidence tied to exact model, dataset, feature and sample hashes.
6. Do not merge a security-containment PR while representing the full dependency audit as clean.
7. Do not publish Preview 6 until every mandatory worksheet claim has exact-release evidence and all required security and scientific gates pass.

## Current decision

**NO-GO.** The source acquisition and research experiments have made measurable progress. The WKS-01 checkpoint-restore sub-check is complete. WKS-02 physical identity, independent evaluation, production model integration, the full dependency audit, and Windows XGBoost parity remain unresolved. No scientific acceptance or Preview 6 release is claimed by this report.
