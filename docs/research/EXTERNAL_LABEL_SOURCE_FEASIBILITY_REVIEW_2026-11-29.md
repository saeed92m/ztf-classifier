# Project Owner scope reset — 2026-11-30

**This review is limited to WKS-02 of worksheet AP-02-140503.** It does not add a dataset-size threshold or approve a source. The 100,000-light-curve target is deferred until after Preview 6. Only the 15 worksheet claims WKS-01–WKS-15 define acceptance.

## Current source qualification status — 2026-11-30

- Hugging Face `hombit/ztf-bts-xmatch`: public card describes 10,311 rows and 35 distinct type values, but the dataset card says TODO and no explicit data license was visible in the inspected card. Not approved.
- Zenodo 10.5281/zenodo.21628415: the record describes 6,221 classified sources (5,113 AGN, 1,042 SN, 66 TDE). SN/TDE labels cite BTS/TNS/manyTDE; AGN labels are catalogue-based, not spectroscopic. No clear record license was verified in the inspected record page. Not approved.
- LEAVES DR1: the official NADC record is public and displays CC BY 4.0. The supplied CSV audit recorded 1,112,515 rows and 1,100,564 unique IDs; the NADC record reports 1,112,545 total light curves, leaving a 30-row discrepancy. The audit found 81 cross-band conflicts, all in ASASSN-V IDs. Gaia-derived content has a separate CC BY-NC 3.0 IGO notice at Gaia@AIP, so commercial use of those rows needs written clarification. DR24 matching has not run. LEAVES is the primary conditional WKS-02 candidate, not an approved cohort.
- ALeRCE Zenodo 4279623: public labelled-set record and related code are available, but the record page inspected here did not expose a clear data-file license. ALeRCE labels are reference-system labels, not independent astrophysical ground truth. Not approved as a source until rights and lineage are verified.
- Official BTS pages publish classifications and describe the survey, but the pages inspected did not provide an explicit dataset reuse license. Public visibility alone is not proof of reuse or redistribution rights.
- Zenodo's policy states that reuse is governed by each record's specific license. CC0 metadata does not grant a license to the deposited data files.

**Decision: WKS-02 remains BLOCKED. No dataset was downloaded, admitted or used for training.**

---

# External Label-Source Feasibility Review for Park Preview 6

**Document ID:** ZTF-RESEARCH-LABEL-SOURCES-2026-11-29  
**Status:** Research review — no source approved for ingestion  
**Review date:** 2026-11-29  
**Repository baseline inspected:** `main` at `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`  
**Parent delivery tracker:** Issue #158  
**Primary acceptance contract:** Worksheet AP-02-140503 WKS-01–WKS-15 (Project Owner scope reset, 2026-11-30; supersedes the prior Binding Scope Freeze as the Preview 6 acceptance basis)  
**Approval boundary:** Founder approval in the project conversation on 2026-11-29 authorizes external-source research and feasibility assessment only.

---

## 1. Executive conclusion

No single external catalogue identified in this review supplies a defensible, independently labelled cohort for all 15 frozen ZTF Classifier classes.

The strongest near-term strategy is a **multi-source, evidence-tiered label registry**, not a direct import of one large catalogue:

1. **LEAVES DR1** is a strong candidate source for a subset of variable-star classes. It contains light curves from ASAS-SN, Gaia DR3 and ZTF DR2. Its published ZTF component is approximately 477,976 light-curve entries when the ZTF counts in the paper's class-composition table are summed. This is a count of light-curve entries, not a verified count of unique physical objects.
2. **ZTF Bright Transient Survey (BTS)** is a candidate source for WKS-02 only. It provides ZTF identifiers and public classifications, but its selection function is not representative of Galactic variables, AGN or all ZTF sources. It is not approved for training or redistribution until the exact data-use rights, immutable source revision and DR24 identity association are verified.
3. **ASAS-SN Variable Stars Catalog** and **AAVSO VSX** are useful candidate indices for variable-star labels. Their source-level evidence and reuse terms must be checked row by row.
4. **MILLIQUAS** is a strong candidate for spectroscopically supported QSO/AGN labels. **Roma-BZCAT** is a focused candidate for blazar labels. **Ritter & Kolb** is a focused candidate for CV/Nova labels. **Spitzer c2d** provides high-reliability and candidate YSO catalogues, but only in five nearby molecular-cloud regions.
5. **Gaia DR3 variability classifications** provide broad class coverage and a large reference population, but the published score is not a calibrated probability. The data are licensed CC BY-NC 3.0 IGO, which creates a commercial-use restriction unless permission is obtained. Gaia classifier outputs must not be treated as independent ground truth.

**Recommendation:** advance LEAVES, BTS/TNS, ASAS-SN, MILLIQUAS, Roma-BZCAT, Ritter & Kolb, Spitzer c2d and AAVSO VSX to bounded metadata, identity and rights review. Do not ingest any of them yet. First establish source identifiers, label provenance, licence compatibility, DR24 match yield and class mapping. Keep the v0.2.0 benchmark and model unchanged.

---

## 2. Scope and authority

The Project Owner scope reset dated 2026-11-30 makes worksheet AP-02-140503 WKS-01–WKS-15 the sole Preview 6 acceptance basis. External dataset work is limited to WKS-02 source qualification. BTS/TNS may be evaluated as a candidate only if it supplies traceable labels and can be associated reproducibly with DR24; it is not approved yet.

The Founder has now approved a narrow exception: **research and evaluate external labelled-data sources for the Park cohort**. This exception does not:
- approve bulk data acquisition;
- add a source to the production source registry;
- authorize data ingestion into the repository or product;
- authorize changes to the 15-class taxonomy;
- authorize changes to the v0.2.0 model, benchmark, feature contract or acceptance criteria;
- authorize model training, calibration or release using a newly identified source.

The current scientific baseline remains:
- 15 ALeRCE reference classes;
- 150 benchmark objects, 10 per class;
- 42 features in the frozen feature contract;
- XGBoost production baseline identity `baseline_v0.2`;
- schema 1.1 and historical cutoff 59447.224132.

ALeRCE labels remain reference/weak labels, not independent astrophysical ground truth.

---

## 3. Frozen taxonomy and source coverage

The 15 frozen classes are:

`SNIa, SNIbc, SNII, SLSN, QSO, AGN, Blazar, CV/Nova, YSO, LPV, E, DSCT, RRL, CEP, Periodic-Other`.

A source must not be considered suitable merely because its class names look similar. Each mapping needs a documented scientific definition and evidence level.

| Frozen class | LEAVES DR1 | ASAS-SN variable-star catalogue | Gaia DR3 variability | BTS / public TNS |
|---|---|---|---|---|
| SNIa | No | No | No | Strong candidate; spectra/classification |
| SNIbc | No | No | No | Strong candidate; subtype completeness varies |
| SNII | No | No | No | Strong candidate; subtype completeness varies |
| SLSN | No | No | No | Candidate; small and imbalanced population |
| QSO | No | No | Candidate classifier output; not independent truth | No; AGN excluded from BTS completeness |
| AGN | No | No | Candidate classifier output; not independent truth | No; AGN excluded from BTS completeness |
| Blazar | No | No | No direct equivalent established | No |
| CV/Nova | No | Possible catalogue overlap; inspect exact types | No direct broad CV/Nova truth set established | Novae appear, but not a complete CV population |
| YSO | No | Possible catalogue overlap; inspect exact types | Candidate labels exist; require validation | No |
| LPV | Direct class family | Strong candidate | Direct class family | No |
| E | Direct eclipsing-binary family | Strong candidate | Direct eclipsing-binary family | No |
| DSCT | Direct class | Strong candidate | Direct class | No |
| RRL | Direct RR Lyrae family | Strong candidate | Direct RR Lyrae family | No |
| CEP | Direct class | Strong candidate | Direct class | No |
| Periodic-Other | ROT is a possible contributor, not an approved equivalence | Requires a formal mapping | Requires a formal mapping | No |

Additional candidate catalogues for QSO, AGN, Blazar, CV/Nova and YSO are assessed in Sections 4.6–4.9: MILLIQUAS (QSO/AGN), Roma-BZCAT (Blazar), Ritter & Kolb (CV/Nova) and Spitzer c2d (YSO). AAVSO VSX is assessed in Section 4.10 as a variable-star label index.

LEAVES provides direct candidate overlap for **five** frozen classes: LPV, E, DSCT, RRL and CEP. ROT may contribute to Periodic-Other only if the project ontology explicitly validates that mapping. Do not force this mapping to increase class coverage.

---

## 4. Candidate source assessments

### 4.1 LEAVES DR1 — priority candidate for variable-star labels

**Primary records**
- Dataset landing page: https://nadc.china-vo.org/res/r100962/
- Dataset DOI: https://doi.org/10.12149/100962
- Paper DOI: https://doi.org/10.3847/1538-4365/ad785b
- Published paper: Fei et al. (2024), *The Astrophysical Journal Supplement Series*, 275, 10.
- Dataset licence displayed by NADC: CC BY 4.0.

**Published properties**
- 977,953 variable-star light curves and 134,592 non-variable light curves.
- Nine variable subclasses: EA, EW, ROT, RRAB, RRC, CEP, SR, M and DSCT.
- Source surveys: ASAS-SN, Gaia DR3 and ZTF DR2.
- The paper's composition table lists approximately 477,976 ZTF light-curve entries across the nine variable classes.
- The published dataset contains 4.08 GB across eight files.

**Label-generation and processing caveats**
- ASAS-SN and Gaia candidate variables were selected using catalogue classification probability at or above 0.99.
- ZTF periodic-variable candidates were selected using false-alarm probability below 0.001.
- The paper removes points with magnitude errors greater than 99% and excludes curves with fewer than 20 data points.
- The paper shifts each time series so its first observation is at time zero.
- Its later preprocessing removes points identified as more than five standard deviations from the mean.
- The source catalogue methods and label evidence differ by survey. These labels are not a uniform set of spectroscopically confirmed truth labels.
- The non-variable sample was assembled from positions offset from variable stars and filtered for blend flags. It should be treated as a control/negative sample, not automatically as a spectroscopically confirmed non-variable population.
- The paper reports an 80:20 class-wise train/test split. The inspected description does not establish a physical-object-grouped split across all surveys and bands. The published scores must not be reused as independent performance evidence for this project.

**Use recommendation**
- Do not use the packaged light curves as a substitute for raw DR24 observations.
- First inspect the label-file schema and confirm whether it preserves survey, source identifier, coordinates, coordinate epoch, band and original catalogue provenance.
- If source identity can be recovered, use the catalogue labels as candidate training references, then retrieve the corresponding raw DR24 light curves.
- Preserve the original label source and evidence type for every object.
- Rebuild object-level splits. Group all filters, survey duplicates and aliases for one physical object into one split.
- Keep LEAVES-derived labels out of the independent evaluation set if they also contribute to training.

**Blocking uncertainties**
- The paper and landing page inspected do not document enough of the label-file identifier schema to prove that every ZTF DR2 entry can be mapped to a unique physical object and then to DR24.
- The NADC page states CC BY 4.0, while the dataset includes Gaia DR3-derived content. Gaia DR3 itself is CC BY-NC 3.0 IGO. Obtain written clarification from NADC/authors on the scope of the LEAVES licence and commercial model-training/reuse before product use.
- The reported ZTF count is a count of light-curve entries. Unique physical-object count and post-DR24-match yield remain unknown.

**Preliminary status:** CONDITIONAL CANDIDATE — metadata, identity and licence review required.

### 4.2 ZTF Bright Transient Survey (BTS) — priority candidate for transient labels

**Primary records**
- BTS sample and statistics: https://sites.astro.caltech.edu/ztf/bts/bts.php
- Sample Explorer documentation: https://sites.astro.caltech.edu/ztf/bts/explorer_info.html
- BTS statistical sample paper: https://doi.org/10.3847/1538-4357/abbd98
- Current public classifications are largely announced through TNS.

**Published properties**
- The BTS page reports 11,819 spectroscopically confirmed transients brighter than 19 mag at the time of this review, including 11,675 supernovae and 144 other transients.
- The catalogue exposes ZTF ID, TNS ID, coordinates, classification and other sample properties.
- For events meeting the survey's quality and visibility criteria, the BTS reports approximately 95% spectroscopic completeness to 18.5 mag.

**Selection and quality caveats**
- The high-completeness statement applies only to qualifying extragalactic transients with adequate pre-peak, peak and post-peak coverage, visibility and other survey conditions.
- BTS is not complete for Galactic variables or non-transients. The Explorer documentation explicitly says these populations are generally removed by the alert filter or scanners and are only retained if they were at some point considered possible extragalactic transients.
- AGN are excluded from the core BTS transient completeness definition.
- Subtype completeness is lower than broad SN-type completeness.
- The Explorer documentation warns that a small number of TNS matches are wrong.
- The public table can include non-final classifications and does not include non-public classifications.

**Use recommendation**
- BTS is the strongest candidate in this review for a spectroscopically supported transient-label cohort.
- Require public classification status and capture classification evidence, date, reported type, spectrum availability and source/report identity.
- Use the ZTF ID as a candidate join key, but verify the match with coordinates and aliases. Do not trust a TNS cross-match alone.
- Pin a dated BTS/TNS snapshot and preserve later classification revisions separately.
- Do not use BTS to represent the full ZTF population or to label periodic variables, AGN or Galactic sources.

**Scope note**
- BTS/TNS is a candidate for WKS-02 only. No acquisition, model training, source-registry admission or use in the Preview 6 cohort is approved until its data-use rights, immutable revision, label provenance and DR24 identity association are verified.

**Preliminary status:** HIGH-VALUE RESEARCH CANDIDATE — not authorized for ingestion.

### 4.3 ASAS-SN Catalog of Variable Stars — candidate label index

**Primary record**
- VizieR catalogue II/366: https://cdsarc.cds.unistra.fr/viz-bin/cat/II/366
- ReadMe: https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/II/366?format=html&tex=true
- Catalogue papers include Jayasinghe et al. (2018–2021) and Christy et al. (2023).

**Published properties**
- The VizieR ReadMe lists 687,695 catalogue records in the available file.
- The catalogue combines multiple ASAS-SN variable-star catalogue papers and includes cross-identifications.
- The catalogue description states that candidate variables are classified using a random-forest classifier and visually verified.
- The constituent papers include new ASAS-SN discoveries and light curves for variables previously discovered by other surveys.

**Caveats**
- The catalogue is a mixture of source populations and catalogue vintages. A single global label-confidence assumption is not justified.
- Its magnitude, cadence, saturation and survey-selection properties differ from ZTF.
- The VizieR record inspected did not expose a populated licence field. Public download access is not, by itself, proof of commercial reuse permission.

**Use recommendation**
- Use as a candidate label index for periodic and long-period variable classes after recording the original catalogue paper and type for every row.
- Keep source discovery, catalogue classification and any independent spectroscopic evidence as separate fields.
- Confirm licence and reuse terms before inclusion in a commercial product or model-training release.

**Preliminary status:** CANDIDATE — provenance and licence review required.

### 4.4 Gaia DR3 variability classifications — broad but restricted reference

**Primary records**
- ESA Gaia DR3 variability documentation: https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu7var/sec_cu7var_cls/
- Processing steps: https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu7var/sec_cu7var_cls/ssec_cu7var_cls_processing.html
- Gaia@AIP table metadata: https://gaia.aip.de/metadata/gaiadr3/vari_classifier_result/

**Published properties**
- Gaia DR3 publishes over 10 million general variability classifications across 24 variability types, with separate galaxy and AGN candidate tables.
- The pipeline cross-matches literature catalogues, ranks those catalogues by reliability per class, selects training representatives and combines results from multiple classifiers.
- The published `best_class_score` is the median of normalized ranks of classifier probabilities. It is not a calibrated class probability. Up to 12 classifiers may contribute, depending on source and class.

**Caveats**
- The Gaia classification is itself a machine-learning result. It is useful as a reference or weak label, but not as independent ground truth for evaluating another classifier.
- Gaia source positions refer to Gaia epochs and must be propagated with proper motion when appropriate.
- Gaia DR3 data are published under CC BY-NC 3.0 IGO. Commercial use requires separate authorization.

**Use recommendation**
- Do not use Gaia classifier output as the independent validation set.
- Do not include Gaia DR3 data in a commercial training or distribution workflow unless the applicable licence and required permissions are confirmed.
- If later approved for non-commercial research, retain `best_class_name`, `best_class_score`, source ID, release and classifier metadata separately. Never rename the score as probability or confidence without calibration.

**Preliminary status:** REFERENCE ONLY / COMMERCIAL USE BLOCKED PENDING PERMISSION.

### 4.5 Transient Name Server (TNS) — classification evidence service

**Primary records**
- TNS API guide: https://www.wis-tns.org/node/20752
- TNS FAQ: https://www.wis-tns.org/content/faq
- TNS provides a daily public CSV with basic public object details and Search/Get APIs. API use requires a bot API key.

**Use recommendation**
- TNS is a candidate source for public transient classifications and associated spectrum metadata.
- Only public records may be considered.
- Store classification report identifiers, reporting group, report date, classification type, spectrum availability and revision history.
- Do not treat every TNS type string as a final spectroscopic label.
- Confirm terms for automated bulk retrieval and commercial reuse before implementation.

**Preliminary status:** SUPPORTING SOURCE — rights, rate limits and evidence semantics require review.

### 4.6 MILLIQUAS v8 — strong candidate for QSO/AGN labels

**Primary records**
- Catalogue page: https://www.quasars.org/milliquas.htm
- ReadMe: https://www.quasars.org/Milliquas-ReadMe.txt
- Paper: Flesch (2023), Open Journal of Astrophysics 6, 49. https://doi.org/10.21105/astro.2308.01505

**Published properties**
- Final v8 edition includes 907,144 type-I QSOs and AGN, plus 66,026 QSO candidates selected through radio/X-ray associations, for a total of 1,021,800 entries including blazars and type-II objects.
- The ReadMe states that QSO/AGN classes Q, A, K and N require spectroscopic/grism redshifts. The catalogue requires two spectral lines, or one line that refines a compatible photometric redshift.
- It provides J2000 coordinates, original names, class codes, redshift, and citations. It states that rows are deduplicated across source catalogues.

**Caveats and use recommendation**
- Use only the spectroscopically supported QSO/AGN subsets for high-evidence labels. Exclude the 66,026 radio/X-ray QSO candidates from independent evaluation.
- Preserve the exact catalogue code: Q (type-I broad-line QSO), A (type-I Seyfert/host-dominated AGN), K (type-II QSO), N (type-II AGN). Do not collapse K/N into Q/A without a taxonomy decision.
- The catalogue's class B is BL Lac, while FSRQs are typed as QSOs. This means MILLIQUAS alone does not provide a clean, complete Blazar class.
- Position epochs and astrometric provenance vary. Use source-level astrometry and cited source records when cross-matching.
- Public download is available, but a clear commercial redistribution/model-training licence was not established in the inspected source. Obtain written terms.

**Preliminary status:** HIGH-VALUE QSO/AGN CANDIDATE — source-level spectrum and licence checks required.

### 4.7 Roma-BZCAT, fifth edition — focused blazar candidate

**Primary records**
- NASA HEASARC description: https://heasarc.gsfc.nasa.gov/W3Browse/all/romabzcat.html
- NASA Open Data record: https://data.nasa.gov/dataset/roma-bzcat-multi-frequency-catalog-of-blazars
- CDS source catalogue: https://cdsarc.cds.unistra.fr/ftp/cats/VII/274/

**Published properties**
- Fifth edition contains 3,561 blazar sources with coordinates and multi-frequency data.
- The source describes 1,151 BZB, 1,909 BZQ, 274 BZG and 227 BZU entries.
- The catalogue reports that complete spectroscopic information was available to the authors for all except BL Lac candidates; 92 BZB entries are identified as candidates without an optical spectrum.

**Caveats and use recommendation**
- Preserve BZB/BZQ/BZG/BZU subtypes and the candidate flag.
- For a strict Tier A evaluation set, exclude the 92 BZB candidates without spectra unless independent evidence is obtained.
- This is a radio-selected catalogue. It does not represent all possible blazars or all ZTF sources.
- Public access through HEASARC does not by itself establish the original catalogue's commercial redistribution terms. Confirm rights before product use.

**Preliminary status:** HIGH-VALUE BLAZAR CANDIDATE — spectrum and licence checks required.

### 4.8 Ritter & Kolb Cataclysmic Binaries — focused CV/Nova candidate

**Primary record**
- HEASARC RITTERCV: https://heasarc.gsfc.nasa.gov/W3Browse/star-catalog/rittercv.html

**Published properties**
- The inspected release is the seventh edition, release 7.21, based on literature through 1 January 2014 and last updated by HEASARC in April 2014.
- The complete catalogue describes 1,166 cataclysmic binaries, 105 low-mass X-ray binaries and 500 related objects. The RITTERCV table contains the CV subset.
- The table includes J2000 coordinates, positional accuracy, object-type codes, uncertainty flags, orbital periods and other physical properties.
- Its type vocabulary includes CV, dwarf novae, nova-like variables and classical/recurrent novae.

**Caveats and use recommendation**
- Use only the CV table and retain all type and uncertainty flags. Do not mix low-mass X-ray binaries or related binaries into CV/Nova.
- Exclude or separately tier rows marked with uncertain type flags.
- The catalogue is old and may not reflect later classifications or revised coordinates. Reconcile aliases and literature updates before use.
- Use as a curated seed list, not as a complete CV population. Confirm source rights and commercial reuse terms.

**Preliminary status:** CANDIDATE — useful class definitions and coordinates; age and source-level updates require review.

### 4.9 Spitzer c2d — regional YSO candidate source

**Primary records**
- IRSA overview: https://irsa.ipac.caltech.edu/data/SPITZER/C2D/overview.html
- Catalogue definitions: https://irsa.ipac.caltech.edu/data/SPITZER/C2D/gator/cloud_star_core.html

**Published properties**
- c2d provides FULL, high-reliability (HREL) and YSO-candidate (YSOc) catalogues for five nearby molecular clouds: Chamaeleon II, Lupus, Ophiuchus, Perseus and Serpens, plus off-cloud, core and star catalogues.
- The merged catalogue includes source name, J2000 coordinates, positional uncertainties, position-quality flags, object type, infrared spectral index and photometric/quality information.
- IRSA documents public access and requests appropriate citations.

**Caveats and use recommendation**
- Use HREL and YSOc as distinct evidence categories. Do not merge candidates and high-reliability sources into one undifferentiated YSO label.
- The sky coverage is limited to five molecular-cloud regions. It cannot represent the all-sky YSO population.
- The source classification is based on infrared data and catalogue criteria, not necessarily spectroscopy for every row.
- IRSA states that most hosted public data have no usage restrictions; follow its acknowledgement and citation requirements.

**Preliminary status:** USEFUL REGIONAL YSO CANDIDATE — appropriate for a bounded YSO cohort, not all-sky completeness.

### 4.10 AAVSO International Variable Star Index (VSX) — broad variable-star index

**Primary records**
- AAVSO VSX: https://www.aavso.org/vsx/
- AAVSO search and download information: https://aavso.org/search-and-download-data/
- NASA HEASARC summary: https://data.nasa.gov/dataset/aavso-international-variable-star-index

**Published properties**
- AAVSO reports more than 10.2 million variable-star entries.
- VSX contains known or suspected Galactic variable stars. It began with GCVS and NSV and incorporates many catalogues, literature discoveries and later updates.
- The NASA HEASARC description says positions, types and periods are updated and duplicates are removed. The database is continually maintained.

**Caveats and use recommendation**
- VSX is a discovery and label-index resource, not a uniform ground-truth catalogue. Known and suspected entries must be separated.
- Retain the original reference, variability type, confirmation/suspected status, period and update date.
- Use only source-level entries with traceable literature evidence for supervised labels. Do not infer confidence from the total catalogue size.
- NASA metadata lists an unspecified licence category; the underlying AAVSO/CDS terms need clarification before commercial reuse.

**Preliminary status:** HIGH-COVERAGE LABEL INDEX — row-level provenance and licence review required.

---

## 5. Source evidence tiers

Use a source-specific evidence tier for each label. Do not assign one tier to an entire catalogue when its constituent rows have different provenance.

| Tier | Evidence | Permitted role |
|---|---|---|
| A | Public, reviewed spectroscopic classification with traceable spectrum/report | Primary reference for eligible transient classes and independent evaluation |
| B | Published expert-curated or visually reviewed catalogue classification with source-level provenance | Training reference; independent evaluation only after case-level evidence review |
| C | Catalogue/model-derived class with a score, probability threshold or statistical selection | Weak-label training or exploratory analysis only; not independent ground truth |
| D | Candidate/control label inferred from absence of variability or from a selection procedure | Control population only; never claim confirmed physical class without supporting evidence |
| U | Unknown, conflicting, ambiguous or insufficiently documented evidence | Exclude from supervised target labels; preserve for audit |

LEAVES must be decomposed by original source and evidence type. Its ASAS-SN, Gaia and ZTF-derived rows must not automatically receive the same tier.

---

## 6. Cross-match and data-integrity requirements

No catalogue ID from one survey or data release may be assumed to equal a ZTF DR24 OID.

Before accepting any external label, the match process must:
1. Preserve the external source ID and original coordinates.
2. Record coordinate reference frame, epoch and proper-motion fields where available.
3. Propagate positions to a common epoch when the source has significant proper motion.
4. Record the match radius, angular separation and all plausible alternatives.
5. Preserve one-to-many and ambiguous matches; do not silently select the nearest candidate.
6. Verify ZTF DR24 object identity and HATS OID semantics against the current data contract.
7. Group all bands, duplicate survey entries and aliases belonging to one physical object before splitting.
8. Keep conflicting labels and their sources; do not overwrite disagreement.
9. Record source release, retrieval date, query, schema, licence, hashes and transformation history.
10. Pin the resulting cohort and publish a machine-readable manifest before model training.

A label match must be classified as `PASS`, `FAIL`, `UNKNOWN` or `AMBIGUOUS`. Unknown and ambiguous matches are not training labels.

---

## 7. Recommended Park cohort design

A single flat merge of all source catalogues is not recommended.

Use a staged, hierarchical cohort:

### Cohort V — periodic and persistent variables
- LEAVES and ASAS-SN are candidate sources.
- Initial direct class overlap: E, RRL, CEP, LPV and DSCT.
- ROT-to-Periodic-Other requires a formal ontology decision.
- Non-variable/control records require their own evidence policy.

### Cohort T — transient classes
- BTS and public TNS classifications are candidate sources.
- Prioritize public, spectroscopically supported SN Ia, SN Ibc, SN II and SLSN records.
- Preserve subtype uncertainty and do not infer a subtype from a broad or incomplete report.

### Cohort X — remaining classes
- QSO/AGN: MILLIQUAS is the leading candidate. Use spectroscopically supported classes only; exclude radio/X-ray QSO candidates from independent evaluation.
- Blazar: Roma-BZCAT is the leading focused candidate. Keep BZB/BZQ/BZG/BZU subtypes and exclude no-spectrum candidates from the strict reference set.
- CV/Nova: Ritter & Kolb is a focused seed catalogue; preserve subtype and uncertainty flags. Public TNS/BTS novae can supplement transient evidence but do not represent the full CV population.
- YSO: Spitzer c2d HREL and YSOc catalogues are regional candidates for five nearby molecular clouds. Keep HREL and candidate labels separate.
- Periodic-Other: AAVSO VSX may supply source-level candidates after explicit ontology mapping. Do not map all unassigned VSX types automatically.
- All of these remain candidates. Rights, row-level evidence and DR24 match yield must be verified before use.

### Cohort assembly and evaluation
- Do not change the frozen v0.2.0 class order or model.
- Treat any new training dataset and model as a separately versioned experimental artefact.
- The separate 100,000-light-curve target from the technical dossier is deferred until after Preview 6; it is not a worksheet acceptance gate.
- Count unique physical objects and light-curve records separately. A multi-band source may contribute more than one light curve but remains one physical object.
- Build object-disjoint train, calibration, validation and test partitions. No object, alias, filter curve or duplicate observation may cross partitions.
- Use time-aware evaluation where the scientific question requires future observations.
- Reserve genuinely independent, high-evidence labels for evaluation. Do not evaluate against labels that trained the model.
- Report per-class counts, class imbalance, label tier, survey origin, magnitude/cadence coverage, match yield and exclusion reasons.
- Train the Park model using the specified XGBoost or LightGBM workflow. LEAVES' published Random Forest model and reported metrics are not a substitute for project evaluation.

---

## 8. Licensing and commercial-use review

| Source | Public access evidence | Licence/use finding | Current decision |
|---|---|---|---|
| ZTF DR24 via IRSA | Public HATS products | IRSA states most hosted public data have no usage restrictions; cite and acknowledge the archive | Existing approved source |
| LEAVES DR1 | Public download page | NADC displays CC BY 4.0; underlying Gaia-derived content creates a licence-scope question | Written clarification required |
| ASAS-SN / VizieR II/366 | Public catalogue access | Accessible record did not establish a clear commercial-use licence | Obtain provider/CDS clarification |
| Gaia DR3 variability | Public archive/table access | CC BY-NC 3.0 IGO | Do not use commercially without authorization |
| BTS / TNS | Public sample and public classifications | Bulk reuse and commercial terms were not conclusively established in this review | Obtain written terms before ingestion |
| MILLIQUAS | Public download and HEASARC/CDS mirrors | Original catalogue commercial-reuse terms not established | Obtain author/provider terms |
| Roma-BZCAT | Public HEASARC/NASA record | Original catalogue commercial-reuse terms not established | Obtain author/provider terms |
| Ritter & Kolb / HEASARC | Public HEASARC table | Source-catalogue reuse terms not independently verified | Confirm original catalogue terms |
| Spitzer c2d / IRSA | Public IRSA catalogues | IRSA public data generally have no usage restrictions; acknowledgement/citation required | Candidate subject to citation and data-product checks |
| AAVSO VSX | Public index/search | NASA metadata lists an unspecified licence category; underlying AAVSO/CDS terms unresolved | Obtain provider terms |

This table is a research finding, not legal advice. Public accessibility must not be treated as permission to redistribute, train commercial models, or include source data in a shipped installer.

---

## 9. Research decisions

| ID | Decision | Status |
|---|---|---|
| RS-01 | Use a multi-source, evidence-tiered label registry rather than one merged catalogue | Recommended |
| RS-02 | Advance LEAVES to metadata, identity and licence review for variable classes | Recommended |
| RS-03 | Evaluate BTS/TNS as a transient-only source under the research exception | Recommended; not approved for ingestion |
| RS-04 | Evaluate ASAS-SN as a source-level variable-star label index | Recommended |
| RS-05 | Do not treat Gaia `best_class_score` as a probability or independent truth | Required |
| RS-06 | Do not use Gaia DR3 commercially without permission | Required |
| RS-07 | Do not count light-curve entries as unique objects | Required |
| RS-08 | Do not use LEAVES published random split metrics as independent project validation | Required |
| RS-09 | Preserve v0.2.0 and all frozen benchmark/model artifacts | Required |
| RS-10 | No source is admitted to the production registry or Park cohort by this review | Required |

---

## 10. Next actions and approval gates

### Research-only actions that may proceed
1. Inspect the LEAVES label-file schema only after a bounded metadata-download authorization or written schema response from the authors.
2. Ask NADC/authors to clarify the CC BY 4.0 scope for Gaia-derived records and commercial model training.
3. Ask CDS/ASAS-SN to clarify commercial reuse terms for catalogue records and derived labels.
4. Confirm BTS/TNS bulk retrieval and commercial-use terms.
5. Complete a source-to-taxonomy mapping for QSO, AGN, Blazar, CV/Nova and YSO using literature-backed catalogues.

### Actions requiring separate Founder approval
- Downloading source datasets or bulk catalogues.
- Running a cross-match against DR24 at scale.
- Adding a new source adapter or source registry entry.
- Creating or storing a new labelled cohort.
- Training, calibrating or evaluating a model on newly admitted data.
- Changing the Park scope freeze or scientific acceptance criteria.

### Completion criteria for this research phase
- Source schema and identifiers are verified.
- Label evidence is traceable at row level.
- Licence terms are documented for commercial use.
- Class mappings are approved and scientifically justified.
- Expected unique-object yield after DR24 matching is measured.
- A reproducible acquisition and matching plan is ready for approval.

Until these conditions are met, the labelled-cohort gate remains **BLOCKED**. No scientific validation or Preview 6 release readiness is claimed.

---

## 11. References

1. Fei, Y. et al. (2024), *LEAVES: An Expandable Light-curve Data Set for Automatic Classification of Variable Stars*, ApJS 275, 10. https://doi.org/10.3847/1538-4365/ad785b
2. National Astronomical Data Center, LEAVES DR1. https://nadc.china-vo.org/res/r100962/
3. Jayasinghe et al. (2018–2021), ASAS-SN Catalog of Variable Stars, VizieR II/366. https://cdsarc.cds.unistra.fr/viz-bin/cat/II/366
4. Gaia DR3 Documentation, General Classification. https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu7var/sec_cu7var_cls/
5. Gaia DR3 Documentation, Classification Processing Steps. https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu7var/sec_cu7var_cls/ssec_cu7var_cls_processing.html
6. ZTF Bright Transient Survey. https://sites.astro.caltech.edu/ztf/bts/bts.php
7. BTS Sample Explorer Documentation. https://sites.astro.caltech.edu/ztf/bts/explorer_info.html
8. Perley, D. A. et al. (2020), *The Zwicky Transient Facility Bright Transient Survey. II. A Public Statistical Sample for Exploring Supernova Demographics*, ApJ 904, 35. https://doi.org/10.3847/1538-4357/abbd98
9. Transient Name Server API guide. https://www.wis-tns.org/node/20752
10. Transient Name Server FAQ. https://www.wis-tns.org/content/faq
11. IRSA Terms of Use. https://irsa.ipac.caltech.edu/data_use_terms.html
12. IRSA ZTF DR24 HATS tutorial. https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/
13. Flesch (2023), MILLIQUAS v8. https://www.quasars.org/milliquas.htm
14. MILLIQUAS v8 ReadMe. https://www.quasars.org/Milliquas-ReadMe.txt
15. Roma-BZCAT fifth edition, NASA HEASARC. https://heasarc.gsfc.nasa.gov/W3Browse/all/romabzcat.html
16. Ritter & Kolb Cataclysmic Binaries, HEASARC RITTERCV. https://heasarc.gsfc.nasa.gov/W3Browse/star-catalog/rittercv.html
17. Spitzer c2d catalogue definitions, IRSA. https://irsa.ipac.caltech.edu/data/SPITZER/C2D/gator/cloud_star_core.html
18. AAVSO International Variable Star Index. https://www.aavso.org/vsx/

---

## 12. LEAVES label-file acquisition and double-check audit (2026-11-29)

**Authorization:** Founder approval permits inspection of the supplied 32.92 MB labels CSV and a bounded DR24 cross-match. Full light-curve archive downloads, Git data ingestion, model training, calibration and baseline changes remain outside scope.

### 12.1 Acquisition and integrity
- The user supplied `LEAVES_labels_10classes.csv` in the project conversation.
- File size: 34,523,288 bytes.
- SHA-256: `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`.
- CSV parsed as UTF-8-compatible text with exact columns `ID`, `Class`, `Band`.
- Independent recomputation found 1,112,515 rows, 1,100,564 unique IDs, zero nulls, zero empty cells and zero exact duplicate rows.
- 11,951 IDs occur twice; every such ID has one `g` row and one `v` row.
- 1,088,613 IDs occur once.
- These figures were recomputed from the original CSV bytes. The original file was not modified.

### 12.2 Label ontology discrepancy
The filename contains `10classes`, and the `Class` column contains 13 distinct strings:
`CEP, DSCT, EA, EB, EW, LPV, M, Non-var, ROT, RR, RRAB, RRC, SR`.

This is not a 13-leaf-class taxonomy. The published paper describes 10 leaf classes (nine variable subclasses plus Nonvar) within a hierarchical taxonomy. In this supplied CSV, `EB`, `LPV` and `RR` occur only for `GaiaID...` records and represent Gaia-derived parent/superclass labels. The other ten values are the leaf-level labels. Preserve this parent/child distinction. Do not expand parent labels into specific children without source-level evidence.

Row counts:
- CEP 2,455; DSCT 18,600; EA 77,356; EB 6,785; EW 336,875.
- LPV 5,095; M 19,168; Non-var 134,592; ROT 119,112.
- RR 840; RRAB 41,823; RRC 18,703; SR 331,111.

Band rows: `g` 693,748; `v` 418,767.

**Decision:** the apparent filename-versus-13-string discrepancy is reconciled at the published hierarchy level: 10 leaf classes plus three Gaia parent labels. Do not flatten these 13 strings into one model taxonomy. Keep parent labels as parent-level/weak labels unless the source-generation method supports a more specific child label. The 81 cross-band leaf-label conflicts remain unresolved and require source-level review.

### 12.3 Identifier namespaces
Unique ID counts:
- `ZTFJ...`: 477,947.
- `ASASSN-V...`: 475,303.
- `AP...`: 134,592.
- `GaiaID...`: 12,722.

These are namespace counts in the CSV, not proof of DR24 identity. All 134,592 `AP...` IDs carry `Non-var` labels in this file. The 100-object sample was generated by sorting the unique ZTFJ IDs, applying pandas `sample(n=100, random_state=20261129)`, and sorting the selected IDs. Sampling the original unsorted CSV order produces a different set; the sorted-list method reproduces the supplied sample exactly.

### 12.4 Cross-band label conflicts
- 81 unique IDs have more than one class across their two band rows.
- All 81 have one `g` and one `v` row, and all 81 are in the `ASASSN-V...` namespace. None are `ZTFJ...`, `GaiaID...` or `AP...`.
- Unordered pair counts: EW/RRC 45; M/SR 15; RRAB/RRC 8; EA/EW 6; CEP/ROT 4; DSCT/EW 2; EW/RRAB 1.
- Oriented `g → v` counts: RRC→EW 44; M→SR 8; SR→M 7; RRC→RRAB 5; EW→EA 4; ROT→CEP 4; RRAB→RRC 3; EA→EW 2; EW→DSCT 1; DSCT→EW 1; EW→RRC 1; RRAB→EW 1.
- The full conflict list is preserved in the local audit output. This localizes the conflict review to ASAS-SN namespace records and their band-specific label provenance. No automatic class resolution or row deletion was applied.

### 12.5 ZTFJ coordinate parsing
- All 477,947 unique ZTFJ IDs match the strict coordinate-name pattern `ZTFJHHMMSS.ss+/-DDMMSS.s`.
- All parsed successfully; no malformed IDs were found.
- RA range: 0.00054167–359.99770833 degrees.
- Dec range: -20.74788889–80.25772222 degrees.
- Recomputed coordinates for all 100 sample IDs agree with the exported RA/Dec values to better than 1e-10 degrees.
- These coordinates are encoded in the source identifiers. They are not independent astrometric measurements and do not include proper-motion propagation.

### 12.6 DR24 access path and matching semantics
IRSA's current documentation identifies public DR24 HATS collections:
- Objects Table: `s3://ipac-irsa-ztf/ztf/enhanced/dr24/objects/hats`.
- Lightcurves: `s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats`.

The official IRSA tutorial documents Objects Table columns `oid`, `ra`, `dec`, and the Lightcurves identifier `objectid`; it states that `objectid` and `oid` are the same ZTF object identifier. It also explicitly warns that ZTF objects are defined per filter, field and quadrant. One astrophysical source can therefore map to multiple DR24 OIDs, including multiple filters and boundary duplicates.

**Matching consequence:** a positional match does not establish a one-to-one physical-source-to-OID relationship. The match output must preserve every candidate OID, filter/field/quadrant context, separation and ambiguity. A nearest-only join is not acceptable.

### 12.7 Current execution status
- LEAVES CSV acquisition: COMPLETE.
- Local schema and integrity audit: COMPLETE; independently recomputed.
- ZTFJ coordinate parsing and sample verification: COMPLETE; independently recomputed.
- Conflicting labels: INVENTORIED; scientific resolution OPEN.
- 13-value class ontology versus filename's `10classes`: RECONCILED as 10 published leaf classes plus three Gaia-derived parent labels (`EB`, `LPV`, `RR`). The 81 cross-band label conflicts remain unresolved.
- DR24 cross-match: NOT EXECUTED. The current Python execution environment has no outbound network access. The earlier browser execution path was unavailable due to insufficient credits. Official documentation was reviewed, but no remote DR24 rows were queried.
- DR24 match, unmatched and multiple-match counts: NOT MEASURED.
- No DR24 OIDs or light curves were downloaded.
- Commercial licence clarification for LEAVES and Gaia-derived content: OPEN.

**Next safe action:** run the fixed 100-source match in an authorized environment with public S3 access, using the official IRSA HATS Objects Table. Preserve all candidate OIDs and angular separations. Select and document a match radius that accounts for the LEAVES identifier precision and DR24 per-filter/field/quadrant semantics before querying. Do not expand beyond 100 sources until multiplicity and ambiguity are understood.

**No project baseline, model, feature contract, taxonomy, production registry, Park acceptance criteria, application code or dependencies were changed. No source was admitted to the training or evaluation cohort.**
