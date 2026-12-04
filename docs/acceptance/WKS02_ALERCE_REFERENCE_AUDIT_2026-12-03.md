# WKS-02 — ALeRCE frozen-reference audit

**Worksheet:** AP-02-140503  
**Source:** Zenodo record 4279623, version v1  
**Data cutoff:** 2020-06-09  
**Current disposition:** **AUDIT REVIEW REQUIRED — TRAINING APPROVAL NOT GRANTED**

## 1. Verified source and archive integrity

The publisher's frozen archive was acquired and checked in GitHub Actions run [46872971435](https://github.com/saeed92m/ztf-classifier/actions/runs/46872971435). The evidence artifact is [15597459896](https://github.com/saeed92m/ztf-classifier/actions/runs/46872971435).

| Property | Verified value |
|---|---|
| DOI | 10.5281/zenodo.4279623 |
| Publisher licence | CC BY 4.0 |
| Archive | `files_for_lc_classifier_SanchezSaez2020.tar.gz` |
| Archive size | 1,121,636,335 bytes |
| Expected and measured MD5 | `f0c8c47fb530613718a3cf0c4678a3e4` |
| SHA-256 | `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878` |
| Archive members | 3 of 3 expected CSV files |

The licence finding applies to this frozen archive. It does not automatically grant rights to live TAP data or other exports. Preserve attribution to the dataset authors and cite the associated paper.

## 2. Labelled-set audit

The labelled CSV contains 123,496 rows and 123,496 unique non-empty object IDs. The audit found no duplicate object-ID groups, conflicting labels, null object IDs or null labels.

| Label | Rows | Label | Rows | Label | Rows |
|---|---:|---|---:|---|---:|
| E | 37,901 | RRL | 32,482 | QSO | 26,168 |
| LPV | 14,076 | AGN | 4,667 | YSO | 1,740 |
| SNIa | 1,272 | Blazar | 1,267 | Periodic-Other | 1,256 |
| CV/Nova | 871 | DSCT | 732 | CEP | 618 |
| SNII | 328 | SNIbc | 94 | SLSN | 24 |

The class distribution is highly imbalanced. A training cohort must define class handling, minimum support, and evaluation metrics before training.

## 3. Companion-table and feature findings

The archive contains three CSV members:

- `labeled_set_lc_classifier_SanchezSaez_2020.csv`: 123,496 labelled rows.
- `features_for_lc_classifier_20200609.csv`: 868,371 rows and 184 columns, including the object ID.
- `ALeRCE_lc_classifier_outputs_ZTF_unlabeled_set_20200609.csv`: 868,371 rows and 38 columns.

The exact object-ID crosswalk finds all 123,496 labelled IDs in both companion tables. This is a measured subset relation. It does not make classifier predictions ground truth, and it does not establish independent evaluation.

The pinned publisher notebook is at repository commit `6142723aeb886d3adfeccf132c62e9c23ac75bdf`, notebook blob `defeae12ab7094c343894714222f67b51c0c8385`. Its exclusion list and two additional dropped columns reconstruct 152 model-input features, consistent with the paper's reported count.

The reconstructed ordered 152-feature list has zero exact-name overlap with the frozen v0.2 42-feature schema. This is a name comparison only. It is not a scientific feature mapping. Ten external or metadata feature names are inferred from the schema and paper description; their upstream provenance is not independently verified.

The publisher notebook uses hierarchical BalancedRandomForest models. It does not implement the Preview 6 XGBoost/LightGBM comparison. Its stratified 80/20 split does not set `random_state`. The notebook has not been executed in this project. No historical model run has been reproduced.

## 4. Label semantics and scientific limits

These are catalogue-derived reference labels. They are not independent astrophysical ground truth. The project must preserve the label source and source identifier for each object. It must not promote the companion model's predictions to labels.

The archive's feature schema is not the frozen v0.2 feature schema and is not yet mapped to the current DR24 feature contract. Do not train a Preview 6 model from these features until the source, feature adapter, object-level split and evaluation design are approved.

## 5. DR24 identity pilot

A fixed, class-stratified 100-object sample was queried against the ZTF DR24 Objects HATS catalogue in run [47072521902](https://github.com/saeed92m/ztf-classifier/actions/runs/47072521902). The HATS 0.11.1 retrieval path completed. It returned 1,332 positional candidate rows for 100 ALeRCE objects. The run then failed at the fail-closed evidence validator because the generator and validator used different JSON field names and status labels. The failure is a software evidence-contract defect. It is not evidence that the positional search failed.

### Measured positional results

| Metric | Result |
|---|---:|
| ALeRCE sample objects | 100 |
| Objects with at least one DR24 candidate within 10 arcsec | 100 |
| Objects with at least one candidate within 1 arcsec | 88 |
| Objects with exactly one candidate within 1 arcsec | 3 |
| Objects with multiple candidates within 1 arcsec | 85 |
| Objects with candidates only in the 1–10 arcsec range | 12 |
| Candidate rows within 10 arcsec | 1,332 |
| Unique DR24 OIDs among candidate rows | 1,332 |
| Duplicate ALeRCE/DR24 candidate rows | 0 |

The median nearest-candidate separation is 0.149 arcsec. The median candidate count is 4 within 1 arcsec and 10 within 10 arcsec. These are positional statistics only. They do not establish physical-source identity.

### Validator failure and correction

The validator expected `oid`, `status`, and the exact interpretation `POSITIONAL_CANDIDATE_ONLY_NOT_CONFIRMED_IDENTITY`. The generator emitted `alerce_oid`, `association_status`, and `POSITIONAL_CANDIDATE_ONLY`. The validator also expected explicit `epoch_propagation_applied: false` and plural summary keys. The generator did not emit these fields.

The generator and its regression tests have now been updated to use the validator's contract. The correction does not change the 100-object sample, query radius, candidate rows, or scientific interpretation. The corrected exact-head run has not yet completed. The previous artifact remains evidence of the original positional search only; it is not a passing validation bundle.

The source CSV does not declare coordinate frame or epoch. No proper-motion or epoch propagation was applied. Do not use any positional association as confirmed identity.

## 6. WKS-02 decision

**WKS-02 remains NOT APPROVED.** Archive integrity and the publisher-declared licence are verified. The current evidence does not approve a training cohort.

Before training approval, the project must:

1. Review the complete source and identifier provenance, including the final audit's `source` and `id_source` distributions.
2. Review the label semantics and suitability of each class for the product's taxonomy.
3. Review the completed DR24 identity pilot and retain confirmed, ambiguous, unmatched and rejected cases separately.
4. Define an immutable cohort, exclusions, class policy and object-level leakage-safe splits.
5. Approve the feature adapter and verify its compatibility with the DR24 inference path.
6. Record the project owner's training approval and rights decision.

No model training, baseline change, or release claim is authorized by this audit.
