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

The official NADC LEAVES DR1 record explicitly lists **CC BY 4.0**. The licence permits commercial reuse and adaptation subject to attribution, a link to the licence and indication of changes. The exact published label CSV was previously retrieved in the WKS-02 audit: 34,523,288 bytes, SHA-256 `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`. The bounded audit artifact records an exact hash match.

The Gaia DR3 variability-classifier table hosted by Gaia@AIP displays CC BY-NC 3.0 IGO. The LEAVES record's CC BY 4.0 is evidence for the LEAVES dataset as published, but the relationship between the aggregate licence and the upstream Gaia component has not been independently clarified.

**Required action:** retain component-level provenance. The audited ASASSN-V-only pilot excludes GaiaID rows. Keep Gaia-derived records outside commercial training and redistribution until written clarification is obtained. Preserve LEAVES attribution and change notices. Do not infer source component from class name alone.

### 4.2 Data quality, taxonomy and bounded DR24 association

The pinned LEAVES CSV audit records:
- 1,112,515 ID/Band label rows; 1,100,564 unique IDs; 13 distinct class strings; zero null cells; zero exact duplicate rows.
- 81 IDs with conflicting labels; all 81 are ASASSN-V.
- 409 unparseable ASASSN-V designations; 375 have declination seconds equal to 60.0 and 34 have right-ascension seconds equal to 60.0. Preserve the original IDs. Do not normalize them by rounding. The upstream ASAS-SN catalogue has separate decimal J2000 coordinate fields that may support a canonical-coordinate workflow after source rights and provenance are verified.
- 475,303 unique ASASSN-V IDs; 474,813 remain after excluding the 81 conflicted and 409 unparseable IDs.

The apparent **30-count difference** is not evidence of 30 missing objects. The NADC summary reports light-curve counts (977,953 variable plus 134,592 non-variable = 1,112,545), while the downloaded CSV has ID/Band label-row grain. The available evidence does not prove these are the same counting unit. Keep the numerical difference recorded as unreconciled; do not infer missing objects or a source defect.

The 13 CSV strings are not 13 independent leaf classes. The published hierarchy describes six superclasses and nine subclasses, plus Non-var. The observed strings are consistent with:
- EB → EA/EW
- RR → RRAB/RRC
- LPV → M/SR
- ROT, CEP and DSCT appearing at both hierarchy levels

Preserve the original label level. Do not map a superclass to a leaf class without additional evidence.

A separate class-stratified association pilot is also documented in [PR #338](https://github.com/saeed92m/ztf-classifier/pull/338), workflow run [46591449169](https://github.com/saeed92m/ztf-classifier/actions/runs/46591449169), artifact [15459359384](https://github.com/saeed92m/ztf-classifier/actions/runs/46591449169). I re-downloaded the 80,546-byte ZIP (416,485 bytes uncompressed) and verified its SHA-256: `72a3c88c325bd81a46ef9890434ee696ba32a9d4da0f13c6f84cba47c6f26f7a`.

The stratified pilot contains 90 ASASSN-V sources: ten each from CEP, DSCT, EA, EW, M, ROT, RRAB, RRC and SR. It is balanced across those nine leaf classes, but it excludes Non-var, GaiaID, ZTFJ and AP namespaces and is not a full 15-class sample. Its DR24 candidate search returned 470 unique OIDs, with zero query errors and zero shared OIDs across the sampled source IDs. 47/90 sources had at least one candidate within 10 arcsec; 41/90 had at least one within 1 arcsec. Of those 41, 38 had multiple candidates within 1 arcsec; six sources had candidates only in the 1–10 arcsec envelope; 43 had no candidate within 10 arcsec. No proper-motion propagation was applied and all candidates remain unconfirmed physical identities.

A bounded DR24 association pilot is documented in [PR #338](https://github.com/saeed92m/ztf-classifier/pull/338), workflow run [46424633726](https://github.com/saeed92m/ztf-classifier/actions/runs/46424633726), and same-filter OID probe [46427082638](https://github.com/saeed92m/ztf-classifier/actions/runs/46427082638). The evidence artifact was re-downloaded and inspected in this review.

Pilot findings:
- Fixed sample: 100 ASASSN-V IDs, seed 20261130; not stratified or representative. Class counts include SR 55/100, EW 13, EA 12, ROT 7, RRAB 6, M 4 and RRC 3.
- 701 candidate DR24 OIDs. 64/100 source IDs have at least one candidate within 10 arcsec; 50/100 have a candidate within 1 arcsec; 36/100 have none within 10 arcsec.
- Of the 50 sources with a candidate within 1 arcsec, 44 have multiple candidates within 1 arcsec. Only six have exactly one candidate within 1 arcsec; five of those also have other candidates in the 1–10 arcsec envelope.
- 146 eligible g/r candidates within 1 arcsec have `ngoodobsrel > 0`; 16 i-band candidates were excluded from the g/r probe.
- The bounded Lightcurves probe returned 10/10 selected OIDs, 3,668 epochs and 3,096 epochs with `catflags == 0`. Epoch counts matched Objects Table metadata.
- A same-filter diagnostic retrieved two `zg` OIDs for each of five sources. Each pair has different field/rcid values and 0.034–0.133 arcsec positional separation. This is consistent with ZTF's per-filter/field/quadrant OID design; it does not prove physical identity.

Every pilot record retains `identity_confirmed=false`. No proper-motion propagation or independent astrophysical adjudication was performed. The sample is class-imbalanced and cannot support a population-level match-rate claim.

**Required action:**
1. Preserve the exact CSV hash and audit report.
2. Keep all 81 conflicts and 409 unparseable IDs in the exclusion ledger.
3. Resolve the 30-count grain difference only with a publisher-provided per-light-curve inventory or written clarification.
4. Use canonical catalogue coordinates rather than parsing malformed designations, if the source and rights are verified.
5. Define an uncertainty-aware source-to-OID association policy. Do not use nearest-only matching or collapse OIDs based only on angular separation.
6. Obtain independent expert/catalogue adjudication for a fixed, class-aware sample; include proper-motion and epoch effects.
7. Keep the 100-source pilot and 10-OID retrieval as bounded diagnostic evidence only.

**Disposition:** the LEAVES record licence and source-file hash are verified; the ASASSN-V-only source audit and bounded DR24 retrieval are PARTIAL. The cohort is **not approved for model training or independent evaluation** because physical identity is unconfirmed, label conflicts remain excluded, the fixed sample is not representative, and label semantics are catalogue-derived. GaiaID records remain excluded pending component-rights clarification.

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


## 14. ZTF Bright Transient Survey (BTS) — conditional spectroscopic reference lane

Primary sources:
- [Official BTS overview](https://sites.astro.caltech.edu/ztf/bts/bts.php)
- [ZTF BTS survey page](https://www.ztf.caltech.edu/ztf-bts.html)
- [BTS Sample Explorer documentation](https://sites.astro.caltech.edu/ztf/bts/explorer_info.html)
- [TNS public-data and download FAQ](https://www.wis-tns.org/content/faq)
- [IRSA public-data terms](https://irsa.ipac.caltech.edu/data_use_terms.html)

The official BTS page describes a large spectroscopic transient programme. The current overview reports 11,870 spectroscopically confirmed transients brighter than 19 mag (11,726 supernovae and 144 other transients). This is strong candidate evidence for an **independent spectroscopic transient-evaluation lane**.

### 14.1 Scientific value and limits

BTS is not a complete sample of all ZTF objects:
- It is primarily an extragalactic transient programme and does not aim to be complete for Galactic events or non-transients.
- Spectroscopic follow-up is magnitude- and resource-limited. The survey's stated bright limits and follow-up strategy create a selection function.
- The BTS overview notes that basic type classifications are reliable but subtype completeness is lower.
- Some displayed class counts are hierarchical and overlap; for example, subtype counts may be included in parent categories.
- The Sample Explorer is dynamic. Its current page includes a note that the database is reverted to March 2026. A reproducible experiment must pin and hash the exact snapshot used.

**Permitted scientific role:** a separate, spectroscopically labelled reference/test lane for supported extragalactic transient classes after identity, taxonomy and rights review. BTS cannot provide a universal 15-class training cohort and cannot validate Galactic-variable or AGN performance.

### 14.2 Third-party BTS cross-match candidates

Two public candidates have been identified in the prior source audit:
- [Hugging Face `hombit/ztf-bts-xmatch`](https://huggingface.co/datasets/hombit/ztf-bts-xmatch): the inspected page reported 10,311 rows and 35 type values, but its dataset card had an incomplete TODO description and no explicit data-file licence was verified.
- [Zenodo record 10.5281/zenodo.21628415](https://doi.org/10.5281/zenodo.21628415): the prior audit reported 6,221 classified sources (5,113 AGN, 1,042 SN and 66 TDE). The SN/TDE labels cite BTS/TNS/manyTDE sources; the AGN labels are catalogue-derived rather than spectroscopic. The exact data-file reuse licence was not verified.

The official BTS page and TNS FAQ establish public access paths, but the pages inspected do not by themselves establish a commercial reuse licence for every classification record or cross-matched file. IRSA's no-restriction statement for public archive data applies to public IRSA data; it does not automatically license third-party classification tables.

### 14.3 Required qualification

1. Obtain an immutable source revision and hashes for the exact table/files.
2. Verify dataset-specific and upstream rights for commercial use, redistribution and model training.
3. Preserve the distinction between spectroscopic classifications, catalogue-derived labels and uncertain/provisional types.
4. Audit all 35 candidate type strings and map them to the project taxonomy without flattening parent/leaf classes.
5. Quantify magnitude, sky, host, cadence, follow-up and class-selection effects.
6. Match BTS ZTF IDs and coordinates to DR24 OIDs using an uncertainty-aware, epoch-aware method. Preserve ambiguous and unmatched records.
7. Keep an untouched object-level test set and report BTS-only metrics separately from variable-star and ALeRCE lanes.

**Disposition:** high-value candidate for a transient-only independent test set; not approved for download, redistribution, training or Preview 6 acceptance until exact file rights, source identity and taxonomy are verified. No BTS data were downloaded or admitted in this review.



## 15. Gaia DR4 variability classifier — new conditional weak-label lane (2026-12-05)

Primary sources:
- [Gaia DR4 documentation, release 1.0](https://gea.esac.esa.int/archive/documentation/GDR4/)
- [Gaia DR4 Section 15.4 — General classification](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_cls/)
- [Gaia@AIP table metadata: `gaiadr4.vari_classifier_result`](https://gaia.aip.de/metadata/gaiadr4/vari_classifier_result/)
- Chornay et al., [Gaia Data Release 4: Supervised Classification of Variable Sources](https://arxiv.org/abs/2612.02893)

Gaia DR4 documentation release 1.0 is dated 2026-11-30. Section 15.4 describes supervised classifier scores for 48 variability classes and subclasses for nearly 278 million candidate variables. A subset of approximately 26 million sources receives a single best-class assignment. The table has multiple rows per source where multiple classifiers are used. The Gaia@AIP metadata reports 315,099,329 rows, 54 columns, and a size of 69.9 GB.

Relevant columns include `source_id`, `classifier_name`, `classifier_best_class_name`, `classifier_best_class_prob`, and `used_in_training`. The table is licensed CC BY-NC 3.0 IGO.

**Correct role:** a separate weak-label/candidate-prioritisation lane for permitted non-commercial research. Preserve classifier identity, source-native class probabilities, and `used_in_training`. Exclude `used_in_training=true` from held-out comparison. Use one documented classifier/version per experiment. Do not treat `used_in_training=false` outputs as independent ground truth: the outputs remain supervised classifier results with inherited training-label and class-imbalance limitations.

**Rights:** do not use these records in commercial training, product distributions, or a commercial model artifact unless the rights holder grants a separate applicable permission. The dataset's NC licence requires a separate rights lane.

**Taxonomy:** Gaia's 48 class/subclass scheme does not map one-to-one to the frozen 15-class ALeRCE reference taxonomy. Store source-native labels and probabilities. Add a target class only after a domain specialist reviews the exact definition. Otherwise use `UNMAPPED`.

**Disposition:** CONDITIONAL — weak-label/research only. Not independent evaluation and not a qualified training cohort for the current product.

## 16. PLAsTiCC unblinded data — simulation-only lane (2026-12-05)

Primary sources:
- [PLAsTiCC unblinded dataset, Zenodo DOI 10.5281/zenodo.2539456](https://zenodo.org/records/2539456)
- [PLAsTiCC challenge overview](https://plasticc.org/)
- [PLAsTiCC dataset paper](https://arxiv.org/abs/1810.00001)

The Zenodo record declares CC BY 4.0. The challenge describes realistic LSST simulations of transient and variable phenomena. It is not a set of observed ZTF sources.

**Correct role:** test data adapters, feature/model interfaces, experiment manifests, grouped-split code, calibration, abstention, anomaly and explainability tooling in a simulation environment. Register every such experiment as `SIMULATION_ONLY`.

**Prohibited claims:** do not use PLAsTiCC to claim real ZTF model performance, observational selection correction, real-sky anomaly discovery, or independent generalisation to DR24. Keep its taxonomy separate from the frozen 15-class project taxonomy unless a reviewed mapping exists.

**Disposition:** APPROVED for clearly labelled software/method tests only. Not a real-data cohort and not a substitute for WKS-02 or WKS-10.

## 17. OGLE variable-star catalogue terms — limited non-commercial lane (2026-12-05)

Primary source:
- [OGLE Atlas of Variable Star Light Curves — Terms of Use](https://ogle.astrouw.edu.pl/atlas/terms.html)

The inspected terms state that content may be used only for non-commercial scientific or educational activities.

**Correct role:** a separate specialist variable-star reference lane after exact catalogue/release pinning, label semantics review, object identity validation, and an applicable project-level non-commercial-use decision.

Do not mix OGLE records into a commercial training cohort. Preserve the original OGLE class names and literature references. Map only exact, reviewed class definitions to the project's frozen taxonomy; otherwise use `UNMAPPED`.

**Disposition:** CONDITIONAL — non-commercial scientific/educational use only. No OGLE rows were downloaded or admitted in this review.

## 18. BTS dynamic-count update (2026-12-05)

The official BTS overview is a dynamic page. The indexed result retrieved on 2026-12-05 reports 11,871 spectroscopically confirmed transients brighter than 19 mag: 11,727 supernovae and 144 other transients. This replaces the older approximate count in this register for current context only. It does not identify a frozen data release or prove that the current table may be redistributed or used for model training.

The sample remains selection-limited and transient-focused. Use an immutable BTS/TNS snapshot for any experiment. Keep the spectroscopic classification lane separate from variable-star and ALeRCE reference lanes.

## 19. Evidence update — source-backed workflow 47499531414 (2026-12-05)

The following retrievals succeeded on main commit `56f502f70e82eaa03c36dc8fa58c643a27da4917`:

- DR24 Objects Table: 150 unique OIDs, response SHA-256 `4cc5827cd077252ceca99af587e4091e5cb5b4e7ca00a45d0d3a07bbfaaa52c7`.
- Live ALeRCE: 150 unique OIDs, response SHA-256 `5ecdeff0edc52bd7ba920acdf2a28847aa0ed7826d48c15671b1c3db493b8e7d`.
- Frozen historical ALeRCE archive: MD5 `f0c8c47fb530613718a3cf0c4678a3e4`, SHA-256 `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`; the three expected archive members were present.

The DR24 smoke sample was selected lexicographically. All 150 rows came from one HATS spatial partition (`Norder=3, Npix=257`). The sample is suitable only for connectivity/schema checks. It is not sky-representative or suitable for population, feature, or model-performance claims.

The live ALeRCE response contains eight classes and two classifier-version values (143 rows `lc_classifier_1.1.13`, 7 rows `hierarchical_rf_1.1.0`). It remains reference-system output and is not ground truth. The mixed versions require source interpretation before comparative use.

**Status impact:** these results verify retrieval and content-addressed evidence only. They do not change WKS-01 from PARTIAL or WKS-02/WKS-05/WKS-10 from BLOCKED/NOT_VERIFIED. They do not approve training.

See [Phase Alpha Think-Tank Decision Review — 2026-12-05](PHASE_ALPHA_THINK_TANK_DECISION_REVIEW_2026-12-05.md) for the complete decision, cross-match protocol, cohort criteria, and ordered execution plan.

## 20. ASASSN-V 270-object DR24 association pilot — artifact reinspection (2026-12-05)

Source PR: [#369](https://github.com/saeed92m/ztf-classifier/pull/369).  
Workflow: [47496965657](https://github.com/saeed92m/ztf-classifier/actions/runs/47496965657).  
Artifact: `wks02-asassn-v-dr24-candidate-audit`, ID `15923740873`, SHA-256 `08ebbf8d239188e2b23fa687d387002c5b13198635144833bc126e1a8df7d63f`.

The artifact ZIP was downloaded again and its SHA-256 matched the GitHub artifact digest. All four contained files were independently hashed:

| File | SHA-256 |
|---|---|
| `asassn_v_sample.csv` | `f42672d616f2e9103ad2580f8fd88534ec3e7c516a96b63da30ad2c0ce9a6f42` |
| `dr24_candidate_rows.csv` | `470b4d8d629a6aab5a2b209e9ff78331fd4a07c15d7b69e2d5e175735b4d42e9` |
| `dr24_selected_oid_candidates.csv` | `1bdded3d92b5d5a1d009c9f88e0b86f6aa2b0e2c4ebdebc94b913c0e1d4155d8` |
| `manifest.json` | `1f34c1b20fe1bccead513c475eb664535eaac4faff57b65d04de7140c2b965f5` |

Reinspection confirms:

- The source scope is ASASSN-V only: 487,254 rows and 475,303 unique source IDs.
- The audit excludes 81 IDs with conflicting class labels, leaving 475,222 eligible IDs.
- The fixed sample contains 270 objects: 30 each from CEP, DSCT, EA, EW, M, ROT, RRAB, RRC and SR. Seed: `20261204`. Sample-ID SHA-256: `b89a539409f40516f23c8261d202ea1566fb3e6793cdf09019cd2ad3cc801a03`.
- DR24 returned 1,714 candidate rows and 1,714 unique OIDs; query errors: zero.
- 159/270 sources had a positional candidate within 10 arcsec. 120/270 had at least one candidate within 1 arcsec.
- The primary selection retained 202 unique OIDs across 117 source groups: 113 g-band and 89 r-band OIDs. No selected OID was shared by multiple sampled source IDs.
- Every selected association remains `POSITIONAL_CANDIDATE_NOT_CONFIRMED`. The manifest records `identity_approval=NOT_GRANTED` and `training_approval=NOT_GRANTED`.
- No DR24 light curves were retrieved. No training, calibration or model evaluation was performed.

The sample is class-stratified over nine ASASSN-V leaf classes. It is not a representative sample of all DR24 objects or the full 15-class project taxonomy. Positional agreement does not prove physical identity. No proper-motion propagation or independent astrophysical adjudication was performed.

**Disposition:** this is a reproducible cross-match diagnostic and a useful source-native OID candidate list for future, label-blind DR24 ingestion/feature tests. It does not pass WKS-02, approve the source-to-OID associations, or authorize training. Keep the 81 conflicts, unmatched records and ambiguous associations visible.



## 21. Preview 6 project use purpose — non-commercial research preview (2026-12-05)

**Project Owner decision:** `NONCOMMERCIAL_RESEARCH_PREVIEW`.

Preview 6 is intended for non-commercial scientific research and evaluation. This project-level decision narrows the intended use. It does not grant rights to any source and does not approve a dataset for training.

### 21.1 Project-level restrictions

- Do not use this research-preview workflow for paid services, commercial customer delivery, monetized outputs, or commercial model training.
- Do not redistribute source datasets, derived datasets, model weights, or model artifacts unless the exact applicable licence or written permission allows that action.
- Do not assume that a project-level non-commercial purpose overrides dataset-specific, upstream, institutional, or third-party terms.
- Keep source provenance, licence evidence, label semantics, identity decisions and taxonomy mappings separate for each source.
- Non-commercial permission does not establish scientific validity, physical identity, taxonomy compatibility, split integrity or training approval.

### 21.2 Source-specific rights disposition under this purpose

| Source lane | Current rights position | Scientific role | Preview 6 disposition |
|---|---|---|---|
| ZTF DR24 | Public archive access; exact reuse obligations and acknowledgement requirements remain applicable | Observation/photometry source, not a class-label source | Conditional ingestion; no labelled-cohort approval |
| Gaia DR4 variability classifier | CC BY-NC 3.0 IGO | Weak-label/candidate-prioritisation only; not independent truth | Conditional non-commercial research lane; preserve classifier/version and training-use metadata |
| OGLE | Terms inspected restrict use to non-commercial scientific or educational activities | Variable-star reference lane | Conditional; pin exact release and qualify identity/taxonomy |
| StarEmbed / CSDR1 | StarEmbed declares MIT, but upstream CSDR1/VizieR rights and lineage remain unresolved | Seven-class exploratory benchmark candidate | Not approved for training until upstream terms and lineage are resolved |
| LEAVES | Aggregate CC BY 4.0 statement does not resolve every upstream component; Gaia-derived components have NC terms | Multi-survey candidate reference | Component-level rights review required; no training approval |
| BTS / TNS | Exact snapshot and third-party classification-file rights remain unverified | Spectroscopic transient reference candidate | Candidate lane only; no download, redistribution or training approval from this decision |
| PLAsTiCC | Zenodo record declares CC BY 4.0 | Simulated LSST data for software/method tests | Simulation-only; never real-ZTF validation |
| ALeRCE | Frozen historical reference and live classifier output have distinct provenance and use conditions | Historical/reference comparison; not independent ground truth | Keep separate from training unless exact rights and scientific gates are independently passed |

This table records the current evidence and does not replace a source-specific legal review. Where rights are unresolved, the conservative disposition remains no training and no redistribution.

### 21.3 Approval state

- Project use purpose: `NONCOMMERCIAL_RESEARCH_PREVIEW` — **SET**.
- Source-rights qualification: **INCOMPLETE**.
- Approved labelled training cohort: **NONE**.
- Preview 6 real-data training approval: **NOT_GRANTED**.
- Independent evaluation cohort: **NOT_QUALIFIED**.
- WKS-02: **BLOCKED**.
- WKS-05: **BLOCKED**.
- WKS-10: **NOT_VERIFIED**.

The purpose decision does not change the frozen v0.2.0 baseline, the Preview 5.5 UI baseline, source acceptance criteria, or any scientific claim status. Phase Alpha remains **OPEN**.


## 22. Non-commercial source-rights recheck — official records (2026-12-05)

This section records a fresh public-source check after the Project Owner fixed the Preview 6 purpose to `NONCOMMERCIAL_RESEARCH_PREVIEW`. It does not replace legal advice or source-owner permission.

### 22.1 Gaia DR4 variability-classifier table

The Gaia@AIP metadata record for `gaiadr4.vari_classifier_result` explicitly declares **CC BY-NC 3.0 IGO**. It reports 315,099,329 rows and 54 columns. The schema includes `source_id`, `classifier_name`, `classifier_best_class_name`, `classifier_best_class_prob` and `used_in_training`.

Source: https://gaia.aip.de/metadata/gaiadr4/vari_classifier_result/

**Rights disposition:** consistent with the project's non-commercial research purpose, subject to licence conditions, attribution and any applicable upstream terms. Do not use for commercial activity. Do not redistribute extracts or derived artifacts without checking the licence and the exact proposed use.

**Scientific disposition:** weak-label/candidate-prioritisation only. Preserve classifier identity and version. Keep `used_in_training=true` out of held-out evaluation. A Gaia classifier output is not independent ground truth. The table's large size also requires a bounded query plan; do not download the full table for this phase.

### 22.2 OGLE Atlas

The official OGLE terms state that the Atlas content may be used only for non-commercial scientific or educational activities. They request source attribution in presentations and citation of the relevant OGLE Collection of Variable Stars paper when light curves are used in scientific work.

Source: https://ogle.astrouw.edu.pl/atlas/terms.html

**Rights disposition:** the stated purpose is compatible with the project's non-commercial research scope, subject to those terms and any additional conditions from the data provider.

**Scientific disposition:** conditional variable-star reference lane. Pin the exact catalogue/release, preserve native classes, qualify source identity and taxonomy, and keep it separate from any unrelated source split.

### 22.3 ZTF/IRSA public-data terms

IRSA states that most hosted public datasets have no usage restrictions. It also distinguishes proprietary/exclusive-access data and copyrighted datasets. It recommends appropriate acknowledgements and citations in publications.

Source: https://irsa.ipac.caltech.edu/data_use_terms.html

**Rights disposition:** public DR24 observations may be considered for non-commercial research, subject to the status of the exact dataset and required acknowledgements. The general IRSA statement is not a blanket licence for third-party catalogues or classification tables.

**Scientific disposition:** DR24 remains the observation source. It does not provide class labels. Preserve release, table, time, photometry, quality and provenance semantics.

### 22.4 Catalina Surveys periodic-variable catalogue (CSDR1)

The CDS ReadMe identifies the Catalina Surveys periodic-variable catalogue, its publication, table files and catalogue class codes. The accessible record does not state a clear dataset-specific licence grant for reuse, redistribution or model training.

Sources:
- https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/J/ApJS/213/9?format=html&tex=true
- https://cds.unistra.fr/legals/

**Rights disposition:** unresolved. The StarEmbed dataset card's MIT declaration does not, by itself, prove that all upstream CSDR1 catalogue material is cleared for every proposed use. Keep the StarEmbed/CSDR1 lane excluded from training until the dataset-specific rights are established.

### 22.5 Result of the recheck

- Gaia DR4: **CONDITIONAL — NON-COMMERCIAL WEAK-LABEL RESEARCH ONLY**.
- OGLE: **CONDITIONAL — NON-COMMERCIAL SCIENTIFIC/EDUCATIONAL USE ONLY**.
- ZTF DR24: **CONDITIONAL — PUBLIC OBSERVATION DATA; preserve dataset-specific terms and attribution**.
- CSDR1/StarEmbed: **RIGHTS UNRESOLVED — NOT APPROVED**.
- No source is approved as a Preview 6 training cohort by this recheck.
- No data were downloaded and no training or model evaluation was performed.
- WKS-02 remains **BLOCKED**; WKS-05 remains **BLOCKED**; WKS-10 remains **NOT_VERIFIED**.


## 23. NonCommercial licence interpretation and company context (2026-12-05)

Creative Commons explains that NonCommercial use is use not primarily intended for or directed toward commercial advantage or monetary compensation. Its guidance also states that the analysis depends on the purpose of the use, not simply on whether the reuser is an individual, non-profit or for-profit entity.

Sources:
- https://creativecommons.org/licenses/by-nc/3.0/igo/deed.en
- https://wiki.creativecommons.org/NonCommercial_interpretation

**Project control:** the Project Owner's `NONCOMMERCIAL_RESEARCH_PREVIEW` selection records the intended scope. It is not a legal ruling that every activity by the company or every future use of Preview 6 is non-commercial.

Before using NC-licensed material in a company-owned workflow, document the actual purpose, beneficiaries, funding, access, distribution, and any intended downstream product or monetisation. If the work is primarily directed toward commercial advantage, or if the purpose is ambiguous, do not rely on the NC licence alone. Obtain written permission or a separate licence from the rights holder before ingestion for training, model-artifact creation, or distribution.

This control applies in particular to Gaia DR4 classifier outputs and any Gaia-derived LEAVES component. OGLE's own terms also limit the Atlas to non-commercial scientific or educational activities. No source-specific permission is expanded by this section.

**Disposition:** NC-source ingestion into a company-owned Preview 6 training pipeline remains **ON HOLD** until the specific activity is documented and its licence fit is reviewed. This does not block rights-compatible public observation data or clearly simulation-only engineering tests, subject to their own terms. WKS-02 and WKS-05 remain **BLOCKED**.


## 24. OGLE Atlas versus OGLE Collection of Variable Stars — scope correction (2026-12-05)

The earlier OGLE rights entry cited the **OGLE Atlas of Variable Star Light Curves** terms. Those terms explicitly restrict use of Atlas content to non-commercial scientific or educational activities. They must not be treated as proof that every downloadable dataset in the separate **OGLE Collection of Variable Stars (OCVS)** has identical terms.

Official collection index:
- https://ogle.astrouw.edu.pl/main/collections.html
- https://ogle.astrouw.edu.pl/ogle/ogle4/OCVS/

The OCVS index exposes distinct catalogue directories, identification tables, class-parameter tables, photometry files and paper/README records. The SMC RR Lyrae directory, for example, lists separate RRab, RRc and RRd catalogue files, an identification table and a 24 MB photometry archive. This is a technically bounded candidate for a future identity pilot. The directory listing and file sizes do not establish reuse rights.

**Rights disposition:** OCVS dataset-specific terms remain **NOT VERIFIED**. Do not infer the Atlas terms apply to all OCVS files. Inspect the exact OCVS README and paper for the selected release and obtain written clarification if the data-use terms do not explicitly cover the proposed research, derived features, training and artifact retention.

**Scientific disposition:** SMC RR Lyrae is a candidate for a small, class-specific identity and time-series semantics pilot only after rights clearance. It is not representative of the full 15-class taxonomy, and it cannot by itself satisfy WKS-02 or WKS-10.

This section supersedes any broader interpretation of Section 17. The Atlas and OCVS must remain separate source records.


## 23. Project Owner source-use and execution correction — 2026-12-05

**Authority:** Project Owner instruction and `PHASE_ALPHA_OWNER_EXECUTION_ADDENDUM_2026-12-05.md`.

This section supersedes earlier blanket wording in Sections 21–22 only where that wording requires a separate affirmative permission artifact for every public/free source or blocks non-commercial research by default. It does not erase a concrete licence restriction, unresolved upstream lineage, scientific eligibility requirement or redistribution restriction.

### 23.1 Public-source rule

- Use public/free astronomical data for the stated non-commercial research and laboratory prototype when published terms support that use.
- Do not require a separate affirmative permission artifact for each source by default.
- Record the exact release/revision, retrieval, source URL/DOI, file names, sizes, hashes, identifiers, published terms, attribution and intended use.
- Do not infer commercial rights or redistribution rights from permission to conduct non-commercial research.
- Keep a source excluded from an accepted cohort when its physical identity, taxonomy, quality, split or lineage evidence is insufficient. This is a scientific gate, not a per-source permission gate.

### 23.2 Updated source dispositions

| Source lane | Published terms and use in this cycle | Current disposition |
|---|---|---|
| ZTF DR24 public observations | Public archive observations for non-commercial scientific research; retain IRSA acknowledgement and exact release/provenance. Do not assume these terms cover third-party catalogues or classifier tables. | **RESEARCH USE ALLOWED** subject to exact release and acknowledgement; the 129-OID full-lightcurve pilot is complete, while sky-stratified population QC and physical identity validation remain open. |
| Gaia DR4 astrometry | Declared CC BY-NC 3.0 IGO terms; used only for non-commercial positional/astrometric diagnostics in this cycle. Gaia classifier labels are not used. Attribute Gaia Collaboration and ESA/Gaia. | **NON-COMMERCIAL ASTROMETRY USE ALLOWED** under the published terms; no commercial use or redistribution is authorized here. |
| StarEmbed / ZTF_40k | Dataset card declares MIT. The Project Owner authorizes a non-commercial experimental run under that declared licence. The source-generation lineage and upstream CSDR1/VizieR terms are not independently reconstructed. | **EXPERIMENTAL NON-COMMERCIAL RUN AUTHORIZED**. Keep lineage/rights risk open. Do not call it an accepted production cohort, independent ground truth or commercially cleared model. |
| ASAS-SN candidate identifiers and positions | Pinned derivative candidate table from artifact 15459359384. The derivative artifact does not embed a complete source licence statement. Record original source attribution and hashes. Use only for non-commercial identity diagnostics; do not redistribute the source table. | **BOUNDED RESEARCH DIAGNOSTIC**. Positional candidates only; no physical identity approval. |
| LEAVES DR1 | Aggregate CC BY 4.0 statement does not resolve every upstream component. Gaia-derived components retain their separate NC terms. | No change: component-level provenance and identity review remain required before use in an accepted cohort. |
| BTS/TNS | Exact snapshot and dataset-specific reuse terms remain unverified. | No change: candidate reference lane only; do not download or train until the exact source terms and identity are established. |
| ALeRCE | Live classifier output and frozen historical reference retain separate provenance. Labels are catalogue-derived, not independent ground truth. | Reference/benchmark lane only unless a separate, documented scientific role is qualified. |

### 23.3 Approval and scientific status

- Per-source affirmative permission: **NOT REQUIRED BY DEFAULT** for public/free sources whose published terms support the stated non-commercial research use.
- StarEmbed experimental training: **AUTHORIZED FOR NON-COMMERCIAL RESEARCH**, with the upstream lineage and rights caveat above.
- Gaia DR4 astrometric candidate search: **AUTHORIZED FOR NON-COMMERCIAL RESEARCH** under the published CC BY-NC 3.0 IGO terms.
- Accepted production cohort: **NOT APPROVED**. Source lineage, identity, taxonomy and independent evaluation remain open.
- Commercial model training, commercial deployment and redistribution: **NOT AUTHORIZED BY THIS DECISION**.
- External specialist sign-off: **NOT A PREVIEW 6 PROTOTYPE PREREQUISITE**. Use the internal 16-role review now; external review may follow prototype delivery.
- CPVS membership discrepancy: **SEPARATE SCIENTIFIC AUDIT**. It does not block Preview 6 acceptance, but it remains open until a reproducible root cause is established.

Historical statements in Sections 21–22 remain part of the audit trail. Where they conflict with this owner decision, this Section 23 and the dated Owner Execution Addendum control the current execution scope.

## Source Qualification Update — 2026-12-06

This section adds evidence from the current A1 review. It does not approve any source as a training cohort.

### ALeRCE frozen v0.2 snapshot and live reference lane
- Keep the frozen Zenodo 4279623 snapshot separate from the live ALeRCE TAP service. A live response must be pinned per run; it is not an immutable benchmark.
- Previous source audit artifact 16005168367 records 123,496 labelled rows and 15 classes. It reports no blank labels and no exact duplicate rows. The 117,587 unique `(source, id_source)` pairs include 5,699 pairs that map to multiple DR24 OIDs. No class conflict was found in the audited source-pair mapping.
- Numeric source IDs require exact source-native verification. The previous Gaia DR2 verification left 261 rows/258 tokens unresolved after one TAP HTTP 503 batch; direct numeric source-ID fidelity remains NOT_VERIFIED. Oh2015 tokens were recovered, but two tokens map to multiple native IDs.
- The 100-object DR24 positional audit returned 100/100 within 10 arcsec, 88 within 1 arcsec; 85 rows had multiple OIDs within 1 arcsec and 80 had multiple filter codes. These are positional candidates, not physical identity.
- Exact-head PR #388 is still running at workflow [47692714176](https://github.com/saeed92m/ztf-classifier/actions/runs/47692714176). Do not use the prior artifact as final exact-head evidence.
- ALeRCE labels remain reference/weak labels. Training approval remains NOT_GRANTED.

### StarEmbed ZTF_40k
- The public Hugging Face dataset card declares MIT and reports 42,585 rows, four publisher splits and seven in-distribution variable-star classes.
- The project experiment has three seeds and group-safe exclusions. It is a seven-class periodic-variable benchmark, not a 15-class transient cohort.
- The paper describes DR23 while a public preparation script points to DR14. The released-file lineage and exact upstream Catalina catalogue rights remain unresolved. The source manifest records rights/lineage as not fully cleared.
- Experimental model metrics, calibration, abstention, OOD and SHAP must not be promoted to production or Preview 6 acceptance.

### LEAVES DR1
- NADC record DOI 10.12149/100962 declares CC BY 4.0. The supplied/pinned CSV audit reports 1,112,515 rows and 1,100,564 unique IDs; the NADC catalogue page reports 1,112,545 light curves, a 30-row discrepancy that remains unresolved.
- The 13 distinct class strings represent 10 leaf classes plus three Gaia-derived parent labels. Eighty-one ASASSN-V identifiers have conflicting leaf labels across g/v rows; no automatic resolution is permitted.
- PR #369's ASASSN-V-only audit reports 487,254 rows, 475,303 unique source IDs and 475,222 eligible IDs after excluding the 81 conflicts. A fixed sample of 270 objects across nine classes yielded 159/270 sources with at least one DR24 positional candidate within 10 arcsec. No identity or training approval was granted.
- Gaia DR3 classifier results are under CC BY-NC 3.0 IGO. Do not treat the top-level LEAVES CC BY 4.0 record as removing upstream component restrictions. Commercial use and redistribution require separate rights review.

### ZTF BTS / TNS
- BTS is a spectroscopic reference lane, not a representative all-transient training set. The official BTS page states that classifications are mostly from its programs and TNS reports; not all classifications are final or public. The high-quality sample applies magnitude, coverage, visibility and behavior cuts, and subtype completeness is limited.
- Publicly visible TNS classifications can support source discovery and a bounded reference audit. A complete BTS dataset license/reuse/redistribution grant was not established in this audit. Keep BTS diagnostic/reference-only until exact source terms and per-record public status are recorded.
- Preserve selection function, classification provenance, spectrum metadata and non-public exclusions. Do not infer missing classes or labels.

### ZTF DR24 / IRSA and Gaia rights
- DR24 release notes distinguish public survey epochs (program ID 1) from private survey epochs (program IDs 2/3) and their release cutoffs. The DR24 public release includes public observations through 2025-10-22 and private-survey observations through 2024-07-22 after the proprietary period. Record program/release lineage where available; do not describe the release as a homogeneous public-survey sample.
- IRSA terms state that most public data have no usage restrictions; proprietary/exclusive-access data require explicit rights. Include required acknowledgements/citations.
- Gaia DR3/DR4 classifier tables declare CC BY-NC 3.0 IGO. The Gaia DR4 association pilot uses astrometry only and does not use Gaia classifier labels. Do not infer commercial rights from public access.

### Source status
No source in this register is approved as a complete Preview 6 training cohort. The current source decisions are purpose-specific: DR24 raw observations; ALeRCE reference agreement; StarEmbed conditional seven-class experiment; LEAVES conditional cross-survey candidate; BTS/TNS spectroscopic reference lane. Preserve separate source hashes, terms, label ontology, identity and split manifests.


## Exact-Head ALeRCE Audit Update — 2026-12-07

This update supersedes the earlier 2026-12-06 statement that PR #388 was still running and the earlier Gaia unresolved count of 261 rows/258 tokens. The earlier figures remain historical results from the earlier run; the completed exact-head audit below is the current evidence.

- Exact-head run: [47692714176](https://github.com/saeed92m/ztf-classifier/actions/runs/47692714176); code `9d68de71df3f3e28629aecac766bc4be4a24709e`.
- Artifact ID: `16008746669`; artifact SHA-256: `ae20c439cb9c5e3f492f71e8c7e0c06e33523de1889644901444b61ba27114f7`.
- Frozen Zenodo 4279623 v1 archive: 1,121,636,335 bytes; publisher MD5 matches; SHA-256 `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`.
- Labelled set: 123,496 rows and unique ALeRCE OIDs across 15 classes; no blank OIDs, labels, source fields or id_source fields; no duplicate OID groups or conflicting OID labels.
- All 123,496 labelled OIDs occur in both companion tables (868,371 unique OIDs). This is exact archive crosswalk integrity only.
- 117,587 lexical `(source, id_source)` pairs; 5,699 pairs map to multiple ALeRCE OIDs. No OID maps to multiple pairs and no pair-level class conflict was found. The pair is not an approved split key.
- Oh2015: 1,599/1,599 rows recovered against source-native SDSS DR7 objID candidates; two tokens map to multiple source-native IDs.
- Gaia DR2: 30,763/32,320 rows recovered; 1,557 rows (1,506 unique tokens) remain unresolved. Six TAP batches failed with HTTP 503; two tokens map to multiple source-native IDs.
- Numeric source-ID fidelity remains NOT_VERIFIED. Potential binary64 precision risk is not proof of actual precision loss. Physical-source identity remains NOT_ESTABLISHED.
- The 100-object DR24 positional sample has 1,332 candidate rows within 10 arcsec. 88 objects have at least one OID within 1 arcsec; 85 have multiple OIDs within 1 arcsec; 80 have multiple filter codes. Epoch propagation was not applied. All associations remain positional candidates only.
- The reconstructed ALeRCE model schema contains 152 inputs. Exact feature-name overlap with the frozen v0.2.0 42-feature schema is zero; no automatic mapping is authorized. The source notebook was not executed, and its split has no fixed random_state.
- Zenodo dataset-level rights metadata declares CC BY 4.0. This does not resolve every upstream catalogue's terms or commercial/redistribution rights.
- Training approval remains NOT_GRANTED. ALeRCE remains a weak/reference-label lane, not independent astrophysical ground truth.

**Current source disposition:** retain ALeRCE as a frozen reference/experimental audit source. Do not approve the labelled cohort, do not use `(source, id_source)` as the split key, and do not claim physical identity. Complete Gaia TAP gaps, inspect ambiguous tokens, qualify upstream catalogue terms, and independently validate source grouping before cohort admission.
