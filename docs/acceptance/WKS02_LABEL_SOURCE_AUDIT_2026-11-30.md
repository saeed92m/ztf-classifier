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

### 2.3 ALeRCE

- The official ALeRCE TAP documentation describes public TAP access to object, detection, feature and probability tables, including the ZTF schema. It recommends TAP for programmatic queries.
- The repository's frozen v0.2 benchmark contains 150 objects, 15 classes and 10 objects per class. Its labels are explicitly ALeRCE reference/weak labels, not independent astrophysical ground truth.
- The current `alerce_reference` manifest declares `evaluation_role=reference_system`, a reference-system taxonomy, and `is_ground_truth=false`.
- The official TAP access material inspected for this audit does not establish a clear data-file license or redistribution permission for a pinned classification-label export. Public query access alone is not treated as a redistribution license.
- ALeRCE outputs may be useful for a clearly named reference-agreement or weak-label experiment. They must not be reported as independent scientific truth. Any use as a training-label source requires explicit label semantics, a pinned query/retrieval snapshot, a rights review, and a separately held-out independent evaluation design.
- **Disposition:** conditional reference/weak-label candidate only; not approved as the WKS-02 cohort.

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


## Addendum — independent StarEmbed source-lineage and rights recheck (2026-12-19)

This addendum records a read-only recheck of the public StarEmbed paper, repository, dataset card and the upstream CSPVS catalogue. It does not approve the candidate or authorize model training.

### Verified source evidence

1. **Published paper.** The ICML 2026 paper in Proceedings of Machine Learning Research describes the released benchmark as ZTF DR23 light curves matched to the Catalina Surveys Periodic Variable Star Catalog (CSPVS). It describes a seven-class periodic-variable dataset.  
   Source: https://proceedings.mlr.press/v306/li26t.html

2. **Public preparation repository.** The StarEmbed repository README points to its dataset-preparation scripts. Its ZTF dataset README points to `src/datasets/ZTF/query_csdr1_from_ztf.py`. The current script:
   - reads `CSDR1_varstars.txt`;
   - loads `https://data.lsdb.io/hats/ztf_dr14/ztf_source`;
   - uses a 2-arcsecond cone search;
   - currently calls the helper with `n_stars=20`.

   The file history shows this script and the README were last changed in commit `b76a83af49af29c7042e436b950fc1fd360fa7bd` on 2025-10-07. The script is an exploratory helper. It does not document or prove the complete process that generated the released 42,585-row Parquet files.  
   Sources:
   - https://github.com/skai-institute/StarEmbed
   - https://github.com/skai-institute/StarEmbed/blob/master/src/datasets/ZTF/README.md
   - https://github.com/skai-institute/StarEmbed/blob/master/src/datasets/ZTF/query_csdr1_from_ztf.py
   - https://github.com/skai-institute/StarEmbed/commit/b76a83af49af29c7042e436b950fc1fd360fa7bd

3. **Dataset and code licences.** The Hugging Face dataset card declares MIT. The GitHub repository also contains an MIT licence for its code. These declarations are relevant evidence, but they do not independently establish that the dataset publisher had authority to relicense every upstream CSPVS catalogue record and ZTF observation under MIT. Dataset rights and software-code rights must remain separate.  
   Sources:
   - https://huggingface.co/datasets/StarEmbed/ZTF_40k
   - https://github.com/skai-institute/StarEmbed/blob/master/LICENSE

4. **Upstream CSPVS catalogue.** The official VizieR record identifies catalogue `J/ApJS/213/9`, Drake et al. (2014), and table3 contains 47,055 periodic-variable records. The accessible catalogue page does not resolve a specific reuse licence for this source in the current inspection. CDS legal terms state that reuse must follow the relevant dataset licence and that contributor-held or third-party rights may apply. Public access alone is not a commercial redistribution permission.  
   Sources:
   - https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/213/9
   - https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/J/ApJS/213/9?format=html&tex=true
   - https://cds.unistra.fr/legals/

5. **Time-series compatibility.** The previous pinned-data audit reported a maximum MJD of 59829 in the g and r bands. That range is compatible with the DR14 cutoff used in the prior diagnostic. It does not prove that the released Parquet files were generated from DR14, and it does not resolve the paper's DR23 statement. The time scale and timestamp semantics also remain unverified.

### Interpretation

- The paper's DR23 statement and the repository helper's DR14 HATS endpoint are inconsistent records of source lineage.
- The helper does not prove the released dataset came from DR14; it may be an older or exploratory script.
- The dataset card's MIT declaration does not, by itself, resolve upstream rights for CSPVS or the ZTF observations.
- The exact data-preparation commit, source query, source-release identifier, row-level lineage and rights basis for the released Parquet files remain unverified.

### Decision

**WKS-02 remains NOT VERIFIED. StarEmbed remains a candidate, not an approved Preview 6 training cohort.**

Do not train or publish a Preview 6 model from this candidate until the following evidence is obtained:

1. Author confirmation of the actual ZTF release used to create the released Parquet files.
2. The exact preparation code revision and reproducible source-to-Parquet manifest.
3. Written clarification of the rights to use CSPVS labels and ZTF observations for model training, commercial product use and any dataset redistribution.
4. A source-level mapping between each released row and its CSPVS record, with unmatched and ambiguous records retained.
5. Reproduction of the published split and the project's group-safe split checks from the pinned source bytes.

If the source lineage or rights cannot be established, reject StarEmbed for the product training cohort. Do not infer permission from public availability or from the repository's software licence.


## Addendum — ALeRCE label semantics, archive and rights recheck (2026-12-19)

This read-only review separates the frozen 2020 labelled archive from the live ALeRCE classifier outputs. They are different data products and must not share a single `ground_truth` designation.

### Frozen labelled archive

- Zenodo record `10.5281/zenodo.4279623` describes a frozen snapshot through 2020-06-09. It includes a labelled-set CSV, features for the unlabeled ZTF set, and ALeRCE classifier outputs. The archive is approximately 1.1 GB.
- The 2020 paper states that the labelled set was assembled from multiple external catalogues: ASAS-SN, Catalina Surveys, LINEAR, Gaia DR2, TNS, Roma-BZCAT, MILLiQUAS, Oh2015, SIMBAD and additional CV catalogues compiled by Abril et al.
- The paper says that the labels from those catalogues were used; other catalogue properties such as periods, colours and redshifts were not used as label inputs. This does not make the labels independent spectroscopic truth. Their provenance and confirmation method remain catalogue-specific.
- The paper reports a strongly imbalanced labelled set. Its reported bottom-level classifier results are not an independent validation result for ZTF Classifier.
- The accessible Zenodo record confirms that the dataset is open and identifies the files, but the specific `license` value was not independently retrieved in this review. Zenodo's general documentation says each record's uploaded files are subject to the licence specified in that record; its default CC-BY-4.0 must not be assumed for this specific record without reading its metadata.

Sources:
- https://zenodo.org/records/4279623
- https://arxiv.org/abs/2008.03311
- https://github.com/alercebroker/light_curve_classifier_SanchezSaez_2020
- https://help.zenodo.org/docs/deposit/describe-records/licenses/
- https://support.zenodo.org/help/en-gb/2-content/21-can-i-get-permission-to-use-a-specific-record

### Live ALeRCE TAP output

- The current `ztf.probability` table describes classification probabilities assigned by ALeRCE classifiers. It exposes `class_name`, `classifier_name`, `classifier_version` and `probability`.
- Those records are model outputs. They are suitable for a clearly named reference-agreement or monitoring comparison when the classifier name/version and retrieval snapshot are pinned. They are not independent labels and must not be promoted to ground truth.
- ALeRCE's access guide states that its TAP service remains live and updated. A live query therefore does not produce a frozen training cohort unless the exact query, timestamp, result bytes and hashes are retained.

Sources:
- https://tap.alerce.online/tableinfo/ztf.probability
- https://science.alerce.online/services/accessing-data-tap/
- https://tap.alerce.online/tap

### Rights and WKS-02 disposition

The frozen archive and the live TAP service have different provenance and licensing questions. The archive's exact Zenodo licence and the rights for the upstream catalogue components have not been established here. The live TAP service's public query availability is not, by itself, a redistribution licence for a pinned export.

**ALeRCE remains a reference/weak-label candidate, not an approved Preview 6 training cohort. WKS-02 remains NOT VERIFIED.**

Before approval:
1. Retrieve and preserve the Zenodo record's machine-readable rights metadata for DOI `10.5281/zenodo.4279623`.
2. Review the applicable rights for each upstream catalogue used to construct the labelled set, including any restrictions on commercial training and redistribution.
3. Pin the exact archive bytes and the source-to-label mapping.
4. Keep current TAP predictions in a separate reference-system role with classifier name, version and retrieval snapshot.
5. Define an independent evaluation set that does not reuse ALeRCE predictions or the same source labels as ground truth.

## Addendum — Zenodo rights metadata resolved for the frozen ALeRCE archive (2026-12-19)

A direct read of the Zenodo record's machine-readable API metadata resolved one part of the previous rights question:

- Record: `10.5281/zenodo.4279623`, version v1.
- Access: `open`.
- Declared dataset licence: `CC-BY-4.0`.
- File: `files_for_lc_classifier_SanchezSaez2020.tar.gz`.
- Exact file size: 1,121,636,335 bytes.
- Published MD5: `f0c8c47fb530613718a3cf0c4678a3e4`.
- Record created: 2020-11-18; metadata last modified: 2021-02-19.

This supersedes the earlier statement that the record-specific licence had not been retrieved. The dataset-level CC-BY-4.0 declaration permits commercial reuse with attribution under that licence. It does **not** by itself prove that the uploader could sublicense every third-party catalogue component included in the labelled set. The upstream catalogue rights and label provenance remain open.

Source: https://zenodo.org/api/records/4279623

### Updated disposition

The frozen ALeRCE labelled archive is now a **stronger conditional WKS-02 candidate** because its record-specific CC-BY-4.0 licence, exact file size and published checksum are verified. It is still **NOT APPROVED** as the Preview 6 training cohort until:
1. the downloaded bytes match the published MD5 and a project SHA-256 is recorded;
2. the exact labelled-set schema, class counts, identifiers, duplicates and source provenance are audited;
3. the upstream catalogue rights are reviewed, including Gaia DR2, TNS and the other catalogues listed in the paper;
4. object-level train/calibration/test partitions are rebuilt and leakage is tested; and
5. an independent evaluation set is reserved.

Do not substitute current ALeRCE TAP probabilities for this frozen labelled archive. The live probability table remains model output and reference-system data.
