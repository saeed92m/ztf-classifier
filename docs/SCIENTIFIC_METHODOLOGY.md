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

Product acceptance is tracked through the WKS-01–WKS-15 mapping. Separately, worksheet §2-10 explicitly requires scientific revalidation of the discrepancy between the reconstructed CPVS candidate set and the published reference until its cause is determined. This remains OPEN under [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170), with root cause NOT_PROVEN. It is not a DR24 runtime feature or an approved training source. Do not change production selectors without source-backed evidence.

## Reproducibility

Scientific claims require source identity, retrieval/version information, object identifiers, hashes, schemas, taxonomy, temporal/leakage controls, and retained evidence artifacts.