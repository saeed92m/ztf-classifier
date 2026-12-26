# ZTF Classifier — Data Card

## Current data-governance addendum — 2026-12-26

The bounded DR24 checkpoint artifact (run 51441521022, artifact 17708498946) contains 200 OIDs, 20/20 restored checkpoints and 21,365 epoch rows. It is retrieval/QC engineering evidence only. It does not establish a rights-reviewed labelled cohort or DR24–ALeRCE physical-source identity. The identity mapping remains NOT ESTABLISHED.

The CPVS membership discrepancy is an active P0 scientific-validation workstream tracked in [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170). Its historical counts require re-verification from exact source bytes. Do not use its candidate set for Preview 6 training. Preserve source rights, provenance, object identity, ambiguity and exclusions.

---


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
