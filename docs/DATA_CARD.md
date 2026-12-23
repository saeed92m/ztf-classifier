# ZTF Classifier — Data Card

## Dataset identity
- Benchmark: benchmark_v0.2
- Objects: 150
- Classes: 15
- Objects per class: 10
- Feature schema: v0.2, 42 frozen features
- Source: targeted ZTF light curves acquired through the ALeRCE interface
- Labels: ALeRCE reference/weak labels

## Park Preview 6 data boundary — 2026-11-29

The current 150-row DR24 Objects Table probe is an unlabelled metadata snapshot. Its recorded fields are oid, ra, dec, and ngoodobsrel; it is not a labelled light-curve cohort and must not be used as ground-truth training or evaluation data. ALeRCE output remains a reference-system result, not independent astrophysical ground truth.

The Park worksheet's labelled-data requirement remains open. The separate technical dossier's 100,000-light-curve target is tracked independently and is not wording from the Park worksheet. Neither target is considered complete without a pinned source revision, licensing review, source identity, label provenance, explicit ambiguity handling, and object-level split manifest.

## Intended use
The benchmark is intended for reproducible software validation, model-development regression tests, and controlled scientific experiments.

It must not be presented as a representative sample of the full ZTF population.

## Composition
The benchmark contains the 15 frozen classes used by the v0.2 scientific baseline: SNIa, SNIbc, SNII, SLSN, QSO, AGN, Blazar, CV/Nova, YSO, LPV, E, DSCT, RRL, CEP, and Periodic-Other.

## Collection and provenance
The project uses targeted/lazy acquisition rather than requiring the complete ZTF data release in Git. Acquisition metadata, source schema information, and reproducibility manifests are retained with derived artifacts where available.

## Quality and known limitations
- ALeRCE labels are not independent astrophysical ground truth.
- The benchmark is intentionally small and balanced.
- Missing observations, photometric quality, source-system differences, and class-definition ambiguity can affect downstream performance.
- Temporal and population-level generalization require larger independent validation datasets.

## Governance
Raw/source data and derived analysis products must remain distinguishable. Future external-source ingestion must preserve source provenance, licensing, attribution, and terms-of-use metadata.

## Versioning
This card describes benchmark_v0.2 and the immutable scientific baseline v0.2.0. Changes to scientific composition require a separately versioned dataset contract.


## Candidate labelled sources and experimental cohorts — 2026-12-23

The following sources are under investigation. None is approved as the Preview 6 training and independent-evaluation cohort.

### ALeRCE current TAP reference acquisition — draft PR #441

- Survey: ZTF (`sid=0`).
- Reference classifier: `lc_classifier_BHRF_forced_phot`, version 2.2.0.
- Bounded result: 150 rows and 150 unique internal ALeRCE OIDs.
- Raw VOTable, query and attempt-manifest hashes are recorded in the PR evidence.
- Mapping from internal numeric ALeRCE OIDs to DR24 OIDs remains NOT_ESTABLISHED.

ALeRCE outputs are catalogue references, not independent astrophysical ground truth.

### ALeRCE weak-label cohort — draft PR #437

The draft cohort builder reports 123,496 labelled OIDs, 117,591 source groups and development splits of 98,735 train, 12,347 validation and 12,379 internal test. It uses 142 candidate features and reports 14 classes meeting its experimental support gate. SLSN remains in the source cohort but is unsupported in the 14-class model run.

The cohort is experimental. It is not accepted for Preview 6. Numeric Gaia DR2 source-ID fidelity remains NOT_VERIFIED, and no direct mapping to the frozen v0.2 42-feature schema is claimed.

### SCoPe source audit

The SCoPe Zenodo archive audit was corrected in main commit `4a84ff1bee167b410e200159e2a235fff54fa3d0`. The corrected audit identifies `obj_id` as the source-group candidate and profiles 53 exact label columns. It records that the publisher Parquet has no split field and no per-assertion label-source field was found by schema review.

The corrected exact-head rerun is still required. Do not use unverified group counts or label profiles for training approval.

## Data governance

Before any candidate source is approved, verify:
- immutable source revision and file hashes;
- license, rights, attribution and permitted use;
- exact label meaning and source provenance;
- source identity and ambiguity policy;
- duplicate and cross-split leakage;
- taxonomy compatibility and unsupported classes;
- inclusion/exclusion criteria and object-level split hashes;
- time-scale, photometric and feature semantics;
- independent evaluation separation.

A candidate cohort is not an accepted benchmark. No raw scientific source data should be committed to Git.
