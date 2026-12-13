# ZTF Classifier — Scientific Methodology

## Scope

The platform analyzes public ZTF observations with explicit provenance, schema, temporal, leakage, and evidence boundaries.

## Immutable baseline

The v0.2.0 benchmark contains 150 objects across 15 ALeRCE reference classes, 42 frozen features, and an XGBoost baseline model. ALeRCE labels are benchmark/reference labels, not independent astrophysical ground truth.

## Evidence

Benchmark performance, external catalog/reference agreement, source-backed reproduction, OOD behavior, failure analysis, and human/scientific validation are distinct evidence types.

## Diagnostic semantics

Classification uncertainty, calibration, conformal prediction, OOD, and scientific anomaly are separate concepts. A high OOD score is not automatically an astrophysical anomaly.

## Acceptance boundary

Product and release acceptance use only the Park worksheet AP-02-140503 and its internal WKS-01–WKS-15 traceability mapping. CPVS membership reconstruction is not part of the Preview 6 product methodology or acceptance evidence. The separate CPVS scientific discrepancy investigation remains open under [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170); its root cause is NOT_PROVEN and it must not change production selectors without evidence.

## Reproducibility

Scientific claims require source identity, retrieval/version information, object identifiers, hashes, schemas, taxonomy, temporal/leakage controls, and retained evidence artifacts.