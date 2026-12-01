# DR24 Native Feature Analysis v1

## Status

**EXPERIMENTAL_NOT_MODEL_APPROVED**

This document defines the first source-native DR24 feature path. It does not approve a DR24 classifier or model input policy.

## Data semantics

The adapter reads the source-native fields from IRSA ZTF DR24 Lightcurves HATS:

- `hmjd`: Heliocentric-based Modified Julian Date, derived from HJD - 2400000.5. It is not geocentric MJD.
- `mag`: calibrated AB magnitude for a source with g-r = 0.
- `magerr`: reported 1-sigma magnitude uncertainty.
- `clrcoeff`: linear color coefficient.
- `catflags`: bit-encoded quality flags.
- `filterid`: 1 = g, 2 = r, 3 = i.

The feature backend uses HMJD directly for time differences and Lomb-Scargle calculations. It does not relabel HMJD as MJD or convert its time scale. It uses native magnitude and does not apply a color correction. It records that `clrcoeff` was not used.

Source documentation:
- [ZTF DR24 release notes](https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf)
- [IRSA DR24 HATS tutorial](https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/)

## Identity and grouping

One feature request accepts exactly one DR24 OID, filter, field and quadrant.

The backend rejects input that contains more than one value for any of these identity columns. It does not combine separate OIDs to create g/r features. It does not infer physical-source identity.

This is required because DR24 OIDs can be separated by filter, field and quadrant. Spatial proximity alone does not prove identity.

The current schema supports g and r records. It rejects i-band input. It does not create cross-band color features.

## Explicit quality policies

The API requires a named quality policy:

| Policy | Epoch flag condition | Default |
|---|---|---|
| `strict_clean` | `catflags == 0` | Yes |
| `likely_usable` | `catflags < 32768` | No |

Both policies also require finite HMJD, magnitude and magnitude error. The feature backend requires `magerr > 0` for inverse-variance weighting and periodicity calculations.

The 32768 threshold follows the DR24 documentation for the cloud/moon bit. The strict-zero policy follows the IRSA tutorial's strict-clean example. These policies remain experimental. They are not accepted production QC rules.

The raw payload remains unchanged. The feature backend filters a copy for feature calculation and records the selected/rejected counts.

## Feature contract

- Feature schema: `ztf-dr24-native-feature-v1`
- Backend: `dr24_native`
- Default minimum for basic features: 10 selected epochs.
- Default minimum for periodicity features: 30 selected epochs.
- Default minimum period: 0.05 days.
- Default Lomb-Scargle samples per peak: 5.
- The API stores the full parameter manifest, including source, release, quality policy, thresholds, time column, photometry column and correction policy, in feature provenance.
- The schema contains 56 fixed feature slots across g and r; a single-OID request populates only its source filter.
- Feature order is deterministic. The response includes the ordered feature names and a SHA-256 hash of that order.
- The response includes a canonical feature-output SHA-256 over the schema version, input hash, feature-order hash, parameter manifest and ordered feature values.
- Ineligible features remain non-finite internally and are returned as JSON `null`. No imputation is performed.
- Features are calculated separately for g and r. A single-OID request normally populates only one band.

The output contains per-band descriptive statistics, sampling interval diagnostics and Lomb-Scargle statistics. It does not contain physical color features.

## API

`POST /v1/dr24/objects/{objectid}/features?quality_policy=strict_clean`

The response includes:

- DR24 object, filter, field and quadrant identity.
- Source release and acquisition provenance.
- Raw and selected epoch counts.
- Versioned feature vector, input SHA-256, feature-order SHA-256 and canonical feature-output SHA-256.
- QC and feature-eligibility diagnostics.
- `classification_status = NOT_EVALUATED`.

A missing OID returns an explicit 404 response. Invalid quality policy or feature input returns a 422 response. Acquisition or feature execution errors do not fall back to ALeRCE.

## Compatibility and limits

This feature schema is **not** the frozen v0.2 schema. It is not compatible with `baseline_v0.2`. The API does not pass these features to the v0.2 model.

This work does not establish:
- A labelled DR24 cohort or confirmed BTS-to-DR24 associations.
- XGBoost or LightGBM training on DR24-native features.
- Independent scientific performance.
- Calibrated probabilities, abstention or conformal coverage.
- Scientific anomaly detection or SHAP explanations.
- Batch-cohort completeness or the Park guided demonstration.
- Windows clean-machine installation or Preview 6 acceptance.

These remain separate acceptance gates. For Preview 6, this path is a bounded Phase 1 feature-analysis demonstrator claim only when exact-commit tests and source-backed runs pass. It is not a validated classifier, a validated model-input policy, or evidence of classification accuracy.
