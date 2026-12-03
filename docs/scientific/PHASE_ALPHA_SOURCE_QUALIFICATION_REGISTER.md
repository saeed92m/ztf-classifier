# Phase Alpha — Scientific Source Qualification Register

**Document ID:** ZTF-ALPHA-DATA-001  
**Status:** Evidence register — candidate sources are not approved training cohorts  
**Last reviewed:** 2026-12-03  
**Scope:** WKS-01 through WKS-04 and prerequisites for WKS-05/WKS-10

## 1. Decision summary

The source portfolio must remain role-separated. No single candidate currently supplies a verified, rights-cleared, representative, independent 15-class training and evaluation cohort.

| Source | Correct role | Current disposition | What it can support | What it cannot support yet |
|---|---|---|---|---|
| ZTF DR24 / IRSA | Raw observation source | Approved source family; exact experiment subsets still require pinning | Source-native acquisition, QC, time/photometry semantics, feature verification | Class labels, independent ground truth, complete transient population |
| StarEmbed ZTF_40k | External variable-star benchmark candidate | Conditional; not approved for project training | Seven-class periodic-variable benchmark; separate known-class OOD experiment | Full 15-class taxonomy, generic transient discovery, DR24-equivalent photometry without reconciliation |
| LEAVES DR1 | Cross-survey supplementary benchmark candidate | Conditional; not approved for commercial training or broad evaluation | Cross-survey robustness and selected variable-star taxonomy checks after rights/identity audit | A homogeneous DR24 cohort, universal truth labels, direct transfer without survey/time harmonization |
| ALeRCE v0.2 snapshot/live TAP | Historical and live reference system | Reference-only | Historical reproduction, reference agreement and drift monitoring | Independent astrophysical ground truth |

**Current Alpha decision:** continue source qualification and deterministic data/feature tests. Do not train a new Preview 6 model yet. The available evidence does not establish a fully approved labelled cohort with a clean independent test population.

## 2. ZTF DR24 — source-native rules

Primary source documents:
- [ZTF Public Data Release 24 release notes](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf)
- [IRSA DR24 HATS light-curve tutorial](https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/)
- [IRSA ZTF mission and data access](https://irsa.ipac.caltech.edu/Missions/ztf.html)

### 2.1 Release scope is not a single homogeneous survey sample

DR24 contains:
- Public Survey light-curve epochs in g/r from MJD 58194.0 through 60970.0 (2018-03-17 through 2025-10-22).
- Private Survey epochs in g/r/i from MJD 58194.0 through 60513.0 (2018-03-17 through 2024-07-22).
- All i-band DR24 epochs are from private survey time.
- The Objects Table seed population is based on reference-image detections and includes public and private program history.

**Required action:** every DR24 experiment must record program/release eligibility where available. Do not describe the entire DR24 population as public-only. Do not pool i-band and public g/r observations without recording the survey-program difference and evaluating its effect.

### 2.2 Released-epoch counts versus all-program counts

IRSA distinguishes:
- `nobsrel` and `ngoodobsrel`: counts for epochs included in the public release.
- `nobs` and `ngoodobs`: counts that can include unreleased epochs from all survey programs.
- Lightcurve-collapsed Objects Table metrics are computed from all epochs, including unreleased observations.

**Required action:** when checking whether a source has enough observations in the public DR24 lightcurve product, use released-epoch fields (`nobsrel` / `ngoodobsrel`) and verify the returned lightcurve itself. Do not use all-program collapsed metrics as a proxy for the released public lightcurve. Preserve both values when available.

### 2.3 Object-table selection is incomplete for transient discovery

The Objects Table is seeded from sources detected in reference-image catalogs. It does not contain every single-epoch transient with no reference-image counterpart. IRSA identifies alert packets as the primary products for mining such transients.

**Required action:** scope the current DR24 Objects Table pipeline as reference-seeded object/lightcurve analysis. Do not claim that it covers the full transient population. A separate alert-stream discovery scope would require its own data model and acceptance decision.

### 2.4 Photometry and time semantics

The DR24 lightcurve schema includes:
- `objectid`, `filterid`, `fieldid`, `rcid`, `objra`, `objdec`, `nepochs`;
- per-epoch `hmjd`, `mag`, `magerr`, `clrcoeff`, `catflags`.

IRSA defines:
- `hmjd` as heliocentric-based MJD at the middle of the exposure, derived from HJD - 2400000.5;
- `mag` as calibrated AB magnitude assuming source colour g-r = 0;
- `magerr` as 1-sigma magnitude uncertainty, excluding zeropoint uncertainty and possible systematic differences against external catalogues;
- `clrcoeff` as a linear colour coefficient that can be applied when source colour is known;
- `catflags` as bit-encoded epoch quality flags.

**Required action:**
1. Keep HMJD named and typed as HMJD. Do not relabel it as geocentric MJD.
2. Record the exposure-midpoint convention.
3. Do not claim that `magerr` contains all calibration/systematic uncertainty.
4. Keep native-colour and colour-corrected photometry as separate data products. No correction may be applied without the required source colour and documented formula.
5. Preserve raw `catflags` and the per-bit interpretation.

### 2.5 Quality flags are not a single Boolean

IRSA states that `catflags < 32768` excludes epochs with bit 15 set (cloud/moon contamination) and describes them as probably usable. It also says that `catflags == 0` is the strict-clean selection. Other bits can encode source-level issues.

Negative `magerr` values are invalid. The current experimental feature path requires `magerr > 0` for inverse-variance calculations.

**Required action:**
- Keep `strict_clean` and `likely_usable` as separate policies.
- Do not interpret `catflags < 32768` as proof that every other quality bit is harmless.
- Keep QC eligibility (`magerr >= 0), feature eligibility (`magerr > 0)) and model eligibility as separate named decisions.
- Run policy sensitivity analyses by class, band, cadence, magnitude and observation count before approving a production policy.
- Retain raw rows and a per-reason exclusion ledger.

### 2.6 Identity and grouping

The current DR24 feature path deliberately accepts one OID, filter, field and quadrant per request. Spatial proximity alone does not prove that two records are the same physical source.

**Required action:** do not combine OIDs or filters into a physical object until a separately validated identity/cross-match record supports it. Preserve source OID, field, quadrant, filter, coordinates, match method, ambiguity and multiplicity.

## 3. StarEmbed ZTF_40k — conditional variable-star benchmark

Primary source:
- [StarEmbed dataset card and files](https://huggingface.co/datasets/StarEmbed/ZTF_40k)
- [StarEmbed paper, arXiv:2510.06200](https://arxiv.org/abs/2510.06200)

Public dataset metadata currently reports 42,585 rows and a 560 MB total package. The dataset card declares MIT and describes four splits: train, validation, test and anom. Its `sourceid` is a Catalina Surveys DR1 identifier; the light curves are curated from ZTF observations and the Catalina Surveys Periodic Variable Star Catalog. The seven in-distribution classes are EW, EA, RRab, RRc, RRd, RS CVn and LPV. The `anom` split contains ten named classes disjoint from the seven training classes.

### 3.1 Scientific scope

This is a useful candidate for a **periodic-variable-star** benchmark. It is not a universal benchmark for the project's 15 classes. Its OOD split tests separation from known, held-out variable-star classes. It does not establish discovery of previously unknown astrophysical phenomena.

### 3.2 Provenance and split blockers

The project’s prior pinned audit reported:
- 42,585 raw rows and 42,583 unique source IDs;
- one repeated ID within Train and one ID shared between Train and Test;
- a group-safe derived candidate created by exclusions, while the publisher’s raw splits remained unchanged.

The project’s prior source review also found a provenance discrepancy: the paper describes DR23, while a public preparation script points to a DR14 HATS source. The latter may be an older or exploratory script; it does not prove the published files came from DR14. The actual released-file lineage remains unresolved.

The repository manifest currently uses `revision = resolve_at_acquisition`. That is not an immutable pin.

**Required action:**
1. Use the exact previously audited revision only after verifying its commit and all five Parquet hashes against the current source.
2. Keep the publisher raw split audit separate from any group-safe derivative.
3. Re-run object-ID uniqueness and cross-split overlap checks on the exact pinned bytes.
4. Reconcile DR23/DR14 lineage with primary generation evidence or the authors.
5. Inspect the exact upstream Catalina catalogue licence and reuse terms. The Hugging Face MIT declaration is important evidence, but must not be treated as proof that every upstream component is sublicensed for all commercial and redistribution uses.
6. Record citation, attribution, allowed model-training use, redistribution restrictions and source lineage in the rights decision.

**Disposition:** strongest current candidate for a bounded seven-class variable-star benchmark, but not approved as a Preview 6 training cohort until the above gates pass.

## 4. LEAVES DR1 — conditional cross-survey benchmark

Primary sources:
- [NADC LEAVES DR1 record, DOI 10.12149/100962](https://nadc.china-vo.org/res/r100962/?lang=en)
- [LEAVES models and codes record, DOI 10.12149/101405](https://doi.org/10.12149/101405)
- [Gaia DR3 variability classifier table and licence](https://gaia.aip.de/metadata/gaiadr3/vari_classifier_result/)

NADC describes LEAVES as a public multi-survey collection built from ASAS-SN, Gaia DR3 and ZTF DR2. The record reports 977,953 variable-star light curves and 134,592 non-variable light curves. Its variable-star taxonomy contains nine subclasses: EA, EW, ROT, RRAB, RRC, CEP, SR, M and DSCT. NADC displays CC BY 4.0 for the LEAVES record.

The published construction method uses source-specific label selection: ASAS-SN and Gaia variable candidates use classification-probability thresholds, while the ZTF periodic-variable component uses a false-alarm-probability threshold. The non-variable set is assembled through offset sky positions and blend filtering. These are catalogue-selected labels and control samples, not a homogeneous set of spectroscopically confirmed truth labels.

The paper also shifts each light curve's time values by subtracting its first/minimum observation time. This preserves relative intervals but removes absolute epoch origin. The packaged data must not be treated as raw DR24 time series.

### 4.1 Rights boundary

The Gaia DR3 variability-classifier table hosted by Gaia@AIP displays CC BY-NC 3.0 IGO. The LEAVES landing record displays CC BY 4.0. These notices do not by themselves prove that every upstream component inside the aggregate LEAVES package can be redistributed or used commercially under CC BY 4.0.

**Required action:** keep a component-level provenance and rights map. Exclude Gaia-derived records from commercial training and redistribution until the applicable upstream rights are clarified in writing. Do not infer source component from class name alone. A legal/rights reviewer must record the decision.

### 4.2 Data-quality and taxonomy blockers

The project’s prior audit of a supplied LEAVES label file reported 81 cross-band label conflicts, 409 unparseable identifiers and a 30-row difference from the publisher's stated aggregate. These figures are prior audit findings, not a fresh re-download result. The exact NADC download has not been re-hashed in this review.

**Required action:**
1. Retrieve the exact official file only after reviewing size and storage needs; compute SHA-256 and compare row counts.
2. Preserve all source rows. Do not silently resolve cross-band conflicts.
3. Keep parent classes and leaf classes separate; do not flatten the taxonomy into ten or thirteen peer classes.
4. Preserve unparseable and unmatched identifiers in a ledger.
5. Verify object identity before grouping light curves across surveys.
6. Keep the ASAS-SN, Gaia and ZTF components separately identifiable.
7. Build a documented taxonomy crosswalk with astrophysical review before any class-level metric is computed.

**Disposition:** supplementary cross-survey robustness candidate only. Not approved for commercial model training or direct DR24 transfer.

## 5. ALeRCE — reference lane

The frozen v0.2 benchmark is based on 150 objects, 15 ALeRCE reference classes and 42 features. The repository data card and reproducibility manifest explicitly state that ALeRCE labels are not ground truth.

**Required action:** preserve ALeRCE as a historical/reference-system lane. Record the exact snapshot or query, service/schema version, retrieval timestamp and response hash. Report reference agreement separately from externally labelled accuracy. Do not use the ALeRCE output as an independent test label for a model trained or selected against the same output.

## 6. Required source-qualification gates

| Gate | Required evidence | Fail-closed outcome |
|---|---|---|
| SQ-01 Source pin | Immutable revision/release, exact file list, SHA-256 and retrieval record | NOT_VERIFIED |
| SQ-02 Rights | Source-specific terms, upstream component rights, attribution and commercial/redistribution decision | BLOCKED |
| SQ-03 Label semantics | Label origin, selection threshold, taxonomy version, confidence/quality and limitations | NOT_VERIFIED |
| SQ-04 Identity | Canonical IDs, cross-match method, match radius/epoch, ambiguity and unmatched ledger | NOT_VERIFIED |
| SQ-05 Split integrity | Object-level uniqueness, duplicate detection, group split, overlap report and split hashes | BLOCKED |
| SQ-06 Time/photometry | Time scale, exposure convention, filters, magnitude system, error semantics and corrections | NOT_VERIFIED |
| SQ-07 Selection effects | Sky, magnitude, cadence, band, source and class inclusion/exclusion analysis | NOT_VERIFIED |
| SQ-08 Independent evaluation | Untouched objects and a predeclared metric/report protocol | BLOCKED |
| SQ-09 Reproduction | Exact commands, code commit, environment, input/output hashes and machine-readable report | NOT_VERIFIED |

A source may pass one gate and fail another. For example, public availability does not pass rights review; a valid licence does not validate label truth; unique IDs do not prove physical identity; and successful retrieval does not prove scientific completeness.

## 7. Recommended Alpha execution order

1. Freeze the current repository manifests and obtain the exact StarEmbed revision and prior audit artifact metadata.
2. Re-run the bounded StarEmbed integrity audit on pinned bytes; do not train.
3. Resolve StarEmbed source lineage and catalogue terms. If unresolved, keep it benchmark-only or exclude it from training.
4. Reconcile LEAVES source-file hashes, component provenance, row counts, conflicts and rights. Do not download the full 4 GB archive as a first step.
5. Complete the DR24 public/private and released/unreleased observation contract, then run deterministic source-native QC tests.
6. Validate 42-feature v0.2 reproduction separately from the experimental 56-slot DR24 feature schema.
7. Freeze a label ontology and object-level split protocol.
8. Approve a bounded labelled cohort only after the Project Owner's explicit rights and scope decision.
9. Only after those gates, register a training/validation/calibration/test experiment and run it.

## 8. Current stop conditions

Do not:
- train a Preview 6 model from a source with unresolved rights or label provenance;
- merge StarEmbed, LEAVES, ALeRCE and DR24 into one label table without source-specific mapping and identity evidence;
- call StarEmbed's held-out known classes generic astrophysical anomalies;
- call LEAVES non-variable controls independently confirmed non-variables;
- treat all DR24 observations as public observations;
- use all-program collapsed Objects Table metrics as proof that the public light curve contains the same observations;
- treat `catflags < 32768` as a universal clean-data rule;
- claim that DR24 Objects Table coverage is complete for transients;
- modify the frozen v0.2.0 artifacts or the accepted UI.

## 9. Evidence references

- IRSA ZTF DR24 release notes, especially Sections 2, 5, 9, 10 and 12: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf
- IRSA DR24 HATS tutorial: https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/
- StarEmbed dataset card: https://huggingface.co/datasets/StarEmbed/ZTF_40k
- StarEmbed paper: https://arxiv.org/abs/2510.06200
- LEAVES NADC record: https://nadc.china-vo.org/res/r100962/?lang=en
- LEAVES models and codes record: https://doi.org/10.12149/101405
- Gaia DR3 variability classifier licence: https://gaia.aip.de/metadata/gaiadr3/vari_classifier_result/


## 10. Frozen v0.2.0 — statistical interpretation limits found in the repository

Primary repository evidence:
- `docs/MODEL_CARD.md`
- `reports/tables/reproducibility_manifest_v0.2.json`
- `reports/tables/final_reproducibility_manifest_v0.2.json`
- `src/ztf_classifier/models/calibration.py`
- `src/ztf_classifier/models/conformal.py`
- `docs/scientific/LOCAL_ARTIFACT_VALIDATION.md`

### 10.1 What is reproducibly recorded

The repository records a 150-object, 15-class, 42-feature v0.2 benchmark. The reproducibility manifest records 5-fold StratifiedKFold, random_state 42, and a separate chronological object-level evaluation. The reported OOF metrics are historical benchmark results against ALeRCE reference labels, not independent astrophysical accuracy.

The freeze manifest records SHA-256 values for the feature matrix, feature schema, model config and reproducibility manifest. Those hashes protect the recorded files when the files are available. They do not authenticate the missing original production model weights.

### 10.2 Calibration metric limitation

The recorded v0.2 manifest states that temperature scaling was fitted on OOF predictions. The current `TemperatureScaler.fit` implementation fits the temperature and computes raw/calibrated log loss on the same probability matrix passed to it.

Unless the original experiment record proves a separate untouched evaluation set, the reported post-calibration log-loss/Brier/ECE values must be treated as calibration-sample diagnostics. They must not be presented as independent post-calibration performance.

**Alpha action:** register separate training/model-selection, calibration-fit, calibration-diagnostic and final-test roles. Fit the calibrator only on the calibration partition. Report final calibration performance only on an untouched test partition or through a predeclared nested/cross-fitted protocol.

### 10.3 Conformal coverage limitation

The current `EmpiricalConformalPredictor.fit` computes a quantile from the supplied scores and then calculates empirical coverage on those same supplied examples. The repository manifest correctly states that the v0.2 diagnostic has no deployment coverage guarantee.

Same-sample coverage is descriptive. It is not an independent coverage test and does not establish a deployment guarantee.

**Alpha action:** preserve the historical diagnostic. For a new approved cohort, use a predeclared calibration partition to set the conformal threshold and an untouched test partition to estimate coverage, set size and subgroup behavior. State the exchangeability assumptions and the effect of temporal/source shift. Do not retrofit a guarantee onto v0.2.

### 10.4 OOD and scientific anomaly limitation

The v0.2 manifest records IsolationForest without target labels and labels the result diagnostic. The repository separately distinguishes scientific anomaly from model OOD.

**Alpha action:** evaluate OOD only against a declared held-out distribution-shift benchmark. Evaluate astrophysical anomaly detection as a separate scientific task with a defined target population, expert/catalogue review, false-positive burden and case-level evidence. Do not interpret the StarEmbed known-class OOD split as proof of new-phenomenon discovery.

### 10.5 Frozen production artifact authentication — deferred legacy item

The Model Card and local audit procedure state that the original schema-1.0 production artifact has not been recovered and independently authenticated in accessible repository evidence. The local audit checks file presence and internal hash consistency, but it cannot authenticate the artifact against an independently trusted original model-weight hash.

Issue #282 records an explicit Project Owner decision to defer recovery of the original v0.2.0 production artifact until after the Preview 6 milestone. This recovery is not a separate AP-02-140503 acceptance claim. Phase Alpha must preserve this limitation and must not silently reopen that deferred work.

**Alpha treatment:** retain the v0.2.0 dataset/feature/model identity as a frozen historical reference, do not claim the production weights are authenticated or available, and do not use the lab-smoke artifact as a substitute. WKS-05 for any new model must use a separately versioned model trained only after a labelled cohort is approved. Reopening legacy artifact recovery requires a separate Project Owner scope decision.

### 10.6 Baseline disposition

Do not change v0.2.0 to resolve these limitations. Preserve its historical results as they are, with their correct reference-label and diagnostic interpretation. Any new method, split, calibrator, conformal policy or model must have a new version, independent evidence and its own reproducibility manifest.


## 11. StarEmbed pinned audit artifact — re-opened and verified (2026-12-03)

The prior GitHub Actions audit artifact from run [46615079358](https://github.com/saeed92m/ztf-classifier/actions/runs/46615079358) was downloaded and inspected in this review. Its acquisition evidence records:
- Exact Hugging Face revision: `33046797fb619f93a991aa4e38a9dc36f27e2d24`.
- Five Parquet artifacts with matching SHA-256 records.
- Audit code version: `50154c5cd0c97376c6eb6732d470058269e1c5eb`.
- Acquisition timestamp: `2026-12-01T09:20:25.887270+00:00`.

The benchmark registry has now been updated to use this exact revision instead of resolving a moving revision at acquisition. The adapter contract test has also been changed to require the exact pin.

### 11.1 Exact source artifact hashes

| Split file | Rows | Size (bytes) | SHA-256 |
|---|---:|---:|---|
| `train-00000-of-00002.parquet` | 14,524 | 190,160,980 | `6a84a4fe8706fa6cff2a908a2b3a0a89bab6e7d564fb53ebd56491757a8746bc` |
| `train-00001-of-00002.parquet` | 14,523 | 189,528,643 | `73cdd608cc3c8e102817317e51fc079fff52de6f46bdcd0ed9a3a4e708cd672d` |
| `validation-00000-of-00001.parquet` | 4,150 | 55,402,738 | `7652e00b09babff33f7a0ebcd3294e4854963b59f0c0d533115300c2aee64726` |
| `test-00000-of-00001.parquet` | 8,301 | 107,760,087 | `4ef77d676d399f8ceb2d6ab9caa652206309e590ebf7196f4477443fb8fe7d2c` |
| `anom-00000-of-00001.parquet` | 1,087 | 15,099,023 | `716f053acf17ff7697ec07fc886d75bc1440545f3c84459373541b566a0c83b1` |

All five files share schema SHA-256 `1d26739e4ea070ad2478f059219f184d5a3876c5c45a76abe7db9e72874548d2`. The audit verified five artifact hashes. The evidence artifact is retained as a small audit report, not as the 560 MB dataset.

### 11.2 Raw publisher split — explicit FAIL

The exact pinned source contains 42,585 rows and 42,583 unique source IDs. The raw audit reports:
- One duplicate source ID within Train: `CSS_J164349.2+401208`.
- One source ID shared between Train and Test: `CSS_J051729.2+083846`.
- Raw split sizes: Train 29,047; Validation 4,150; Test 8,301; anom 1,087.

The raw publisher files and split assignments must remain unchanged. The raw snapshot is **FAIL** for object-level split isolation. The two source IDs and the raw failure must remain visible in the evidence ledger.

### 11.3 Group-safe derived candidate — bounded eligibility only

The prior audit created a separate, non-mutating candidate that:
- preserves the publisher's four split roles;
- requires both g and r bands;
- requires at least 32 valid observations across both bands after point-level validation;
- excludes every occurrence of duplicate or cross-split source IDs;
- does not transform timestamps or feature values.

Candidate sizes:
- Train: 27,996
- Validation: 3,967
- Test: 7,953
- anom: 1,039

The candidate retains all seven in-distribution classes in Train/Validation/Test and all ten declared OOD classes in anom. Its per-split source-ID SHA-256 values are recorded in the audit report. The candidate is `READY_FOR_FEATURE_ADAPTER`, not an approved training cohort. It has not undergone feature extraction, model training, calibration or evaluation.

The candidate differs from the paper's Table 1 by -5 Train, -1 Validation and -4 Test records. The audit attributes this to six point-quality exclusions after the published g/r-presence totals and four duplicate occurrences removed for split isolation. The original publisher files remain unchanged.

### 11.4 Time compatibility remains NOT VERIFIED

The source audit records:
- StarEmbed source column: `mjd`;
- time scale: not specified in the dataset card or paper;
- heliocentric correction: not established;
- DR24 comparison column: `hmjd`, heliocentric-based MJD at exposure midpoint;
- no time conversion was applied;
- source-to-DR24 time compatibility: `NOT_EQUIVALENT`.

Do not map StarEmbed MJD directly to DR24 HMJD or to the frozen v0.2 time contract. A time conversion or transfer claim requires a documented scale, epoch convention, correction and numerical validation.

### 11.5 Updated disposition

The registry revision is now pinned and the exact source artifact hashes are available. This resolves the moving-revision problem only.

WKS-02 remains **BLOCKED** because the raw publisher split fails isolation, source-release lineage remains unresolved, and upstream rights are not fully approved. The group-safe candidate is a separate research candidate, not a PASS. The seven-class benchmark scope remains narrower than the 15-class project taxonomy. No training or model evaluation has been performed.


## 12. Upstream catalogue rights — official terms cross-check

Additional official source checked:
- [CDS General Terms and Conditions, updated 2026-01-07](https://cds.unistra.fr/legals/)
- [VizieR Catalina catalogue record J/ApJS/213/9](https://vizier.cfa.harvard.edu/viz-bin/VizieR-2?-kw.cat=2250)
- [Catalina catalogue DOI](https://doi.org/10.26093/cds/vizier.22130009)

CDS states that each dataset has its own applicable user licence and that reuse must comply with that dataset-specific licence. The VizieR catalogue record identifies the Catalina Surveys periodic-variable catalogue and its DOI, but the accessible catalogue summary does not expose a clear licence grant for commercial redistribution or model training.

**Decision:** the StarEmbed Hugging Face MIT declaration is recorded as the publisher's declared licence, not as final proof that every upstream catalogue component is cleared for commercial use. The exact CSDR1/VizieR table terms and the rights to distribute derived Parquet files or train commercial models remain unverified. Keep WKS-02 BLOCKED until the applicable table-specific terms are inspected or the data provider confirms the permitted use in writing.

For LEAVES, the NADC record's CC BY 4.0 statement and the Gaia DR3 variability-classifier table's CC BY-NC 3.0 IGO statement must be treated as separate rights evidence. Do not assume the aggregate LEAVES licence overrides an upstream component's restrictions. Any Gaia-derived rows remain excluded from commercial training and redistribution until written clarification is obtained.


## 13. v0.2.0 benchmark sample-size limitation

The frozen benchmark has 150 objects, with 10 objects per class. This is useful for a small, controlled historical benchmark and regression reference. It is not enough to support strong claims about class-wise population performance.

For a class recall estimate of 5/10, the two-sided 95% Wilson interval is approximately 0.237–0.763. Even a small number of changed predictions causes a large movement in class metrics. A five-fold split also places only about two objects per class in each fold.

**Alpha action:**
- Keep the 150-object v0.2.0 benchmark as a frozen historical reference and regression baseline.
- Report class-wise uncertainty intervals and the actual denominator for every class.
- Use object-level stratified bootstrap intervals for aggregate metrics, with the bootstrap design and random seed recorded.
- Do not use this sample alone to claim broad survey-population generalization or to tune a production operating threshold.
- Determine the required independent-cohort size from a predeclared target precision, expected class prevalence and acceptable confidence interval width. Do not choose sample size after seeing model results.
