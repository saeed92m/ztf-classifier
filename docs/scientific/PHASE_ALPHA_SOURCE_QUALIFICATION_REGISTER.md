# Phase Alpha — Scientific Source Qualification Register

**Document ID:** ZTF-ALPHA-DATA-001  
**Status:** Source terms qualified for non-commercial research; scientific cohort approval is tracked separately  
**Last reviewed:** 2026-12-08  
**Scope:** WKS-01 through WKS-04 and prerequisites for WKS-05/WKS-10

## 1. Decision summary

The source portfolio must remain role-separated. Public-source terms have been qualified for the project's non-commercial research prototype. This is a rights/use decision, not approval of a scientific training cohort. No single candidate currently supplies a verified, representative, independent 15-class training and evaluation cohort.

| Source | Correct role | Current disposition | What it can support | What it cannot support yet |
|---|---|---|---|---|
| ZTF DR24 / IRSA | Raw observation source | **Approved for non-commercial research** under IRSA public-data terms; pin each acquisition | Source-native acquisition, QC, time/photometry semantics, feature verification | Class labels, independent ground truth, complete transient population |
| StarEmbed ZTF_40k | Catalogue-labelled variable-star benchmark | **MIT declared by publisher; usable for non-commercial research** on pinned files. Keep lineage caveat and group-safe split | Seven-class periodic-variable training/benchmark experiments; known-class OOD holdout | Full 15-class taxonomy, spectroscopic truth, generic transient discovery, DR24-equivalent photometry without reconciliation |
| LEAVES DR1 | Cross-survey catalogue-labelled dataset | **CC BY 4.0; Gaia DR3 component carries CC BY-NC 3.0 IGO. Both support this non-commercial research scope with attribution** | Variable-star training/benchmark experiments with source-component provenance and exclusions | A homogeneous DR24 cohort, universal truth labels, direct transfer without survey/time harmonization |
| Gaia DR4 | Astrometric identity evidence | Approved for non-commercial research with ESA/Gaia/DPAC credit; use official ESA archive and preserve table-level terms | Epoch-aware position, proper-motion and covariance evidence | Class truth, automatic physical-identity confirmation, unrestricted commercial redistribution |
| ALeRCE v0.2 snapshot/live TAP | Historical and live reference system | Reference-only | Historical reproduction, reference agreement and drift monitoring | Independent astrophysical ground truth |

**Current Alpha decision:** source-use terms are no longer a blocker for non-commercial research. Proceed with pinned data acquisition and cohort construction. Do not claim scientific cohort approval until source files, identity groups, label semantics, leakage checks and independent splits pass.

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

The repository benchmark manifest now pins revision `33046797fb619f93a991aa4e38a9dc36f27e2d24`. Run [48015310026](https://github.com/saeed92m/ztf-classifier/actions/runs/48015310026) re-downloaded all five Parquet files and verified each SHA-256 against the pinned values. All five hashes also match the inputs recorded by the prior audit in run [46615079358](https://github.com/saeed92m/ztf-classifier/actions/runs/46615079358). Therefore, the raw-split audit and group-safe derivative in Section 11 apply to the same exact source bytes. The derivative is `READY_FOR_FEATURE_ADAPTER`, not training-approved. See [the exact label-source snapshot audit](evidence/PHASE_ALPHA_LABEL_SOURCE_SNAPSHOT_2026-12-08.md).

**Required action:**
1. Use the exact previously audited revision only after verifying its commit and all five Parquet hashes against the current source.
2. Keep the publisher raw split failure separate from the group-safe derivative. The prior audit and the 2026-12-08 five-file hash comparison use identical source bytes.
3. Use the group-safe derivative only as a feature-adapter candidate. Its `READY_FOR_FEATURE_ADAPTER` status does not approve training, calibration or evaluation; identity and label-semantic checks remain.
4. Reconcile DR23/DR14 lineage with primary generation evidence or the authors.
5. Preserve the publisher-declared MIT licence and the DR23/DR14 lineage discrepancy in the source manifest. The lineage discrepancy is a scientific provenance limitation; it is not a request for individual permission and does not block non-commercial experiments on the published pinned dataset. Do not claim upstream provenance beyond the evidence.
6. Record citation, attribution, allowed model-training use, redistribution restrictions and source lineage in the rights decision.

**Disposition:** source terms are qualified for non-commercial research under the publisher-declared MIT licence. The exact pinned files and group-safe derivative may be used for bounded seven-class experiments. The lineage discrepancy and label semantics remain scientific limitations; this does not approve the dataset as independent ground truth or a 15-class cohort.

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

The Gaia DR3 variability-classifier table hosted by Gaia@AIP displays CC BY-NC 3.0 IGO. This is compatible with the project's declared non-commercial research use when attribution and source-component provenance are retained. The NADC record separately lists CC BY 4.0 for the published LEAVES dataset. Do not use Gaia-derived components for commercial redistribution under this decision.

**Required action:** retain component-level provenance. The ASASSN-V-only pilot remains the first bounded cohort because it avoids mixing Gaia-derived rows during initial qualification. Gaia-derived rows are eligible for non-commercial research under their displayed CC BY-NC terms, but not for commercial redistribution under this decision. Preserve LEAVES attribution and change notices. Do not infer source component from class name alone.

### 4.2 Data quality, taxonomy and bounded DR24 association

The pinned LEAVES CSV audit records:
- 1,112,515 ID/Band label rows; 1,100,564 unique IDs; 13 distinct class strings; zero null cells; zero exact duplicate rows.
- 81 IDs with conflicting labels; all 81 are ASASSN-V.
- 409 unparseable ASASSN-V designations; 375 have declination seconds equal to 60.0 and 34 have right-ascension seconds equal to 60.0. Preserve the original IDs. Do not normalize them by rounding. The upstream ASAS-SN catalogue has separate decimal J2000 coordinate fields that may support a canonical-coordinate workflow after the exact source records and coordinate lineage are pinned.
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

**Disposition:** the NADC record's CC BY 4.0 terms and the Gaia component's CC BY-NC 3.0 IGO notice are sufficient for non-commercial research with attribution. The official NADC label CSV was freshly downloaded on 2026-12-08; its 34,523,288-byte file hash ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8 matches the previous audit. The ASASSN-V-only source audit and bounded DR24 retrieval are PARTIAL. Scientific training/evaluation eligibility remains separate and requires exact file pinning, identity resolution, conflict exclusions, representative sampling and explicit catalogue-label semantics.

## 5. ALeRCE — reference lane

The frozen v0.2 benchmark is based on 150 objects, 15 ALeRCE reference classes and 42 features. The repository data card and reproducibility manifest explicitly state that ALeRCE labels are not ground truth.

**Use decision:** preserve ALeRCE as a historical/reference-system lane. Public TAP access is documented, but the inspected access documentation does not state a dataset licence for bulk label export. Do not use live ALeRCE output as a new training-label source or redistribute bulk exports under an assumed licence. Record the exact snapshot or query, service/schema version, retrieval timestamp and response hash. Report reference agreement separately from externally labelled accuracy. Keep the frozen v0.2.0 benchmark unchanged.

## 6. Required source-qualification gates

| Gate | Required evidence | Fail-closed outcome |
|---|---|---|
| SQ-01 Source pin | Immutable revision/release, exact file list, SHA-256 and retrieval record | NOT_VERIFIED |
| SQ-02 Rights | Published source terms, attribution and compatibility with declared non-commercial research use | QUALIFIED_FOR_NONCOMMERCIAL_RESEARCH |
| SQ-03 Label semantics | Label origin, selection threshold, taxonomy version, confidence/quality and limitations | NOT_VERIFIED |
| SQ-04 Identity | Canonical IDs, cross-match method, match radius/epoch, ambiguity and unmatched ledger | NOT_VERIFIED |
| SQ-05 Split integrity | Object-level uniqueness, duplicate detection, group split, overlap report and split hashes | BLOCKED |
| SQ-06 Time/photometry | Time scale, exposure convention, filters, magnitude system, error semantics and corrections | NOT_VERIFIED |
| SQ-07 Selection effects | Sky, magnitude, cadence, band, source and class inclusion/exclusion analysis | NOT_VERIFIED |
| SQ-08 Independent evaluation | Untouched objects and a predeclared metric/report protocol | BLOCKED |
| SQ-09 Reproduction | Exact commands, code commit, environment, input/output hashes and machine-readable report | NOT_VERIFIED |

A source may pass one gate and fail another. A published licence that permits the intended non-commercial use does not validate label truth; unique IDs do not prove physical identity; and successful retrieval does not prove scientific completeness.

## 7. Recommended Alpha execution order

1. The StarEmbed revision and five file hashes are pinned and freshly verified in run 48015310026. Preserve the audit manifest and repeat the check on the current code head before cohort use.
2. Re-run the object-ID duplicate and cross-split audit on the exact pinned bytes. Revalidate the group-safe derivative; do not train until it passes.
3. Resolve the DR23/DR14 source-generation lineage with primary evidence. Until then, retain StarEmbed as a bounded catalogue-label research lane and do not claim independently verified upstream lineage.
4. The LEAVES label CSV was freshly downloaded and its hash matched the previous audit. Resolve the 81 label conflicts, malformed designations, source-component identity and filter semantics before using a derived cohort.
5. Complete the DR24 public/private and released/unreleased observation contract, then run deterministic source-native QC tests.
6. Validate 42-feature v0.2 reproduction separately from the experimental 56-slot DR24 feature schema.
7. Freeze a label ontology and object-level split protocol.
8. Approve a bounded labelled cohort only after source terms, label semantics, identity and split-integrity gates pass. The non-commercial use scope is already decided by the Project Owner.
9. Only after those gates, register a training/validation/calibration/test experiment and run it.

## 8. Current stop conditions

Do not:
- train a Preview 6 model from a source whose published terms do not permit the declared use, or whose label provenance is unresolved;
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

WKS-02 remains **BLOCKED** for scientific cohort acceptance because the raw publisher split fails isolation, the source-release lineage discrepancy remains unresolved, and the seven-class benchmark is narrower than the 15-class project taxonomy. Source terms are qualified for non-commercial research. The group-safe candidate's exact input bytes and split-isolation audit are verified; it is `READY_FOR_FEATURE_ADAPTER`, not training-approved. Identity and label-semantic checks remain. No independent 15-class evaluation is established.


## 12. Upstream catalogue rights — official terms cross-check

Additional official source checked:
- [CDS General Terms and Conditions, updated 2026-01-07](https://cds.unistra.fr/legals/)
- [VizieR Catalina catalogue record J/ApJS/213/9](https://vizier.cfa.harvard.edu/viz-bin/VizieR-2?-kw.cat=2250)
- [Catalina catalogue DOI](https://doi.org/10.26093/cds/vizier.22130009)

CDS states that each dataset has its own applicable user licence and that reuse must comply with that dataset-specific licence. The VizieR catalogue record identifies the Catalina Surveys periodic-variable catalogue and its DOI, but the accessible catalogue summary does not expose a clear licence grant for commercial redistribution or model training.

**Decision:** the StarEmbed Hugging Face dataset card declares MIT. This is the published terms basis for non-commercial research experiments on the pinned dataset. The paper's DR23 description and public preparation script's DR14 reference remain an unresolved scientific lineage discrepancy. Do not claim a verified upstream generation chain or commercial redistribution rights. No individual permission request is required for the declared non-commercial experiment.

For LEAVES, record the NADC CC BY 4.0 terms and the Gaia DR3 variability-classifier table's CC BY-NC 3.0 IGO notice separately. Both permit the declared non-commercial research use with attribution and source-component provenance. This decision does not permit commercial redistribution of Gaia-derived rows.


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



## 15. Exact-head evidence refresh — 2026-12-08

This section adds current repository evidence. It does not promote any candidate source to an approved training or independent-test cohort. Existing role boundaries and source-qualification gates remain unchanged.

### 15.1 ZTF DR24 / IRSA — bounded retrieval evidence

PR #385 exact head `6080f703463c0e7fe2224f5f256a4b0a845162d4` completed source-backed run [47920364097](https://github.com/saeed92m/ztf-classifier/actions/runs/47920364097):
- 200 OIDs across 200 unique order-3 HEALPix strata; seed 20261205; 619 available strata.
- 20/20 retrieval batches; 200/200 OIDs; 15,494 epochs.
- Zero missing OIDs, failed OIDs, epoch-count mismatches, filtercode/filterid mismatches, zero-epoch OIDs, or ngoodobsrel-exceeds-payload OIDs.
- No raw rows filtered.
- 13,556 epochs have catflags=0; 1,938 have nonzero catflags; 23 have zero magerr.
- The sample manifest records physical_identity_confirmed=false, classification_status=NOT_EVALUATED, and scientific_status=COMPLETE_BOUNDED_DIAGNOSTIC_NOT_COHORT_APPROVAL.

Artifact 16112150153 was downloaded. The ZIP SHA-256 and internal sample, epoch CSV, QC, payload-summary and retrieval-manifest hashes were independently recomputed and match the artifact manifest. The detailed audit is in [DR24_SKY_STRATIFIED_200_QC_AUDIT_2026-12-08.md](evidence/DR24_SKY_STRATIFIED_200_QC_AUDIT_2026-12-08.md).

**Limitations:** the sample is OID-level, has no population-prevalence weights, and does not establish unique physical sources. It is not a training cohort or a production QC policy. LSDB repeatedly warned that the estimated catalogue size was 8.0 GB; the run completed, but peak memory was not recorded. Attempt 2 of run [47920364097](https://github.com/saeed92m/ztf-classifier/actions/runs/47920364097) completed 20/20 batches and returned 200/200 OIDs with 21,375 epochs and no missing, zero-epoch, count-mismatch, or filter-mismatch OIDs. Artifact 16114557677 was independently downloaded and hashed. It reports 18,629 catflags=0, 2,746 nonzero catflags, 2,387 flags >=32768, and 21,375 positive magerr rows. However, attempt 1 recorded 15,494 epochs. Its artifact is no longer available for OID-list/per-OID comparison. The differing epoch totals and Lightcurves HATS schema hashes (attempt 1: `2bcb2e0edb7e5c4dbfa2a810a8d50d05b3a5a01b35a9a23c5a51b3bafc79e4fd`; attempt 2: `9114cbba3b014cab91193e225bcdebf2f89878c10a1bab890dd9e683aa5a23f9`) mean repeatability is NOT_VERIFIED; source mutability is a leading hypothesis, not a proven root cause. A third run is in progress. See the detailed audit.

The separate PR #376 129-OID probe retrieved 52,347 epochs with 129/129 OIDs returned; a second retrieval returned identical OID sets and byte-identical payload/QC files. This is repeatability evidence for a 41-source positional candidate sample, not physical identity. Its strict_clean versus likely_usable policies changed selected epoch counts or feature values for 33/129 OIDs. The 56-slot feature probe had 52.8% null OID-feature cells. Neither policy nor feature schema is approved for production.

### 15.2 ALeRCE — source-native identifier audit

PR #388 exact-head audit reports:
- 123,496 archive rows across 15 catalogue classes.
- 117,587 lexical `(source, id_source)` pairs.
- 5,699 pairs map to multiple ALeRCE OIDs.
- `split_key_approval=NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY`.
- `training_approval=NOT_GRANTED`.

Oh2015: 1,599/1,599 rows matched source-native SDSS DR7 objID candidates with coordinate corroboration; two published tokens remain ambiguous.

Gaia DR2: 30,763/32,320 rows recovered; 1,557 rows (1,506 unique tokens) unresolved; six TAP batches returned HTTP 503; two tokens remain ambiguous.

Do not convert identifiers through binary64 floats. Preserve the exact published token. For the 5,699 multi-OID pairs, inspect field, quadrant, filter, epoch and coordinate evidence. Keep all plausible aliases in one conservative connected component until independently adjudicated. Do not approve the split key or training cohort until source-native fidelity and rights pass.

### 15.3 StarEmbed — experimental metrics do not change source status

PR #379 reports a three-seed, seven-class catalogue-label experiment:
- XGBoost Macro F1 0.7871 ± 0.0068; balanced accuracy 0.8080 ± 0.0068.
- LightGBM Macro F1 0.7829 ± 0.0025; balanced accuracy 0.7812 ± 0.0026.
- RRd conformal coverage 42.2–44.6% for XGBoost and 27.7–31.3% for LightGBM at target miscoverage 10%.
- Isolation Forest OOD ROC-AUC 0.628–0.638.

These results do not resolve the DR23/DR14 source-generation lineage discrepancy or raw publisher split overlap. The published MIT terms support non-commercial experiments, but StarEmbed remains a seven-class catalogue-label benchmark, not a 15-class independent truth set.

### 15.4 Gaia DR4 cross-match — identity remains unconfirmed

PR #378 pilot results:
- 123/129 DR24 OID candidate rows are positionally consistent within 1 arcsec of a unique propagated Gaia candidate.
- Six rows remain ambiguous.
- 27/554 Gaia candidates have incomplete covariance inputs.
- All 129 rows retain `physical_identity_confirmed=false`.

This is astrometric association evidence only. It does not create an independent labelled test cohort or approve a source merge.

### 15.5 Scope and counting controls

Issue #253 cites the Park technical dossier as specifying a 100,000-lightcurve labelled subset; the AP-02-140503 worksheet does not define this target. Its counting unit remains unresolved: per-filter OID lightcurve, catalogue OID, or unique astrophysical source group. Do not equate this target with the 200-OID DR24 sample or the 129-OID repeatability probe. Keep the 100,000-unit target as a separate project deliverable until the Project Owner confirms its phase and counting unit.

**Current source qualification decision:** non-commercial research-use terms are qualified for DR24, StarEmbed, LEAVES and Gaia DR4 under the source-specific conditions recorded here. This does not approve any scientific cohort. DR24 is the raw observation source; StarEmbed and LEAVES provide catalogue-derived variable-star labels; ALeRCE remains reference-only; Gaia DR4 provides astrometric identity evidence; BTS remains outside the current source portfolio. Identity, label semantics, split integrity and scientific eligibility gates remain in force.


## 16. Think-tank execution resolution — 2026-12-08

**Purpose:** convert the open source, physical-identity, split-integrity, and immutable-dataset blockers into an executable, fail-closed protocol. This section is a decision proposal and implementation contract; it does not approve any dataset or assert that the gates have passed.

### 16.1 Source portfolio decision

Use separate source lanes. Do not merge every catalogue into one nominally homogeneous 15-class dataset.

| Source | Decision for Phase Alpha | Permitted role now | Conditions before model use |
|---|---|---|---|
| ZTF DR24 public release via IRSA | Primary observation source | Raw light curves, epochs, QC and feature extraction | Pin exact release/product/query; prove public-program eligibility per record; preserve release and program metadata; acknowledge IRSA/ZTF |
| LEAVES DR1 | First labelled periodic-variable candidate to qualify | Candidate catalogue-label lane; begin with ASASSN-V-only records | Preserve CC BY 4.0 attribution/change notices; retain Gaia CC BY-NC 3.0 IGO notices for any Gaia-derived rows; resolve 81 label conflicts and 409 malformed designations; validate source identities and label semantics |
| StarEmbed ZTF_40k | Use for bounded non-commercial research experiments after exact pinned-file and group-safe split checks | Seven-class catalogue-label benchmark/training lane | Preserve MIT declaration, pinned revision and hashes; document DR23-vs-DR14 lineage caveat; retain raw split overlap audit and group-safe derivative |
| ALeRCE | Reference-only | Historical baseline reproduction and agreement/drift monitoring | Pin API/TAP schema and retrieval snapshot; retain exact response hashes; do not treat broker classifications as independent truth |
| Gaia DR4 | Astrometric identity evidence only | Epoch-aware position, proper-motion and covariance evidence | Use official ESA release and citation; preserve table-specific terms; no class labels as independent truth; this decision covers non-commercial research, not commercial redistribution |
| ASAS-SN catalogue outside LEAVES | Conditional identity/label reference | Canonical source coordinates and catalogue context | Obtain dataset-specific reuse terms and immutable catalogue snapshot; do not infer a licence from public web access |
| ZTF Bright Transient Survey (BTS) | Candidate transient-only independent reference lane | Spectroscopic subtype evidence where available | Pin the exact catalogue snapshot; verify reuse rights; distinguish spectroscopic type from provisional/catalogue labels; audit class selection and match identity |

**Rights findings from primary documentation:**
- IRSA states that most public IRSA data are CC0, can be used commercially and non-commercially, and must be appropriately acknowledged. Proprietary/exclusive data are separate. ZTF DR24 documentation distinguishes public survey data from private survey data. Therefore the project must use the public-release entitlement and record program/release eligibility; it must not assume every epoch exposed in a product is public for every purpose. References: https://irsa.ipac.caltech.edu/data_use_terms.html and https://www.ztf.caltech.edu/ztf-public-releases.html.
- The official Gaia DR4 credit page states that Gaia data are open and free to use when ESA/Gaia/DPAC credit is given and specifies required citations. Use the official ESA archive for the non-commercial astrometric workflow and record table-level licence metadata: https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/.
- The LEAVES NADC record lists CC BY 4.0; Gaia DR3 variability-classifier data separately display CC BY-NC 3.0 IGO. Both are compatible with this non-commercial research scope when attribution and component provenance are preserved. Commercial redistribution is outside this decision. References: https://nadc.china-vo.org/res/r100962/?lang=en and https://gaia.aip.de/metadata/gaiadr3/vari_classifier_result/.
- ALeRCE documents public API/TAP access and a migration from direct database access to TAP. Public accessibility is not itself a dataset licence. Keep ALeRCE output reference-only unless written reuse terms are established. Reference: https://science.alerce.online/services/accessing-data-tap/.

**Immediate source decision:** use DR24 as the observation source. Qualify the pinned StarEmbed group-safe derivative and the ASASSN-V-only LEAVES derivative as complementary catalogue-label research lanes. Do not call either the final 15-class cohort. If the required class coverage cannot be supported by traceable labels, report those classes as unsupported. Do not fill missing classes with ALeRCE predictions and then call the result independent ground truth.

### 16.2 Physical-entity identity contract

A catalogue identifier is not, by itself, a physical-source identity. The data model must distinguish:

1. **Observation:** one measured epoch, exposure, alert, or photometric point.
2. **Survey object:** one survey-native record, such as a ZTF OID.
3. **Catalogue record:** one row or identifier from Gaia, ASAS-SN, SDSS, ALeRCE, or another catalogue.
4. **Astrophysical entity:** a star, compact object, galaxy, or other physical source.
5. **Transient event:** an event associated with a source/host, but not identical to the host galaxy.

Required implementation:
- Assign an internal immutable `entity_group_id` only after a documented identity decision. Keep source-native identifiers as exact strings/integers with source namespace and release; never round-trip large IDs through binary64.
- Store typed edges between records: `EXACT_SOURCE_ID`, `EPOCH_PROPAGATED_ASTROMETRY`, `CATALOGUE_CROSSMATCH`, `HOST_ASSOCIATION`, `PHOTOMETRIC_CONSISTENCY`, and `HUMAN_ADJUDICATION`. Each edge records method/version, epoch/time scale, separation, covariance inputs, score, multiplicity, provenance, and decision.
- For Gaia matching, propagate coordinates to the observation/catalogue epoch using the declared time scale and the full available covariance, including position/proper-motion cross terms. A missing covariance is an explicit limitation, not zero uncertainty.
- Do not use a fixed angular radius as a universal identity rule. Use a predeclared candidate-generation radius, then assess normalized astrometric residuals, covariance, local source density, multiplicity, epoch, proper motion, and photometric/temporal consistency.
- A unique positional candidate is still `POSITIONAL_CANDIDATE_ONLY` until the identity policy and independent adjudication support it.
- Treat ZTF OIDs as survey records, not physical-source IDs. Different field/quadrant/filter OIDs may belong to one physical source. Preserve the many-to-many relation until evidence supports a merge.
- Do not merge a transient event with its host galaxy. Store host association as a separate typed relation.
- Use three identity states: `CONFIRMED`, `AMBIGUOUS`, and `UNMATCHED`. Record the evidence and reviewer for every confirmed manual decision. Quarantine ambiguous/unmatched records from supervised training and independent test.
- For leakage prevention, all plausible aliases in an unresolved candidate component must be assigned conservatively to one group or excluded. Never split uncertain aliases across train, calibration, validation, or test.

**Identity exit gate:** every included training/evaluation record resolves to one approved entity/event group under a versioned policy; every ambiguous/unmatched record is retained in an exclusion ledger; a fixed stratified human-review sample is independently adjudicated; false merges and false splits are measured and reported. Do not infer identity from zero cross-match distance alone.

### 16.3 Label qualification contract

For every label, record:
- original label string and hierarchy level;
- source catalogue, release, row identifier and source-file hash;
- whether the label is spectroscopic, visually adjudicated, catalogue-classifier-derived, broker-predicted, or inferred;
- publication/measurement date, confidence or probability where available, and selection threshold;
- conflicts, revisions, exclusions and reviewer decisions;
- mapping to the project taxonomy, with explicit `UNKNOWN`, `AMBIGUOUS`, and parent-class states.

A label must not become an independent truth label because it appears in a public catalogue. ALeRCE predictions remain reference outputs. Catalogue-derived LEAVES/StarEmbed labels must be described as catalogue labels. Spectroscopic BTS labels, if rights-cleared and source-matched, form a separate transient reference lane.

### 16.4 Split and leakage protocol

Create four disjoint partitions at the approved entity/event-group level:
- `train`: model fitting only;
- `validation`: model/hyperparameter selection only;
- `calibration`: probability calibration and predeclared threshold selection only;
- `test`: final independent evaluation only; no model, feature, threshold, or policy tuning.

Do not freeze split percentages until the eligible group counts and per-class support are known. Before inspecting model performance, register the split algorithm, group key, class-stratification constraints, random seed, temporal/source holdout policy, and minimum support rule. If a class cannot satisfy the predeclared support, mark it unsupported; do not duplicate or leak objects to fill it.

Mandatory leakage checks:
1. No `entity_group_id` or transient-event group occurs in more than one partition.
2. No source-native ID, alias, catalogue record, ZTF OID, or unresolved identity component crosses partitions.
3. No exact duplicate raw light curve, feature vector, image/cutout, or repeated measurement payload crosses partitions.
4. Detect near-duplicate light curves and shared observation/candid identifiers; quarantine unresolved duplicates.
5. No augmentation, resampling, normalization fit, imputation fit, feature selection, or learned preprocessing uses validation, calibration, or test data outside its declared role.
6. Calibration data are not used for model selection. Test data remain sealed until the model, taxonomy, features, calibration and decision thresholds are frozen.
7. Report object-group, class, source, survey, time-span and sky-distribution counts for each partition.
8. Add automated regression tests that deliberately inject duplicate aliases and repeated light curves across splits and require a fail-closed failure.

The split manifest must list exact group IDs per partition, not just row counts. Use deterministic canonical serialization and SHA-256. A changed source identity, label, exclusion, taxonomy, seed, or split algorithm creates a new dataset/split version and new hashes.

### 16.5 Immutable dataset manifest

The final dataset package must contain a machine-readable manifest with, at minimum:
- dataset ID and semantic version;
- source names, releases, exact URLs/DOIs, query parameters, retrieval timestamps and access method;
- source terms/rights URL, review date, attribution text, permitted purposes, redistribution status and unresolved restrictions;
- exact source-file paths, byte sizes, SHA-256 hashes, schema fingerprints and row counts;
- exact source-native identifier tokens and namespace; no lossy numeric conversion;
- entity-resolution policy/version, identity-edge ledger hash, adjudication records and exclusion ledger hash;
- taxonomy ID/version, original-to-canonical label mapping and label-provenance class;
- QC and feature-policy versions, code commit, environment/lockfile hash and deterministic configuration;
- split algorithm/version, seed, group lists, per-partition counts and split hashes;
- parent-manifest hash, creation time, tool versions and final output hashes.

Canonicalize JSON before hashing (UTF-8, stable key order, fixed newline policy, no volatile timestamps inside the hashed semantic payload). Keep run timestamps in a separate provenance envelope. Hash every payload file and the manifest itself; optionally sign the final manifest with an Owner-controlled key. Never store credentials or private data in the manifest.

### 16.6 Ordered implementation sequence and acceptance

| Order | Work item | Required artifact/test | Status |
|---|---|---|---|
| 1 | Freeze source portfolio and rights decisions | Source register with exact terms, attribution and permitted-purpose decision; five-source endpoint probe | PASS |
| 2 | Pin LEAVES ASASSN-V candidate and source files | Immutable revision, hashes, row/ID audit and exclusion ledger | PARTIAL |
| 3 | Resolve identity graph | Entity/alias table, typed edge ledger, ambiguity report and adjudication sample | BLOCKED |
| 4 | Approve label taxonomy and semantics | Versioned taxonomy and label provenance/conflict report | BLOCKED |
| 5 | Build four group-disjoint partitions | Exact group lists and split manifest | BLOCKED |
| 6 | Run leakage red-team | Automated overlap/duplicate/preprocessing tests and report | NOT_RUN |
| 7 | Freeze final dataset | Manifest, file hashes, split hashes and independent reproduction | NOT_RUN |
| 8 | Only then train/compare models | Registered XGBoost/LightGBM experiment bound to approved manifest | BLOCKED |

### 16.7 Explicit non-goals and escalation

- Do not use Gaia DR4, ALeRCE, StarEmbed, LEAVES, BTS, or any other source beyond its documented role.
- Do not label a source as physically confirmed based only on nearest-neighbour matching.
- Do not claim that a 200-OID DR24 sky-stratified sample is a representative or independent physical-source sample.
- Do not start supervised training until source terms are compatible with the declared use and label, identity, grouping and split gates are all approved.
- If the required 15-class coverage cannot be assembled with sources whose published terms support the declared non-commercial use, report the unsupported classes and the remaining label/identity limitation. The team must not fabricate coverage.

**Think-tank recommendation:** proceed with the StarEmbed group-safe and LEAVES ASASSN-V-only research lanes, while retaining DR24 as the observation source. Source terms are qualified for non-commercial research; do not request individual permissions where published terms already permit the intended use. Preserve citations, licence notices, hashes, row-level lineage and exclusions. Resolve scientific lineage, physical identity, taxonomy and split integrity through data evidence. Preserve the frozen v0.2.0 baseline. Phase Alpha cannot be declared complete until all required scientific and installed-product gates pass.


## 17. Source terms probe — exact-head execution evidence (2026-12-08)

The updated source-provenance workflow ran on commit `f1b74fd3aa38603bcaf6384cff62534c56e94afc` in [run 48013611385](https://github.com/saeed92m/ztf-classifier/actions/runs/48013611385). The source-provenance job completed successfully and returned HTTP 200 for all five active endpoints: StarEmbed, LEAVES/NADC, ZTF DR24/IRSA, Gaia DR4/ESA, and ALeRCE TAP capabilities. It recorded response sizes, SHA-256 hashes, terms URLs, licence labels, allowed-use statements and attribution. Full response hashes are recorded in `docs/scientific/evidence/PHASE_ALPHA_SOURCE_TERMS_PROBE_2026-12-08.md`.

This confirms that the source terms pages/services are reachable and that the source registry exports the use terms into the evidence artifact. The separate label-source snapshot job in [run 48015310026](https://github.com/saeed92m/ztf-classifier/actions/runs/48015310026) then downloaded all five pinned StarEmbed Parquet files and the LEAVES label CSV. Every StarEmbed file hash matched the pinned revision; the LEAVES CSV hash matched the previous audit. The machine-readable result is recorded in [PHASE_ALPHA_LABEL_SOURCE_SNAPSHOT_2026-12-08.md](evidence/PHASE_ALPHA_LABEL_SOURCE_SNAPSHOT_2026-12-08.md). These are acquisition and integrity results only. They do not approve labels, physical identity, raw publisher splits, or training/calibration/test cohorts. Raw source bytes were temporary and were not uploaded or added to Git.
