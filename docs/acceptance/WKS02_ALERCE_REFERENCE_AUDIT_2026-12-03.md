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

### Initial OID-level positional results

The first query returned 1,332 DR24 OID rows for the 100-object ALeRCE sample. It found at least one DR24 OID within 10 arcsec for all 100 sample rows and at least one within 1 arcsec for 88 rows. The first query did not request filter, field, or quadrant metadata.

These counts are **OID-level counts, not astrophysical-source counts**. IRSA documents that ZTF objects are defined per filter, field, and quadrant. One astrophysical source can therefore have several DR24 OIDs: up to one per filter, with additional OIDs near field or quadrant boundaries. IRSA notes that combining objects within a 1-arcsec cone can be reasonable for a source, but this does not prove identity. See the [IRSA DR24 HATS tutorial](https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/), sections 4 and 5.

The earlier count of 85 sample rows with multiple OIDs inside 1 arcsec must not be read as 85 ambiguous astrophysical sources. The first query did not distinguish expected cross-filter or boundary-related OIDs from distinct nearby sources. Its source-level ambiguity rate is therefore **not measured**.

### ALeRCE alert identifiers and external catalogue identity

The ALeRCE `oid` values are ZTF alert `objectId` strings. ZSDS documentation states that alert object IDs are assigned by positional matching, using a 1.5-arcsec search radius and reusing the nearest prior ID. The ZSDS cautionary notes warn that the same astrophysical source can receive different object IDs when measured positions cross that radius. They also warn that nearby alerts can share an object ID in crowded fields. Therefore, a unique ALeRCE `oid` is not proof of a unique physical source.

The labelled set also provides an external-catalogue namespace (`source`) and identifier (`id_source`). In the fixed 100-object sample, all 100 `(source, id_source)` pairs are unique, with no repeated pair and no class conflict. This result applies only to the sample. It does not establish full-dataset uniqueness.

The full audit now measures:
- One external `(source, id_source)` pair linked to multiple ALeRCE OIDs
- One external pair associated with multiple ALeRCE classes
- One ALeRCE OID linked to multiple external source pairs

These are catalogue-provenance diagnostics. They do not prove physical identity. The full-dataset pair results must be reviewed before any object-level split or training cohort is approved.

References:
- [ZSDS Explanatory Supplement, §9.4 — Alert Object Naming](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_pipelines_deliverables.pdf#page=72)
- [ZSDS Extended Cautionary Notes, §2.8 — Alert Packets](https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_extended_cautionary_notes.pdf#page=12)
- [IRSA ZTF DR24 HATS tutorial](https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/)

### Exact-head source audit result — 2026-12-04

Workflow run `47307351766` completed successfully on PR head `9a31115cdbfac2f3cfd15c9e44b9211dd12ac26c`. Artifact: `alerce-wks02-source-audit` (ID `15827973520`, SHA-256 `de01b423d3910d91033e34cc77556824ba1f5404710482fd0ba923362488d558`).

The 1,121,636,335-byte frozen archive was acquired and verified:
- MD5: `f0c8c47fb530613718a3cf0c4678a3e4` (matches the pinned value)
- SHA-256: `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`
- Three expected archive members were present.

Full labelled-set findings:
- 123,496 rows and 123,496 unique non-empty ALeRCE OIDs
- 15 catalogue-derived classes; no null labels, null OIDs, duplicate OID groups, duplicate excess rows, or conflicting labels
- 0 blank `source` rows and 0 blank `id_source` rows
- 117,587 unique namespaced `(source, id_source)` pairs
- 5,699 pairs link to more than one ALeRCE OID
- 0 pairs have multiple ALeRCE class labels
- 0 ALeRCE OIDs link to multiple external source pairs

The 5,699 pair-to-multiple-OID result is material. It means ALeRCE OID uniqueness is not a safe object-level split key. The full audit found no class conflicts within a namespaced external pair, but this does not prove that the external catalogue identifiers are physically correct or independent.

**Identifier-fidelity limitation added on 2026-12-06:** a separate lexical review of the existing `id_source_counts` found 33,901 row occurrences in scientific notation, 42,734 in decimal notation (including `.0` tokens), and 46,861 non-numeric row occurrences. The numeric-format rows total 76,635/123,496 (62.05%). This is a risk indicator only. It does not prove that the publisher converted IDs through floating point or that any precision was lost. The current report aggregates `id_source_counts` across source namespaces, so it cannot identify which source systems account for each format.

The current audit code preserves the published token as a string. That does not restore digits if an upstream export had already rounded a numeric identifier. Therefore, the 117,587 `(source, id_source)` values are **raw lexical crosswalk candidates only**. They are not approved split keys. Do not normalize these tokens or use numeric-form pairs for an accepted leakage-group split until source-native identifier fidelity is verified. Source-wise counts and a conservative binary64 precision-risk indicator have been added to the audit. They require a new exact-head source-backed run.

The audit distinguishes three separate questions:
1. Is the published lexical token preserved by this parser?
2. Does the published token match the identifier in its upstream source catalogue?
3. Does the catalogue key identify the same astrophysical source?

The present evidence supports only the first question. The second and third remain unresolved.

Exact crosswalks to both companion tables were complete: all 123,496 labelled OIDs appear in the 868,371-row feature table and in the 868,371-row classifier-output table. Each companion table has 744,875 OIDs outside the labelled subset. This is expected population coverage, not an inconsistency and not independent ground truth.

Historical model reconstruction:
- The pinned public notebook and source header reconstruct 152 input features, matching the paper's reported feature count.
- The notebook uses hierarchical BalancedRandomForest components (500 estimators each), not XGBoost or LightGBM.
- The 10 external/metadata feature names are inferred from source names and remain unvalidated.
- The historical split is stratified 80/20 but has no `random_state`; it cannot be exactly reproduced from the public notebook.
- The notebook was not executed in this audit.
- Exact feature-name overlap with the v0.2 42-feature baseline is zero. This is only a string comparison and does not prove scientific non-equivalence.

DR24 fixed-sample positional evidence:
- 100 sample objects; all 100 have at least one DR24 OID within 10 arcsec.
- 88/100 have at least one within 1 arcsec.
- 1,332 candidate OID rows were returned within 10 arcsec.
- The result is diagnostic only. DR24 OIDs are filter/field/quadrant-specific; the query does not establish physical-source identity. Coordinate frame and epoch are not declared in the ALeRCE labelled CSV, and proper-motion propagation was not applied.

The evidence validator returned `STRUCTURE_VALID_REVIEW_REQUIRED`; training approval remains `NOT_GRANTED`. This is a successful audit run, not WKS-02 acceptance and not permission to train or promote a model.

### Validator failure and correction

The first validator failure had two causes:
1. The generator and validator used different JSON field names and status values.
2. The generator requested only `oid`, `ra`, `dec`, and `ngoodobsrel`. It omitted `filtercode`, `fid`, `field`, and `ccdid`. This prevented a correct review of DR24's per-filter, per-field, and per-quadrant object granularity.

The generator now records those four metadata fields and counts unique DR24 OIDs by filter. It labels its results as OID-level evidence. It also sets source-level identity to `NOT_ESTABLISHED`. The validator now requires these fields and rejects any claim that the current OID counts establish astrophysical-source identity.

The updated workflow must rerun the fixed 100-object sample. The first exact-head attempt on 2026-12-04 (run 47305851142) passed all audit contract tests but failed during archive acquisition with a transient TLS EOF from Zenodo; the archive audit and crossmatch steps did not run. The workflow now uses HTTP/1.1, resumable downloads, and retries for all transport errors. The previous artifact is not a passing validation bundle. Source-level grouping remains unresolved. No proper-motion or epoch propagation is applied.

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


### Identifier serialization and source-native fidelity — 2026-12-06

The original ALeRCE label CSV contains large numeric-looking `id_source` values. A lexical re-analysis of the previously verified audit artifact found:

| Published token format | Row occurrences | Unique lexical tokens |
|---|---:|---:|
| Scientific notation | 33,901 | 33,206 |
| Decimal notation | 42,734 | 39,434 |
| Non-numeric text | 46,861 | 44,947 |
| **Total** | **123,496** | **117,587** |

The decimal-format count includes identifiers written with a decimal suffix such as `.0`. The current artifact does not preserve the source namespace with each aggregate token count. Do not infer source-specific prevalence from this table.

An integer-valued token above (2^{53}) is outside the consecutive-integer exact range of IEEE-754 binary64. If a source identifier passed through binary64, some values can be rounded. The format scan can flag this as a **potential risk**. It cannot prove that the upstream publisher used binary64 or that precision was lost.

The parser uses `csv.DictReader` and keeps the published identifier token as text. It does not convert it to a floating-point number. This protects the exact published string during this audit. It does not recover precision that may have been lost before publication.

A new audit implementation now records:
- identifier-format row counts by source namespace;
- unique lexical tokens by source and format;
- large integer-valued tokens that exceed (2^{53});
- an explicit `source_native_fidelity_verified=false` status;
- an explicit `split_key_approval=NOT_APPROVED_PENDING_SOURCE_NATIVE_ID_FIDELITY` status.

The exact-head source-backed rerun is still required. Until that result is available, all numeric-form external identifiers remain unapproved as leakage-group keys. The project must verify these tokens against source-native catalogue records or define a documented exclusion policy. This is a source-fidelity blocker, not proof of corrupted data.
