# ZTF Classifier — Model Card

## Model identity
- Software release: v1.0.1
- Scientific baseline: v0.2.0 (immutable)
- Production model version: baseline_v0.2
- Model family: XGBoost
- Feature schema: v0.2, 42 frozen features
- Artifact schemas: 1.0 and 1.1

## Artifact availability — 2026-11-29

The frozen model identity and its 42-feature contract are retained as a scientific compatibility reference. The original schema-1.0 production artifact has not been recovered and independently authenticated in the accessible repository evidence. Issue #282 remains open. A schema-1.1 lab-smoke artifact is not an acceptable replacement. Do not claim that production inference is available until the original artifact passes the read-only audit or a separately approved new model receives a distinct identity and lineage.

The experimental DR24-native feature path uses a separate 56-slot schema and currently reports classification_status=NOT_EVALUATED. It is not compatible with the v0.2 model by column renaming or positional coercion.

## Intended use
The model is intended for research-oriented screening and classification of ZTF transient/variable objects represented by the project's feature contract.

It is a component of the broader Astronomical Data Analysis & Discovery Platform. It is not a substitute for expert astrophysical classification and should not be interpreted as population-level ZTF performance from the current benchmark alone.

## Training/evaluation data
The frozen production artifact is associated with benchmark_v0.2:
- 150 ZTF objects
- 15 classes
- 10 objects per class
- ALeRCE reference/weak labels

ALeRCE labels are benchmark/reference labels, not independent astrophysical ground truth.

## Outputs
The intended inference contract can expose, when a compatible authenticated artifact is available:
- class probabilities;
- calibrated probabilities when calibration is available;
- conformal prediction diagnostics;
- OOD diagnostics;
- model, artifact, feature-schema, and software provenance metadata.

Calibration, conformal prediction, OOD, and scientific-anomaly evidence are separate semantic channels. Their availability and performance on the Park cohort are NOT VERIFIED.

## Scientific-anomaly boundary
The production baseline_v0.2 model does not claim to be a scientific-anomaly detector.

A high OOD score is not, by itself, evidence of an astrophysical anomaly. Scientific anomaly evidence is a separately versioned analysis mode and remains not_evaluated unless such an analysis supplies explicit evidence.

## Limitations
- The original frozen production artifact is currently unavailable for independent authentication in accessible repository evidence.
- Preview 6 DR24-native features are experimental and do not produce validated model classifications.
- The benchmark is small and balanced.
- ALeRCE labels are reference/weak labels rather than independent ground truth.
- No claim of full-ZTF population representativeness is made from this benchmark.
- Real-world OOD behavior and temporal degradation require independent validation.
- Probability quality depends on calibration coverage and similarity between inference data and the calibration/reference distribution.
- The former external catalogue-membership reconstruction research line is retired from Preview 6 scope. Historical records are retained for audit traceability only; this is a scope decision, not a scientific resolution claim.

## Safety and scientific interpretation
Predictions are decision-support signals for scientific analysis. Low-confidence, OOD, or diagnostically incomplete outputs require additional investigation rather than automatic scientific conclusions.

## Compatibility and lineage
The v0.2.0 scientific baseline and baseline_v0.2 model identity are immutable. Future model improvements must use a new model version and preserve compatibility or provide explicit migration rules.

The software package milestone v1.0.0 does not imply that the scientific model itself became v1.0; the two version lines are intentionally independent.

## Experimental weak-label model evidence — 2026-12-23

Draft PRs #438 and #440 report an experimental model family comparison on a 142-feature ALeRCE-derived candidate cohort:

- XGBoost internal-test macro-F1: 0.725760.
- LightGBM internal-test macro-F1: 0.716618.
- Temperature-fit and conformal partitions: 5,876 source groups each, with zero overlap.
- SHAP raw-margin additivity passed on the reported 192-row sample for both models at tolerance 1e-4.
- Reported empty conformal sets: 2.34% for XGBoost and 4.39% for LightGBM.

These values measure agreement with catalogue-derived weak labels. They are not independent astrophysical accuracy, not Preview 6 acceptance results and not evidence for the frozen v0.2 model. The experiments remain in Draft PRs and are not integrated into the Windows application.

The experimental 142-feature schema has no direct name overlap with the frozen 42-feature v0.2 schema. No direct feature mapping is claimed. Independent evaluation approval remains NOT_GRANTED. The exploratory OOD/Isolation Forest output has no labelled anomaly ground truth.

## Dependency security status — 2026-12-23

- Issue #445 tracks LightGBM CVE-2026-92786. Draft PR #443 proposes a quarantine, but this does not satisfy the WKS-05 XGBoost/LightGBM comparison.
- Issue #444 tracks Pillow CVE-2026-137940. The portable dependency locks still pin Pillow 13.0.0.
- Do not use the experimental LightGBM model as a production artifact. Do not suppress security advisories or weaken the dependency audit.
