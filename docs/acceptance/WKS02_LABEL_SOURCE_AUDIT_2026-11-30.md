# WKS-02 Label-Source Audit — 2026-11-30

**Status:** BLOCKED — no labelled DR24 cohort approved  
**Scope:** Preview 6 worksheet AP-02-140503, claim WKS-02 only  
**Review method:** 16-role multidisciplinary review framework; this is a role-based analysis, not a claim that 16 external specialists participated or voted.

## 1. Acceptance requirement

WKS-02 requires a pinned public label source and version, source identifiers, taxonomy, label provenance, reproducible association to DR24 records, and retained unmatched/ambiguous cases.

A dataset is not accepted because it is public, because it contains a column called `label`, or because a model/reference service returns a class. Label origin and semantics must be explicit.

## 2. Source findings

### 2.1 ZTF DR24

- IRSA's official DR24 release documents the Objects Table and light-curve products. The project’s current `ztf_dr24_source_subset` manifest requests only `oid`, `ra`, `dec`, and `ngoodobsrel`; it has no class labels.
- The current manifest correctly declares `evaluation_role=metadata_probe`, null label fields, an empty class map, and no prediction column.
- The benchmark runner rejects `metadata_probe` inputs as labelled benchmarks.
- IRSA states that most public data hosted by IRSA have no usage restrictions. Use still requires the relevant ZTF/IRSA citations and acknowledgements. The AWS Open Data Registry lists separate DOIs for the Objects Table (10.26131/IRSA597) and Lightcurves (10.26131/IRSA598).
- **Disposition:** approved public observation source; not a label source.

### 2.2 LEAVES DR1 — primary conditional candidate

- Official NADC record: [LEAVES DR1](https://nadc.china-vo.org/res/r100962/?lang=en), DOI `10.12149/100962`, published 2024-08-03. The record marks the dataset public and displays **CC BY 4.0**.
- The record lists 977,953 variable-star light curves and 134,592 non-variable light curves. It describes nine variable subclasses: EA, EW, ROT, RRAB, RRC, CEP, SR, M and DSCT. The dataset combines ASAS-SN, Gaia DR3 and ZTF DR2 material.
- The paper's ZTF component is a set of DR2 light-curve entries, not a verified count of unique physical objects. The ZTF component is based on a published ZTF periodic-variable catalogue; it must not be treated as permission to reopen the deferred CPVS reconstruction track.
- The prior PR #338 audit of a supplied `LEAVES_labels_10classes.csv` reported 34,523,288 bytes and SHA-256 `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`: 1,112,515 rows, 1,100,564 unique IDs, 477,947 unique `ZTFJ...` IDs, zero nulls and zero exact duplicate rows. The NADC record's published totals sum to 1,112,545 rows, 30 more than the audited file. The exact downloaded NADC file has not been re-hashed in this session; the prior supplied-file hash is not claimed to match the NADC download.
- The audit found 81 cross-band label conflicts. All 81 are in the `ASASSN-V...` namespace. The 13 distinct `Class` strings are 10 leaf classes plus Gaia-derived parent labels `EB`, `LPV` and `RR`; they are not 13 flat classes. No conflict was auto-resolved.
- The source taxonomy directly overlaps five frozen project classes: LPV, E, DSCT, RRL and CEP. ROT is only a possible contributor to Periodic-Other and requires an explicit scientific crosswalk. The dataset does not cover the frozen transient, QSO/AGN, Blazar, CV/Nova and YSO classes.
- The NADC record and the paper display CC BY 4.0 for the released LEAVES work. However, the paper explicitly includes Gaia DR3-derived rows, while the Gaia@AIP DR3 variability-classification tables separately display CC BY-NC 3.0 IGO. The prior CSV audit found 12,722 GaiaID-namespace records; the three parent labels EB, LPV and RR occur only in that namespace, but GaiaID rows can also contain leaf labels. Exclude all GaiaID rows from commercial use unless the upstream rights are clarified in writing. Do not assume the NADC record sublicenses upstream material.
- The Gaia-derived parent labels occur only in GaiaID namespace records in the prior CSV audit. The 81 cross-band conflicts occur only in ASASSN-V IDs. This may allow a carefully isolated non-Gaia, non-conflicted subset, but the subset must be built from source-level provenance, not inferred from the class strings alone.
- The prior audit parsed ZTFJ coordinate-name identifiers, but no DR24 OID association has run. ZTFJ names are not DR24 OIDs. Preserve multiple DR24 OIDs per physical source, ambiguous matches and unmatched rows.
- LEAVES light curves are already preprocessed and multi-survey. They must not replace raw DR24 observations or be treated as DR24 photometry. Use them as a label/reference layer only after source-specific rights, taxonomy, and identity association are accepted.
- The paper says ASAS-SN and Gaia variable labels were selected at classification probability >= 0.99; ZTF labels were selected at FAP < 0.001. These are catalogue/classifier-derived labels, not a uniform spectroscopic truth set. The non-variable sample was built from positions offset by 2 arcmin from variables and filtered for blend flags; treat it as a control sample, not independently confirmed non-variable truth.
- The paper shifts each time series so its first observation is at time zero and applies further cleaning. The packaged light curves are not raw DR24 photometry. Its published class-wise 80:20 split and reported F1 scores are not project validation evidence; rebuild object-level splits and evaluate independently.
- The NADC CSV direct download is `https://nadc.china-vo.org/res/file_upload/download?id=47413`. A direct download attempt in this session failed; the prior audit file is therefore not independently revalidated against the official download.
- **Disposition:** strongest current WKS-02 candidate, but **NOT APPROVED**. Required gates: exact NADC file/hash reconciliation, source-level component filtering, Gaia commercial-rights clarification, resolution/exclusion of the 81 conflicts, taxonomy crosswalk, and bounded DR24 identity association.

### 2.3 ALeRCE — frozen reference snapshot

- Official frozen record: [Zenodo 4279623](https://zenodo.org/records/4279623), v1, published 2020-11-18, data cutoff 2020-06-09. The record's Rights metadata confirms **CC BY 4.0**. This resolves the licence uncertainty for this frozen archive only; it does not automatically establish rights for live TAP data or other exports.
- The archive hash is MD5 `f0c8c47fb530613718a3cf0c4678a3e4` (matched) and SHA-256 `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`. The archive size is 1,121,636,335 bytes. All three published CSV members are present.
- The labelled CSV contains 123,496 rows and 123,496 unique non-empty OIDs, 15 observed classes, zero duplicate OID groups, zero conflicting-label OIDs, zero null OIDs and zero null labels. These remain catalogue-derived reference labels, not independent astrophysical ground truth.
- The companion feature and classifier-output tables each contain 868,371 rows. The exact OID crosswalk finds all 123,496 labelled OIDs in both tables, with zero labelled IDs missing. This is a measured table-level subset relation. It is consistent with the paper's description of a broader 868,371-source ZTF classification population with at least six g- or r-band detections; it is not evidence that the labelled and prediction populations are disjoint, and predictions are not ground-truth labels.
- The feature CSV has 184 columns including the OID column. The public training notebook is pinned to repository commit `6142723aeb886d3adfeccf132c62e9c23ac75bdf`, notebook Git blob `defeae12ab7094c343894714222f67b51c0c8385`. Its 29-column exclusion list plus removal of `Mean_1` and `Mean_2` reconstructs 152 model-input features, matching the 152 features reported in [Sánchez-Sáez et al.](https://arxiv.org/abs/2008.03311). The paper reports 142 ZTF-derived features plus 10 other features. The ten names `gal_b`, `gal_l`, `rb`, `sgscore1`, `W1-W2`, `W2-W3`, `r-W3`, `r-W2`, `g-W3` and `g-W2` are inferred from the reconstructed schema and paper descriptions; their upstream provenance is not independently validated in this audit. The reconstructed ordered 152-feature list has zero exact-name overlap with the frozen v0.2 42-feature schema. This is an exact-name comparison only; it does not prove scientific non-equivalence or provide a feature mapping.
- The pinned notebook trains a hierarchical imbalanced-learn BalancedRandomForestClassifier, with 500 estimators per component. It does not implement the Preview 6 XGBoost/LightGBM requirement. Its stratified 80/20 train-test split does not specify `random_state`, so the exact historical split cannot be reproduced from this notebook alone. The notebook's `label_order` is used for reporting/confusion matrices; probability-column order is taken from each estimator's `classes_` and must not be assumed to match it.
- The training notebook was inspected at source level but was **not executed** against the archive in this audit. The 152-feature reconstruction is not evidence that the original training run or model artifact has been reproduced.
- The frozen archive licence is CC BY 4.0 and the public training-code repository declares MIT. Preserve attribution to the dataset authors and cite the paper. Do not assume these rights approve a new training cohort or redistribution of other upstream catalogues.
- The fixed 100-object, class-stratified identity sample and DR24 positional-association pilot are implemented in the research branch. The source-backed heavy run has not yet completed. Positional candidates must remain distinct from confirmed physical-source identities.
- **Disposition:** frozen archive rights and archive integrity are verified; the source-level 152-feature schema is reconstructed; **WKS-02 remains NOT APPROVED**. Training approval remains `NOT_GRANTED` pending source identity association, label suitability review, leakage-safe cohort definition and independent evaluation design.

### 2.4 Excluded candidate families

- BTS: inactive for this Preview 6 scope; do not acquire or substitute it without a new written Project Owner scope decision.
- StarEmbed: deferred until after Park presentation under the active scope freeze.
- CPVS reconstruction: outside the Preview 6 acceptance path. Do not use the LEAVES ZTF component as a reason to reopen CPVS reconstruction.
- Model-generated or ALeRCE-predicted labels must not be promoted to ground truth.

## 3. Role-based think-tank findings

1. **Chief Scientist / PI:** require a scientifically meaningful taxonomy and explicit label semantics.
2. **ZTF survey specialist:** keep DR24 source-native identifiers and release context intact.
3. **Variable/transient astrophysicist:** verify that each label denotes the intended astrophysical class, not merely a broker output category.
4. **Time-series statistician:** do not derive labels from light-curve features or use feature thresholds as hidden ground truth.
5. **Astroinformatics engineer:** pin query, schema, source version, row count and hashes.
6. **Cross-match specialist:** keep confirmed, ambiguous, unmatched and rejected associations distinct; do not join by coordinate proximity alone.
7. **ML scientist:** distinguish weak-label imitation from independently validated classification.
8. **Benchmark/validation specialist:** reserve independent labelled objects for evaluation and enforce object-level leakage controls.
9. **Software architect:** represent label source, role, taxonomy and identity association as versioned contracts.
10. **Backend engineer:** make source selection explicit and prevent silent fallback.
11. **MLOps/security specialist:** keep live acquisition behind explicit bounded workflow authorization.
12. **QA/reliability engineer:** test missing labels, unknown classes, duplicate IDs, ambiguous matches and forbidden label promotion.
13. **Scientific UX designer:** display label source and evidence limitations in the application.
14. **Product manager:** do not promise a labelled cohort until its rights and scientific fitness are approved.
15. **Documentation specialist:** keep data cards, manifests and acceptance matrices aligned.
16. **Independent Red Team:** reject any WKS-02 PASS claim without a real cohort, source association evidence and an inspectable provenance package.

## 4. Decision

**WKS-02 remains NOT VERIFIED. No labelled public DR24 cohort is approved.**

Do not create a placeholder labelled manifest, assign synthetic labels, or train a model from the DR24 metadata probe. Do not silently use ALeRCE predictions as independent truth.

The next safe sequence is:

1. Obtain written confirmation of data-use and redistribution terms for any candidate label source.
2. Pin the source version or exact query and retrieval timestamp.
3. Freeze taxonomy, class mapping and label semantics.
4. Build a small, bounded association pilot between labelled source IDs and DR24 OIDs.
5. Record confirmed, ambiguous, unmatched and rejected associations with evidence.
6. Validate duplicates and object-level train/calibration/test separation.
7. Only then create the immutable labelled-cohort manifest and proceed to WKS-05.

Heavy external acquisition must remain disabled until resource bounds, query limits, expected storage and retry behavior have been reviewed and the run is explicitly authorized through the approved workflow.

## 5. References

- Park worksheet AP-02-140503, Section 2-10.
- Project manifest: `configs/benchmarks/ztf_dr24_source_subset.json`.
- Project manifest: `configs/benchmarks/alerce_reference.json`.
- Project data card: `docs/DATA_CARD.md`.
- IRSA DR24 release notes: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf
- IRSA data-use terms: https://irsa.ipac.caltech.edu/data_use_terms.html
- ZTF Open Data Registry and product DOIs: https://registry.opendata.aws/ztf/
- ALeRCE TAP access guide: https://science.alerce.online/services/accessing-data-tap/
- ALeRCE TAP service metadata: https://tap.alerce.online/tap


## Addendum — StarEmbed candidate re-assessment and provenance discrepancy (2026-12-01)

This addendum supersedes the earlier sentence in Section 2.4 that described StarEmbed as deferred until after the Park presentation. Under the current Preview 6-only scope, StarEmbed is now being actively assessed as a **candidate** for WKS-02 and WKS-05. It is not approved as a training cohort.

### Published dataset and source-audit evidence

- The StarEmbed paper states that its labelled light curves use ZTF DR23 and the Catalina Surveys Periodic Variable Star Catalog (CSPVS). It reports filters for bad DR23 epochs, curves with fewer than 32 observations, curves without both g and r, and classes with fewer than 350 examples. It describes the released dataset as having a permissive reuse licence.
- The Hugging Face dataset card declares MIT and describes 42,585 rows with the seven ID classes and ten OOD classes.
- The pinned audit run [46615079358](https://github.com/saeed92m/ztf-classifier/actions/runs/46615079358) resolved dataset revision `33046797fb619f93a991aa4e38a9dc36f27e2d24` and verified all five Parquet file hashes. Its artifact is recorded in the acceptance matrix.
- Raw snapshot: 42,585 rows and 42,583 unique source IDs. Raw audit FAIL: one duplicate ID within Train and one ID shared between Train and Test.
- The group-safe derived candidate excludes every duplicate occurrence and applies at least 32 valid observations after point-level rejection. Counts: Train 27,996; Validation 3,967; Test 7,953; OOD/anom 1,039. All seven ID classes remain in each supervised split and all ten OOD classes remain in anom.
- The candidate differs from the paper's Table 1 by -5 Train, -1 Validation and -4 Test. The audit decomposes this as six quality exclusions after the paper's g/r-presence counts and four duplicate occurrences removed for split isolation. The publisher's Parquet files and split assignments remain unchanged.
- Candidate status: `READY_FOR_FEATURE_ADAPTER`. This is not an accepted training cohort. No model training or evaluation has been performed.

### New source-release provenance discrepancy

A cross-check of the public reproducibility repository found a material inconsistency:

- The StarEmbed paper Section III identifies ZTF DR23 as the observation source.
- The public repository's `src/datasets/ZTF/README.md` points to `query_csdr1_from_ztf.py` as the script used to cross-match ZTF and CSDR1 stars.
- That script sets `ZTF_SOURCES = "https://data.lsdb.io/hats/ztf_dr14/ztf_source"`.

This may be an older or exploratory script. It does not prove that the released Hugging Face Parquet files were generated from DR14. However, the current evidence does not reconcile the difference. Do not silently label the released files as DR23-derived until the authors' actual data-preparation lineage is established.

### Time and rights limits

- The released schema contains `mjd`; the paper describes time as MJD but does not state the time scale or correction. ZTF DR23 documentation distinguishes GUI `mjd` exposure-start timestamps from `hjd`/`hmjd` exposure-midpoint timestamps. DR24 `hmjd` is heliocentric-based and exposure-midpoint. No conversion was applied; DR23-to-DR24 feature transfer remains NOT_VERIFIED.
- The paper says the released dataset has a permissive reuse licence and the Hugging Face card declares MIT. IRSA states most public hosted data have no usage restrictions. CDS terms still require compliance with the licence attached to the specific VizieR catalogue. This review is not a legal opinion and does not establish that the dataset publisher can relicense every upstream component under MIT.
- Before WKS-02 can pass, reconcile the actual ZTF release lineage, inspect the CSPVS/VizieR table-specific licence and source acknowledgements, and record a project-level rights decision for model training and any redistribution.

### Disposition

**WKS-02 remains NOT VERIFIED.** StarEmbed remains the strongest current candidate, but it is not approved for model training until the source-release discrepancy and rights review are resolved. Preserve the raw-source FAIL and group-safe candidate as separate states. Do not change the 32-observation rule or the publisher's splits to force a match.


## Acceptance-scope clarification — 2026-12-01

The earlier wording in Section 1 that could be read as requiring every training record to be associated with a DR24 OID is superseded.

Worksheet AP-02-140503 Section 2-10 requires public labelled training data with a pinned version, object identifiers, label provenance and processing history. It does **not** generally require a DR24 cross-match for every training record. WKS-01 separately covers DR24 ingestion. A DR24 association is required only when the product makes a specific identity, overlap or transfer claim.

For a standalone labelled ZTF training dataset, WKS-02 must instead establish:
- exact source revision and file hashes;
- source identifiers and label provenance;
- taxonomy and split definitions;
- source data release and time semantics;
- data-quality exclusions and duplicate/split isolation;
- applicable licence and third-party rights.

This clarification prevents an unnecessary cross-match gate. It does not waive the unresolved StarEmbed DR23-versus-DR14 source-lineage discrepancy or the rights review. StarEmbed remains a candidate, not an accepted training cohort.


## Pinned-source MJD range check — preliminary result (run 46625056659)

The first full-dataset time-range pass on the pinned Parquet revision found:

| Band | Minimum MJD | Maximum MJD | Span |
|---|---:|---:|---:|
| g | 58202.2578125 | 59829.49609375 | 4.46 years |
| r | 58197.125 | 59829.515625 | 4.47 years |
| i | 58214.359375 | 59341.40234375 | 3.09 years |

No source epoch exceeded MJD 59830, the documented DR14 public-data cutoff used by this diagnostic. The g/r data range is therefore **compatible with DR14 coverage**. It does not prove DR14 origin, but it does not independently substantiate the paper's DR23 source claim either. The public builder script's DR14 HATS reference and the pinned data's MJD ceiling remain unresolved evidence.

The first implementation tested one assumed `feat_dynamic_real` alignment. That assumption is not accepted. The audit code has been revised to test preceding/following offsets, signed/absolute adjacent-MJD differences, and elapsed-time-from-first alternatives. Do not interpret the preliminary delta_t mismatch counters from run 46625056659. Review the revised report before using this field.

**Disposition remains unchanged:** source release lineage NOT VERIFIED; WKS-02 PARTIAL; StarEmbed not approved for model training.


## Addendum — ALeRCE frozen-reference license verified (2026-12-02)

The versioned Zenodo record for **v1** explicitly lists **Creative Commons Attribution 4.0 International (CC BY 4.0)** in its Rights section:

- Record: https://zenodo.org/records/4279623
- DOI: `10.5281/zenodo.4279623`
- Published version: `v1`, 2020-11-18
- License: CC BY 4.0
- License text: https://creativecommons.org/licenses/by/4.0/

The acquired archive was independently checked against the publisher's MD5:
`f0c8c47fb530613718a3cf0c4678a3e4` (match). Its SHA-256 is
`427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`;
its exact size is 1,121,636,335 bytes.

The labelled CSV audit found 123,496 rows, 123,496 unique non-empty string OIDs,
15 observed source-native classes, no duplicate OID groups, no conflicting labels,
and no null OIDs or labels. Non-numeric OIDs are expected source-native strings;
they are not treated as invalid identifiers.

**Revised disposition:** the publisher-declared license is VERIFIED. The dataset
is still **NOT APPROVED as the Preview 6 training cohort**. ALeRCE labels remain
weak catalogue-reference labels, not independent astrophysical ground truth.
The current audit verifies archive integrity and the labelled CSV only; it checks
that the feature and unlabeled-output CSV members exist, but does not audit their
internal schemas or contents.

The publisher's record also defines the roles of these files:
- `labeled_set_lc_classifier_SanchezSaez_2020.csv`: labelled set described in Section 2.2 of the associated paper.
- `features_for_lc_classifier_20200609.csv`: features computed for the **unlabeled** ZTF set through 2020-06-09.
- `ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv`: model probabilities and predictions for the **unlabeled** ZTF set.

Therefore, the companion feature table must not be assumed to contain feature rows for the labelled cohort. The updated audit will calculate exact source-native OID intersections and report coverage. A table-level OID overlap does not establish astrophysical source identity. A reproducible labelled cohort, source identity
association, ambiguity accounting, leakage-safe splits, and separate independent
evaluation remain open. Training approval remains `NOT_GRANTED`.

This addendum does not change the v0.2.0 baseline, Preview 5, model artifacts,
class order, or scientific acceptance criteria.


## Expanded all-member audit — 2026-12-02

**Workflow:** [46872971435](https://github.com/saeed92m/ztf-classifier/actions/runs/46872971435)  
**Artifact:** `15597459896` — `frozen-reference-evidence-alerce_reference_frozen_20200609`  
**Disposition:** `AUDIT_REVIEW_REQUIRED`  
**Training approval:** `NOT_GRANTED`

The pinned publisher archive was reacquired. Both the expected MD5 and the recorded SHA-256 matched:
- Archive size: 1,121,636,335 bytes
- MD5: `f0c8c47fb530613718a3cf0c4678a3e4`
- SHA-256: `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`

All three CSV members were streamed and audited:

| Member | Rows | Unique OIDs | Columns | Duplicate OID groups |
|---|---:|---:|---:|---:|
| Labelled set | 123,496 | 123,496 | 6 | 0 |
| Feature table | 868,371 | 868,371 | 184 | 0 |
| Unlabeled model outputs | 868,371 | 868,371 | 38 | 0 |

The labelled table has 15 classes, no null OIDs, no null labels, no duplicate OID groups and no conflicting labels. It includes `ra`, `dec`, `source` and `id_source`, which makes a controlled positional-association pilot possible.

### Identifier crosswalk finding

Exact string OID comparison found:
- Labelled set → feature table: 123,496 / 123,496 IDs (100% coverage).
- Labelled set → unlabeled model outputs: 123,496 / 123,496 IDs (100% coverage).
- The feature table and output table have the same 868,371-ID set hash.

This is a surprising result because the publisher describes the companion feature and output tables as belonging to the unlabeled ZTF set. The result is an exact table-level identifier overlap only. It does not establish physical-source identity, explain the publisher's "unlabeled" terminology, or prove that the feature values are appropriate for supervised training.

### Feature-schema incompatibility

The ALeRCE feature table has 184 columns. Exact-name comparison with the frozen project `V02_FEATURES` list found **0 of 42** matching names. It is therefore not a direct input table for the frozen v0.2 model. No feature renaming or inferred mapping is permitted.

The ALeRCE predictions and probabilities are outputs of the reference classifier. They are not independent labels and must not be used as ground truth or as an independent evaluation set.

### Next scientific action

1. Build a deterministic 100-object stratified sample from the labelled set, retaining OID, class, coordinates, `source` and `id_source`.
2. Crossmatch this sample against the DR24 Objects HATS catalogue at 1 arcsec, with a 10 arcsec sensitivity pass.
3. Preserve every candidate, separation, ambiguity and unmatched result. Treat every positional result as a candidate association, not a confirmed physical identity.
4. Review source-catalogue semantics and coordinate provenance before approving any cohort.
5. Re-extract the project's own feature schema from DR24 light curves. Do not train on the 184-column ALeRCE table as if it were the v0.2 feature schema.

No model training or baseline change is authorized by this audit.

### Coordinate interpretation

The ALeRCE API documentation specifies right ascension and declination in degrees, and its published cross-match interface accepts RA/Dec columns with an angular search radius. The pilot therefore interprets the labelled CSV's `ra` and `dec` fields as degrees. The frozen labelled CSV does not declare a coordinate reference frame or epoch. The pilot does not apply proper-motion or epoch propagation. Any DR24 match remains a positional candidate until `source` and `id_source` provenance and coordinate epoch are reviewed.

The fixed sample uses seed `20261202`, six objects per observed class, then deterministic extras to reach 100. It is an internal diagnostic pilot only. It is not a numerical minimum in the Park acceptance worksheet and is not an approved training cohort.

References:
- ALeRCE API coordinate units: https://alerce.readthedocs.io/en/latest/apis.html
- ALeRCE cross-match service description: https://iopscience.iop.org/article/10.3847/1538-3881/abe9bc/pdf#page=14

The 100-object sample is an internal diagnostic pilot for source association. It is not a numerical minimum stated in the Park acceptance worksheet and it is not an approved training cohort.


## Addendum — ALeRCE archive, licence and feature-schema verification (2026-12-02)

This addendum supersedes the earlier Section 2.3 statements that the frozen Zenodo archive licence was unresolved and that the companion tables could not be cross-walked to the labelled set.

### Verified evidence

1. Zenodo record 4279623 v1 identifies the three archive members and the CC BY 4.0 licence.
2. The downloaded archive's MD5 matches the publisher's checksum. SHA-256 and archive size are recorded in the audit report.
3. The labelled set contains 123,496 unique OIDs and 15 source-native classes. No duplicate OID groups or conflicting labels were found in the labelled CSV.
4. All labelled OIDs are present in both the 868,371-row feature table and the 868,371-row classifier-output table. The paper describes the larger population as ZTF sources with at least six g- or r-band detections. This overlap is consistent with the labelled catalogue sample being drawn from the ZTF classification population; it must not be reported as a dataset integrity failure.
5. The pinned public training notebook and feature CSV header reconstruct the published 152-feature input list. The feature list hash and exact v0.2 name-overlap result are recorded in the generated audit report.

### Remaining limits

- The notebook source was not executed. No historical training run or model artifact has been reproduced.
- The OID crosswalk is a table-level identifier match. It is not a new astrometric identity adjudication against DR24.
- The 100-object DR24 association pilot has not yet produced a verified result.
- ALeRCE labels remain catalogue-derived reference labels, not independent astrophysical truth.
- **Training remains prohibited until WKS-02 cohort approval is explicitly granted.** No baseline model or feature schema is changed by this audit.
