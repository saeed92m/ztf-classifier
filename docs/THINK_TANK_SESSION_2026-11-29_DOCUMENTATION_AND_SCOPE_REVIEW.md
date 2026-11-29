# Think Tank Session — Documentation, Roadmap and Scope Review

**Session ID:** TT-2026-11-29-14  
**Date:** 2026-11-29  
**Review method:** 16 simulated specialist perspectives and a simulated independent Red Team pass  
**Status:** Advisory review; Founder retains final authority

> These are simulated role-based analyses. They are not votes, statements or endorsements from 16 independent human experts.

## 1. Inputs reviewed

- Current main commit at initial review: `18fa1a822b159463c0e551b337415dfd139009ba`; latest verified main after documentation merge: `8fe9c47c78b2eb8a2c19025ea012680f10f1af2d`.
- Park scope-freeze decision dated 2026-11-24 and Issue #158.
- Preview 6 candidate PR #329 and its exact-head CI, scientific-contract, CodeQL, Product Scope, Workbench and Windows build results.
- PR #332 workflow scope guard.
- PR #333 metadata-probe/labelled-cohort contract correction.
- PR #335 Phase 0 heterogeneous-computing design.
- Issues #253, #282, #293 and #305.
- Current Handbook, Unified Project Baseline, documentation index, Park traceability page and Session 13.
- Owner-supplied architecture addendum and think-tank charter.

## 2. Sixteen specialist perspectives

1. **Chief Scientist / PI:** A scientific claim must map to a pinned source, method, test and result. Engineering success cannot replace scientific evidence.
2. **ZTF Data Specialist:** Preserve native DR24 time, photometry, flags and object identifiers. Do not turn metadata rows into a labelled cohort.
3. **Variable/Transient Astrophysicist:** Keep different scientific domains and taxonomies separate. A candidate source is not an accepted benchmark.
4. **Statistical Time-Series Specialist:** Define missingness, uncertainty, time semantics and photometric transformations before model evaluation.
5. **Astroinformatics / Data Engineer:** Pin source revisions, hashes, queries, schemas and failed-record ledgers. Keep large acquisition bounded.
6. **Cross-Match Specialist:** A survey OID is not necessarily a physical source. Preserve ambiguity and unmatched cases.
7. **AI/ML Lead:** Keep the frozen baseline separate from any new DR24 model. New models require distinct lineage and evaluation.
8. **Scientific Validation Lead:** Use object/source-grouped splits, separate calibration data and independent evaluation. Skipped source-backed jobs are NOT RUN.
9. **Software Architect:** Preserve the application/scientific-core boundary. Keep the CPU reference path complete.
10. **Backend Engineer:** Desktop, API and batch must use the same real pipeline. No silent source fallback and no fabricated classifications.
11. **MLOps / DevSecOps:** Keep heavy acquisition opt-in, preserve exact-head checks, verify checksums and resolve distribution terms before publishing.
12. **QA / Reliability:** An installer build is not clean-machine acceptance. Test the complete user workflow on a clean Windows environment.
13. **Scientific UX/UI:** Show source, provenance, quality, uncertainty and unavailable states clearly. Do not display feature-only output as a classification.
14. **Product Manager:** Keep every active task tied to a Park acceptance gate. Do not dilute delivery with broad platform expansion.
15. **Technical Documentation Lead:** Maintain one current Handbook, Roadmap and Status Ledger. Mark old snapshots as historical and retain their provenance.
16. **Independent Red Team:** Challenge all claims against code, artifacts and exact-head test evidence. Do not accept skipped jobs, unlabelled metadata, mock data or an unpublished artifact as proof.

## 3. Consolidated decisions

| Decision | Disposition | Reason |
|---|---|---|
| Park Windows prototype | ACTIVE / P0 | Current Founder-approved delivery objective |
| Preview 6 publication | NO-GO | Scientific, product and distribution gates remain open |
| v0.2.0 baseline | PROTECTED | Preserve 150-object/15-class/42-feature contract |
| DR24 metadata probe | NOT A LABELLED COHORT | Only object metadata is retrieved |
| DR24 native feature path | EXPERIMENTAL | 56 slots; classification remains NOT_EVALUATED |
| ALeRCE labels | REFERENCE ONLY | Not independent astrophysical ground truth |
| Original v0.2 artifact | BLOCKED | Not recovered and independently authenticated |
| PR #332 | MERGED | Heavy source acquisition requires explicit authorization |
| PR #333 | MERGED | DR24 metadata-only rows cannot be treated as labelled benchmark data |
| PR #335 | DESIGN ONLY | Phase 0 documents accepted for planning; runtime implementation deferred |
| Cross-platform / GPU / NPU / native languages | DEFERRED | Outside active Park delivery unless separately approved |
| CIN runtime | DEFERRED | No active implementation during the scope freeze |
| Overall progress percentage | NOT REPORTED | No approved fixed weighted denominator |

## 4. Recommended execution order

1. Keep PR #329 Draft; complete exact-head checks for its evidence-only update.
2. Perform a bounded, read-only feasibility and rights review of the approved DR24/ALeRCE/Zubercal sources.
3. Resolve a defensible label source, source identity policy, ambiguity handling and cohort/split manifest. Do not use model agreement as ground truth.
4. Validate DR24 time, photometry, QC and feature transformations.
5. Recover/authenticate the frozen baseline artifact, or use a separately versioned new model only after the required owner decision.
6. Complete XGBoost/LightGBM comparison, held-out calibration, abstention, separate anomaly evaluation, SHAP and independent/temporal validation.
7. Integrate the accepted pipeline across desktop, API, batch, reports and exports.
8. Complete target-Windows acceptance and written Park evaluation/distribution terms.
9. Present the accepted build and record Park feedback.

## 5. Documentation actions

- Create Handbook v3.1 as the current operational handbook.
- Create a dated status and execution ledger.
- Align the roadmap with the active scope freeze and deferred architecture work.
- Correct README, installation, model card, data card and architecture boundaries.
- Add a documentation index.
- Preserve historical Notion pages and add dated source-of-truth notices rather than deleting old evidence.
- Keep PR #335 separate from the Park delivery documentation PR.

## 6. Red Team findings

- The current 150-row DR24 metadata sample cannot support supervised learning.
- The DR24 feature endpoint is not a classifier and must not show a model class.
- The current Windows artifact is temporary and is not a release.
- The exact-head scientific workflow skipped source-backed jobs.
- A green CI suite does not pass the scientific gate.
- The original model artifact and written distribution terms remain open blockers.
- The broad architecture target must not displace the Park delivery objective.

## 7. Session conclusion

The recommended strategy is to complete the Park delivery gates first and keep the long-term architecture documented but inactive. No baseline, dependency, backend, model, dataset or production data change is authorized by this session.

The Founder / Project Owner retains final authority over scope, budget, priorities, acceptance and release.


## 8. Additional source alignment — worksheet and CIN

The supplied AP-02-140503 worksheet specifies four phases over a six-month applicant planning estimate: infrastructure/data/features; XGBoost/LightGBM; uncertainty/anomaly/validation; and dashboard/documentation/commercialization preparation. This is a submitted planning estimate, not a Park approval or completion record.

The prior execution plan proposes 5–10 objects for an engineering smoke cohort and 30–50 for a product demonstration. These are not statistically sufficient by themselves for independent model validation. The separate 100,000-light-curve target is from the technical dossier, not the worksheet.

The uploaded Cosmic Intelligence Network specification defines a separate, human-in-the-loop subsystem. Its design principles are preserved for later work:
- ZTF Classifier remains independently useful without CIN.
- CIN owns task generation, human contributions, quality control, consensus, contributor calibration, expert review and versioned research datasets.
- Raw responses, validated responses, aggregated responses, expert-reviewed annotations and research-ready datasets remain distinct.
- Task families include light-curve assessment, image-artifact assessment, pairwise comparison, pattern recognition, novelty and similarity assessment.
- Gold-standard tasks, repeated independent assessments, blind presentation, contributor calibration and disagreement preservation are required.
- Human annotations must not directly overwrite the frozen v0.2 benchmark or retroactively change model predictions.

CIN remains a strategic, design-only extension. Runtime implementation is deferred while the Park scope freeze is active.


## 9. UI evidence follow-up

The prior screenshot audit is retained as a regression source, not as proof that each observation still exists in the latest candidate. Before Park acceptance, re-test workspace creation/opening, distinct retrieval errors, disabled exports before successful acquisition, provenance on success/failure, quick-guide completeness, settings/diagnostics and uninstall data-retention behavior.


## 10. Visual-reference integrity

The supplied Software.jpeg shows a v1.1.0 label, DEMO queue rows and live-looking inference/health indicators. It is useful as a UI reference, but it does not prove that the current repository build has those capabilities or that the displayed metrics/objects are live. Re-test that the installed version is displayed correctly, DEMO data is visibly synthetic, inference is not RUNNING without an object/run, and health/recent-operation indicators are backed by real probes and logs.


## 11. Execution result — 2026-11-29

- PR #332 merged: `37431d5316e1b8ecc74449da978117f2ee85eab3`.
- PR #333 merged: `da980fa7947d2d9d761cc21ae3111c295931aecd`; 805 tests passed, 14 skipped, 9 warnings. Source-backed scientific jobs were skipped.
- PR #335 merged: `833ea6cafdedb30b092cbc26dfa0d3eb7f97ccd4`; design only, no runtime implementation.
- PR #336 head `bf4f682d313c9a0dc9a3ba80818a29e71be72b13`: all eight CI jobs passed, 799 tests passed, 14 skipped, 9 warnings; CodeQL and Product Scope Audit passed; source-backed scientific jobs were skipped. Automated review approved. A final status-ledger synchronization is pending exact-head checks.
- PR #329 remains Draft. No scientific PASS, Preview 6 release or Park acceptance is claimed.

The 100,000-light-curve target is not literal worksheet wording, but Issue #158 explicitly lists it as a Park acceptance output. It remains active and blocked.


## 12. Current execution review — 2026-11-29

### Verified code-head result

PR #329 code head `10aec8f79aa18855f03f8f6bbcb7738259456d6e` passed:
- CI: 8/8 jobs; 822 passed, 14 skipped, 9 warnings.
- CodeQL, Product Scope Audit and DR24 Batch Workbench UI Contract.
- Hosted Windows installer build, frozen-app self-test, WebView2 GUI smoke, silent install, installed-app self-test, launch, uninstall and user-data preservation.

The live DR24 HATS smoke and publication job were skipped. Scientific Validation passed contract checks, but source-provenance, DR24/ALeRCE and historical-reference jobs were skipped. No scientific PASS is established.

The latest PR #329 head `57f773f537c10863b7b8bbd6abfc480cb13f23b9` adds documentation/evidence corrections only. Fresh exact-head checks are required.

### Source feasibility conclusion

- DR24 Objects Table sample: metadata only; no labels.
- ALeRCE live reference: at most 150 objects; reference-system predictions, not independent astrophysical ground truth.
- Zubercal DR20: supplementary photometry; the current adapter retains multiple PS1 candidates and does not select a counterpart.
- The approved sources do not yet provide a defensible labelled DR24 cohort at the active technical-plan scale.
- StarEmbed and BTS are outside the active scope freeze. No acquisition or implementation is authorized.
- The original frozen `baseline_v0.2` artifact remains unavailable in accessible repository evidence.

### Decision

Keep Preview 6 publication NO-GO. Do not train on pseudo-labels, do not claim model inference from the feature-only path, and do not weaken source, identity, calibration, anomaly or evaluation gates. The 100,000-labelled-light-curve target remains active under the technical-plan scope freeze, although it is not a literal numeric statement in the worksheet.


## 13. Independent research review — 2026-11-29

### 13.1 Review method and authority

This addendum combines the 16 specialist perspectives in Section 2, a separate Red Team review, the current GitHub repository and workflow evidence, the supplied project documents and the Park scope-freeze policy, plus primary ZTF/IRSA, NADC, Gaia/ESA and peer-reviewed research sources.

This is a role-based technical review, not a vote by 16 independent human experts. The Founder retains authority over scope, budget, scientific acceptance and release.

The controlling delivery scope remains the Park Windows prototype. This review does not authorize CPVS workflow execution, large archive acquisition, model training, baseline changes, CIN runtime work, platform expansion, merge or release.

### 13.2 Repository and product state

At the time of this review:
- Main is 8fe9c47c78b2eb8a2c19025ea012680f10f1af2d.
- PR #329 is the Preview 6 Draft candidate. Its latest recorded code-head engineering and hosted Windows checks passed, but source-backed scientific jobs and publication were skipped.
- PR #337 is the documentation/status synchronization Draft. Its branch now contains the G1–G16 Handbook correction and this independent research addendum.
- PR #338 is the external label-source research Draft. Its latest head is 3e3d4812c462f757d082362db4a0f1cb175594bc. Automated review findings were closed. Scientific Validation passed, but two CI runs were still in progress or queued at the last status check.
- PRs #332, #333, #335 and #336 are merged.
- Preview 5 remains the latest published desktop pre-release. Preview 6 is not released.
- The frozen v0.2.0 scientific baseline remains protected.

A documentation consistency defect was found in PR #337: its introduction and roadmap use G1–G16, but the Handbook gate table still used G1–G11. This addendum corrects the Handbook table to match the binding scope-freeze policy. The Status Ledger already uses G1–G16. The policy defines 16 gates; G16 is Park presentation and recorded handoff. The worksheet has 15 separate claim rows (WKS-01–WKS-15).

No whole-project completion percentage is reported. The project has no approved weighted denominator.

### 13.3 ZTF DR24 and HATS data semantics

Primary source: https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/

Verified source facts:
- DR24 HATS provides a Lightcurves catalog and an Objects Table.
- The Lightcurves catalog stores a nested time series with timestamps, magnitudes, uncertainties and quality flags.
- The Objects Table stores per-object summary statistics.
- The light-curve identifier is objectid; the Objects Table identifier is oid. IRSA documents these as the same ZTF object identifier and uses them for table joins.
- ZTF object IDs are defined per filter, field and quadrant. One physical astrophysical source can therefore map to multiple OIDs.
- The Objects Table can contain sources absent from, or sparsely represented in, the Lightcurves catalog because the source lists use deeper co-added reference images.

Engineering and scientific consequences:
1. Preserve the native OID and its filter, field and quadrant context.
2. Keep the physical-source identity as a separate entity.
3. Preserve all candidate associations, angular separations, ambiguity and unmatched states.
4. Do not select the nearest OID automatically.
5. Do not treat Objects Table metadata as a light curve or a label.
6. Do not treat a metadata-only probe as a model-ready cohort.
7. Pin time units, time scale, photometric system, error semantics and quality-flag policy before feature extraction.

A 1-arcsecond cone is a useful diagnostic starting point in the IRSA tutorial. It is not a universal identity rule. A production association method must test local source density, positional uncertainty, epoch propagation and nearby alternatives. Where proper motion data are used, propagate positions to the relevant observation epoch and record the astrometric source and epoch.

The current 100-object LEAVES-to-DR24 cross-match has NOT run. No match yield, OID count, unmatched rate or ambiguity rate is claimed.

### 13.3.1 Zubercal DR20 — bounded supplementary calibration source

Primary sources:
- Zubercal overview, Version 1.2.1 (February 2025): https://irsa.ipac.caltech.edu/data/ZTF/zubercal/overview.pdf
- ZTF DR20 release page: https://www.ztf.caltech.edu/ztf-public-releases.html
- Active VO resource record: https://vao.stsci.edu/directory/getRecord.aspx?id=ivo%3A%2F%2Fdata.lsdb%2Fuw%2Fzubercal_dr20

Zubercal is a recalibrated ZTF PSF-photometry product, not an astrophysical label catalogue. Its DR20 data include ZTF detections that have a PS1 counterpart within 1.2 arcseconds and colour information. It is calibrated to the PS1 photometric system. The DR20 product is based on ZTF observations through the DR20 release period, which is older than DR24.

The overview reports that Zubercal reduces many spatial, colour, temporal and transparency-related systematics. For bright sources, it reports about 1% residuals relative to PS1; for 14–19 mag sources, median systematic differences are reported below 0.005 mag in the cited test. These are product-study results, not a guarantee for every source or field.

The product has important coverage and interpretation limits:
- Sources without a suitable PS1 match or without PS1 colour information are absent. Many transients may therefore be missing.
- Zubercal combines detections from multiple ZTF fields/quadrants into one calibrated light curve per PS1 source and ZTF filter. Its objectid is a PS1 ID, not a DR24 OID.
- Its data model uses MJD in TDB. Do not compare it directly with DR24 HMJD without a documented time-scale conversion.
- The magerr column is stored as the uncertainty multiplied by 10,000 in an unsigned 16-bit integer. Convert it back to magnitudes before analysis.
- The product has its own bitwise flag and Infobits fields. The overview documents flag bits 1, 2, 4, 8, 16 and 32. Preserve the raw integer and decode each bit; do not collapse them into a generic Boolean.
- The Parquet data do not include the full DR24 catflags field. Join or query the relevant IRSA pipeline data when that quality information is required.
- The overview reports that roughly 0.1% of the Zubercal r-band Parquet files were corrupted during processing.
- The overview warns that the service may be discontinued. A current VO registry record describes the resource as active, but the service must still be treated as an external dependency with a fallback plan.
- Zubercal photometric uncertainties are improved in many cases, but the overview states that fallback uncertainty values may be adopted when individual fits are unreliable. They are not guaranteed to be accurate for every observation.

Engineering decision:
1. Use Zubercal only as the bounded supplementary calibration source required by the Park plan.
2. Do not use it as a label source, independent ground truth or replacement for DR24.
3. Preserve PS1 ID, ZTF detection coordinates, ZTF field, readout channel, filter, time scale, raw flags and all candidate cross-match associations.
4. Record the 1.2-arcsecond PS1 association as the product's upstream matching rule; do not reuse it as a universal LEAVES-to-ZTF or Gaia-to-ZTF match radius.
5. Query only the approved bounded sample. Do not download the approximately 10 TB bulk product.
6. Compare DR24 and Zubercal only over their common temporal and source-coverage domain. Report missing PS1 matches as a selection limitation, not as evidence that the astrophysical source is absent.
7. Do not mix Zubercal and DR24 photometry in one feature vector until a versioned cross-survey transformation, uncertainty contract and regression suite pass.

The adapter is already implemented and merged via [PR #277](https://github.com/saeed92m/ztf-classifier/pull/277) on 2026-11-11; it is not a future implementation task. Its bounded live parity run [43110915120](https://github.com/saeed92m/ztf-classifier/actions/runs/43110915120) passed. The one-object probe returned 123 raw g/r rows for ZTF OID 264114400013085 and two PS1 IDs (82251425938786635 and 82251425941826616). Both candidates were retained as AMBIGUOUS_MULTIPLE_PS1_IDS, with crossmatch_decision=NOT_SELECTED. This is verified one-object live evidence, not the fixed 100-object DR24 cross-match, not photometric parity, and not a model-input validation.

The Zubercal query is not a solution to the 100,000 labelled-light-curve requirement. It improves photometric calibration for a restricted PS1-matched subset; it does not supply the required 15-class labels.


### 13.3.2 Current repository adapter audit

A read-only audit of the current main branch confirms that the project already has bounded DR24 and Zubercal data adapters. This is implementation evidence, not proof of scientific validation.

DR24 adapter: src/ztf_classifier/io/dr24_lightcurve.py
- Queries the DR24 Lightcurves HATS catalog by indexed objectid, not by sky position.
- Accepts at most 10 OIDs per request.
- Preserves native HMJD, mag, magerr, clrcoeff and catflags without conversion or filtering.
- Preserves filterid, fieldid, rcid, object coordinates and epoch counts.
- Checks requested/returned OIDs, duplicate OID rows, schema columns and nested epoch-count consistency.
- Records schema and payload hashes, missing OIDs and source interpretation.
- Explicitly performs no physical-source grouping across OIDs.

Zubercal adapter: src/ztf_classifier/io/zubercal_dr20.py
- Uses LSDB ConeSearch against the public Zubercal HATS catalog.
- Limits the cone radius to 1.2 arcseconds and returned rows to 5,000.
- Preserves raw Zubercal rows, candidate PS1 IDs, row-level separations, candidate row counts and bands.
- Returns NO_PS1_MATCH, SINGLE_PS1_ID or AMBIGUOUS_MULTIPLE_PS1_IDS.
- Always sets crossmatch_decision=NOT_SELECTED. A single candidate is not an automatic identity decision.

Source-identity contracts: src/ztf_classifier/domain/source_identity.py and tests/test_source_identity_contracts.py
- The repository already implements typed contracts for SurveyObjectRef, CatalogEntryRef, AstrophysicalSourceRef, AssociationEvidence and SourceAssociation.
- The contracts represent confirmed, ambiguous, unmatched, rejected and deferred associations, and require evidence and provenance for final decisions.
- The module docstring and code explicitly state that these are data contracts only. They do not perform cross-matching, merge OIDs or infer physical-source identity.
- No operational candidate-generation/matching engine or persistent canonical identity registry is established by these contracts.

AOIC: docs/architecture/AOIC_IDENTITY_AND_CROSSMATCH_ARCHITECTURE_v0.1.md
- Status remains Proposed architecture decision.
- It defines the long-term architecture for canonical source identity, catalog aliases, detections, observations, events and append-only identity decisions.

DR24 QC: docs/scientific/DR24_RAW_QC_ASSESSMENT_v1.md
- Status remains DIAGNOSTIC_NOT_PRODUCTION_APPROVED.
- It preserves raw epochs and separates catalog-likely-usable from strict-clean states.
- It does not define the model-input selection policy.

Live-workflow audit:
- The DR24 payload probe is workflow_dispatch-only and accepts at most five explicit OIDs. It is not a 100-coordinate cross-match workflow.
- The DR24 API smoke and two-OID batch parity workflows are branch-specific.
- The Zubercal live parity workflow is also branch-specific and was used for the historical one-OID probe. It is not a general reusable 100-target dispatch workflow.
- No current workflow accepts the fixed 100-coordinate LEAVES sample and returns all candidate DR24 OIDs.

Required bounded research sequence:
1. Query the DR24 Objects Table/HATS catalog by the 100 supplied sky positions using an authorized network-enabled environment.
2. Preserve every candidate OID, filter, field, readout channel, object coordinate, separation, release observation counts, and ambiguity state. Do not choose the nearest OID.
3. Query returned OIDs through the existing DR24 adapter in batches of no more than 10. Preserve missing OIDs and raw light curves.
4. Where the Park plan requires supplementary calibration, query Zubercal per eligible DR24 candidate using the existing adapter. Preserve all PS1 candidates and do not select a counterpart.
5. Produce a hashed, reproducible match manifest and report 1-arcsecond and 2-arcsecond sensitivity. These radii are diagnostics, not universal identity rules.

This sequence is a bounded research execution plan. It does not authorize an AOIC implementation, automatic identity selection, photometric merging, feature generation, model inference or full-catalog acquisition.

### 13.4 LEAVES DR1: labels, taxonomy and source limitations

Primary sources:
- https://nadc.china-vo.org/res/r100962/?lang=en
- https://doi.org/10.3847/1538-4365/ad785b

The NADC record describes LEAVES DR1 as a compatible light-curve dataset assembled from ASAS-SN, Gaia DR3 and ZTF DR2. It reports 977,953 variable light curves and 134,592 non-variable light curves. Its nine variable subclasses are EA, EW, ROT, RRAB, RRC, CEP, SR, M and DSCT.

The supplied labels file audit recorded:
- 1,112,515 rows and 1,100,564 unique identifiers;
- 11,951 identifiers with both g and v rows;
- 13 distinct class strings;
- zero null cells and zero exact duplicate rows;
- 81 identifiers with conflicting leaf labels across g and v; all 81 use the ASASSN-V identifier namespace;
- all 477,947 ZTFJ identifiers parse under the documented coordinate-name pattern.

The 13 class strings must not be treated as 13 flat model classes. The reconciled interpretation is 10 leaf classes (nine variable classes plus Non-var) and three Gaia-derived parent labels (EB, LPV and RR). The parent labels must not be flattened into child labels without source-level evidence.

The 81 conflicts remain unresolved. Do not delete, overwrite or auto-resolve them. The next valid step is source-level provenance analysis for those 81 identifiers: retrieve the exact upstream catalogue rows, class assignment method, band definition, source identifier, publication/version and any class hierarchy mapping. Determine whether the conflict is caused by band-specific classification, cross-match ambiguity, source blending, catalogue revisions or another mechanism. These are hypotheses, not established causes.

The LEAVES g/v bands must not be assumed to be the ZTF g/r filters. Preserve each survey's native band definitions.

The fixed 100-object ZTFJ sample was generated and its coordinate parsing was independently reproduced. The DR24 cross-match itself remains NOT RUN.

### 13.5 LEAVES and Gaia licensing

The NADC LEAVES landing page displays a CC BY 4.0 licence for the dataset record. Gaia DR3 data are separately distributed through ESA's Space Science Archives under CC BY-NC 3.0 IGO terms. ESA's terms state that commercial use requires prior authorisation or a licence request.

Sources:
- NADC LEAVES record: https://nadc.china-vo.org/res/r100962/?lang=en
- ESA Space Science Archives terms: https://www.cosmos.esa.int/web/esdc/terms-and-conditions
- Gaia DR3 table metadata: https://gaia.aip.de/metadata/gaiadr3/gaia_source/

The public LEAVES record does not, by itself, resolve the rights chain for every embedded or derived Gaia component. Do not assume that the dataset-level CC BY 4.0 notice overrides the source-level ESA terms. Before commercial distribution, obtain written clarification from NADC/LEAVES authors and ESA on the exact derived data fields, permitted transformations, redistribution and commercial use. Keep the licence gate BLOCKED until that evidence is recorded.

### 13.6 CPVS discrepancy — archived evidence, not an active workstream

The CPVS issue is explicitly frozen by the binding Park scope decision. This section summarizes existing evidence only. No CPVS workflow was dispatched in this review.

Archived figures:
- Parent Table 2: 781,602 objects.
- Published Table 4 reference: 730,184 objects.
- Reconstructed two-band SNR candidates: 741,786 objects.
- Candidate-only residuals: 11,602.
- Published-only residuals: zero.

The archived full-parent scan reported that approximate, exact and inverse-error SNR formulas produced the same candidate set. The tested permissive flag policies did not change it. A strict flag == 0 rule removed published members and is not acceptable as a substitute.

The four-field diagnostic (gmag, rmag, Per-g, Per-r) gives an exact intersection with the 730,184 published IDs when applied to the reconstructed candidate set. It is not a sufficient parent-wide selector: 55 additional parent objects pass those four metadata fields but are not published members. This is an empirical discriminator, not proof of the publisher's intended rule.

The 11,602 residual partition in the archived audit was:
- 11,580 fail both the parent mean-magnitude pair and the per-band-period pair;
- 17 pass both mean magnitudes but fail the per-band-period pair;
- 5 pass the period pair but lack a positive g-band mean magnitude;
- zero pass all four fields.

The full-parent raw-data scan also found 55 four-field-complete controls that are not candidates because their raw two-band observations are incomplete. Missing raw rows must remain UNKNOWN until source identity, archive coverage and row provenance are reconciled. They must not be described as low-SNR failures without evidence.

The 100-object lineage run recorded under PR #295 sampled raw/Table 2 row-count mismatches. It was not the fixed 100-object sample of candidate-only residuals required by the original CPVS diagnostic plan. Its coordinate aliases are leads only; no SourceID remapping is justified by angular proximity alone.

A separate epoch-scale conflict remains in the archived work: the paper's phase equation defines t as MJD, the CDS ReadMe labels the raw time field MJD, while the Zenodo text description labels it HJD. The exact raw values and transformation must be verified before phase-fold or MGPR results can be accepted.

The paper's documented 730,184 selection rule mentions at least one 2.5-sigma g-band and 3-sigma r-band detection. It does not explicitly document the four-field metadata condition. The root cause is therefore NOT PROVEN. The next scientific reconstruction, when the Park freeze ends or a new written Founder decision authorizes it, must reproduce the original selection pipeline and reconcile raw flags, epochs, periods, Fourier fits, adjusted R-squared, aliases, archive row counts and source identifiers. Do not change the production selector or v0.2.0 baseline.

Archived project evidence: Issue #170, PRs #240, #285 and #295; Think Tank Session 08.
- https://github.com/saeed92m/ztf-classifier/issues/170
- https://github.com/saeed92m/ztf-classifier/pull/285
- https://github.com/saeed92m/ztf-classifier/pull/295
- https://doi.org/10.3847/1538-4357/ac69d4

### 13.7 Labels, models and evaluation

The ALeRCE classifier uses a hierarchical taxonomy with transient, stochastic and periodic superclasses and 15 subclasses. Its original training labels were assembled from external catalogues. The published classifier paper reports materially different performance at the top and lower levels of the hierarchy. ALeRCE output is therefore a reference-system result, not independent astrophysical ground truth.

Sources:
- https://arxiv.org/abs/2008.03311
- https://science.alerce.online/alerce-pipeline/

For any new Park model:
1. Keep the v0.2.0 benchmark and 42-feature contract unchanged.
2. Do not replace the missing or unauthenticated v0.2 production artifact with a lab-smoke artifact.
3. If the original artifact cannot be recovered, require a separate Founder decision for a new model identity.
4. Build a pinned labelled cohort with source and rights provenance.
5. Split by physical source, not light-curve row or OID. Keep all records from one physical source in one partition.
6. Add a temporal evaluation where the scientific claim concerns future observations.
7. Fit calibration only on a separate calibration partition.
8. Report per-class precision/recall, macro-F1, balanced accuracy and confusion matrices. Use PR-AUC for rare classes where appropriate.
9. Evaluate probability quality with proper scoring rules such as Brier score and log loss, plus classwise reliability diagrams and calibration error.
10. Measure abstention with risk–coverage and selective error.
11. Treat OOD detection, statistical outlier detection and astrophysical anomaly confirmation as separate outputs.
12. Keep independent evaluation sources separate from training labels. Do not use agreement between two ML systems as proof of truth.

The 100,000 labelled-light-curve target is an active technical-plan requirement in the Park scope freeze. The currently approved data paths do not yet provide a defensible labelled DR24 cohort at this scale. This is a blocking source and governance problem, not a reason to create pseudo-labels.

Research context:
- https://www.nature.com/articles/s42254-024-00743-y
- https://link.springer.com/article/10.1007/s10994-023-06336-7

### 13.8 Anomaly discovery and human review

The SNAD ZTF DR3 study provides a relevant operational precedent. Its pipeline combined feature extraction, multiple outlier algorithms and human expert review. Of 277 machine-selected outliers, 188 (68%) were judged bogus light curves, 66 were known sources and 23 were non-catalogued objects. This shows why an anomaly score is a prioritisation signal, not a discovery claim.

Source: https://academic.oup.com/mnras/article/502/4/5147/6129794

For ZTF Classifier:
- maintain a dedicated artifact/QC rejection path;
- keep OOD scores distinct from anomaly scores;
- preserve the model version, feature space and candidate selection threshold;
- require human or expert adjudication for scientific claims;
- record rejected, known, uncertain and potentially novel candidates separately;
- do not claim discovery without independent confirmation or follow-up evidence appropriate to the claim.

### 13.9 Product, architecture and governance

The immediate product is a Windows-installable Park prototype. The current build evidence supports engineering progress, but not the complete Park workflow.

Open blockers remain:
- no defensible labelled DR24 cohort;
- no completed physical-source association policy;
- unapproved DR24 time, photometry, QC and feature semantics for model inference;
- unauthenticated original v0.2 production artifact;
- unverified calibration, abstention, anomaly, SHAP and independent evaluation for the Park cohort;
- incomplete end-to-end equivalence across desktop, API, batch, reports and exports;
- clean-machine Windows acceptance and recorded Park handoff;
- written limited Park evaluation terms and third-party rights review.

The Python-first, CPU-complete architecture is the active reference. Phase 0 heterogeneous-computing documents are design-only. GPU/NPU, C++, Rust, Fortran, Qt/QML migration and broad platform packaging remain deferred. No new dependency or runtime backend is justified by this review.

The Cosmic Intelligence Network remains a proposed independent human-in-the-loop subsystem. Its separation, contribution provenance, disagreement preservation and quality-control principles are valuable. Runtime work remains frozen until the Park delivery is accepted or a new written Founder decision changes scope.

### 13.10 Red Team verdict

The Red Team rejects the following claims unless new evidence is produced:
- that a green CI run proves scientific validity;
- that a DR24 metadata row is a labelled training example;
- that an ALeRCE prediction is independent ground truth;
- that a nearest OID is necessarily the same physical source;
- that a 1-arcsecond match radius resolves all associations;
- that the 4-field CPVS diagnostic is the publisher's documented selection rule;
- that the 81 LEAVES conflicts are harmless or can be automatically resolved;
- that Gaia's ranking score is a calibrated probability;
- that an OOD score proves a scientific anomaly;
- that a hosted installer build proves clean-machine acceptance;
- that a candidate model artifact is the frozen v0.2 production artifact;
- that a public data page automatically grants commercial redistribution rights for every embedded source.

### 13.11 Prioritized action register

| Priority | Action | Current disposition | Evidence required to close |
|---|---|---|---|
| P0 | Keep Preview 6 Draft and preserve the release NO-GO | ACTIVE | All applicable G1–G16 evidence and explicit release approval |
| P0 | Resolve labelled cohort and source identity for Park | BLOCKED | Pinned source, rights, label provenance, multi-match audit and source-grouped split manifest |
| P0 | Authenticate original v0.2 artifact or request new model identity | BLOCKED | Artifact hash, schema compatibility and provenance, or written owner decision |
| P0 | Validate DR24 time, photometry, QC and feature semantics | BLOCKED | Versioned transformation contract, fixtures and regression tests |
| P1 | Complete clean-Windows user acceptance and workflow test | NOT COMPLETE | Signed test record on clean target Windows and complete UI workflow |
| P1 | Obtain written Park evaluation and third-party data terms | BLOCKED | Written permissions and source-specific licence review |
| P1 | Reconcile the 81 LEAVES cross-band conflicts | RESEARCH OPEN | Upstream source rows and label-generation provenance |
| P1 | Run the approved fixed 100-object LEAVES–DR24 cross-match | NOT RUN | Authorized network environment, full candidate OID output and match-yield report |
| DEFERRED | Resume CPVS 11,602 investigation | FROZEN BY SCOPE | Park freeze ends or a new written Founder decision |
| DEFERRED | Implement CIN runtime or heterogeneous compute | FROZEN BY SCOPE | Separate written scope approval after Park delivery |

### 13.12 Final think-tank conclusion

The strongest route is not to expand the product. It is to close the evidence chain for the Park prototype.

The highest-risk dependency is the labelled DR24 cohort and physical-source identity. Without those, feature extraction and model evaluation cannot support the claims in the Park plan. The original model artifact and distribution terms are separate blockers. Engineering CI and installer progress must be reported independently from scientific readiness.

No baseline, production selector, model, dataset, dependency, runtime backend, release or acceptance criterion is changed by this review. PRs remain unmerged. The CPVS and CIN workstreams remain frozen under the current Park scope decision.

