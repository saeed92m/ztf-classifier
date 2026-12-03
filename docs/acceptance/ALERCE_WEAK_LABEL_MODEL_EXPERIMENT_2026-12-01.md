# Exploratory ALeRCE Weak-Label Model Comparison — 2026-12-01

**Status:** `EXPLORATORY_ONLY`  
**Workflow run:** [46713799796](https://github.com/saeed92m/ztf-classifier/actions/runs/46713799796)  
**Artifact:** `15522433496` — `weak-label-model-evaluation-264d4019b33876b413f7ec169ffe2c1eff65ffb1`  
**Experiment source revision:** `264d4019b33876b413f7ec169ffe2c1eff65ffb1`

## 1. Purpose

This experiment compares XGBoost and LightGBM on the frozen 150-object v0.2 feature dataset. It measures agreement with ALeRCE reference labels.

It does **not** measure astrophysical classification accuracy. ALeRCE labels are weak/reference labels, not independent ground truth.

The experiment saves no model. It does not modify the v0.2.0 baseline. It does not add inference to Preview 6.

## 2. Input audit

| Item | Verified value |
|---|---|
| Dataset | `benchmark_v0.2` |
| Objects | 150 |
| Classes | 15 |
| Objects per class | 10 |
| Feature count | 42 |
| Feature schema | v0.2 |
| Dataset SHA-256 | `53bbe20bf18bbf955d80563200b06dcc20f9aab94edc5553259a54e1ff7e00f5` |
| Dataset manifest SHA-256 | `9e1bb86b497d068420aabaee2e974dce0e63a02f64349cc628a901e3d36e829b` |
| Config SHA-256 | `50585351fdb4abfb8abbe2c96d31833429b35cdc92e55f0dc4b0138ae45f7a8a` |
| Feature-order SHA-256 | `f4ae4079c62bb0be5b148e01c7b3e32ff9245f2a6ce7c22cc2a110e576d4a576` |
| Reproducibility manifest SHA-256 | `176322e5db0d864af22608b21c31f1e26f9ad726e0d36bb1eac90b03ba79e2ae` |

All 150 records use:
- Label source: `ALeRCE`
- Label type: `benchmark`
- Classifier version: `hierarchical_random_forest_1.0.0`

### Label-confidence finding

The stored `label_probability` range is **0.5000–0.5022**. The median is **0.500004**. No object reaches the configured primary threshold of 0.90.

This follows the current selection configuration:
- `probability_min = 0.90`
- `fallback_probability = 0.50`
- `selection_strategy = historical_full_requery`

The historical strategy performs a 0.90 availability check, then re-queries each class at the 0.50 fallback threshold. The final 150-object cohort therefore contains low-confidence reference labels. It is not a high-confidence labelled cohort.

### Provenance gaps

- The processed feature Parquet is present.
- The raw `data/raw/alerce` cache is absent.
- The declared input-manifest SHA-256 is `3817b145fec16fd0d270ab2055936696ad641185ce6479550894667ad2720ba4`, but the input manifest file is absent.
- The full raw-source-to-feature transformation cannot be reproduced from the repository alone.
- The dataset has 1,612 missing feature cells out of 6,300 (25.6%). NaN values were retained. XGBoost and LightGBM used native missing-value handling.

## 3. Evaluation design

- Repeated Stratified K-Fold.
- 5 folds × 5 repeats.
- 25 train/test splits per model.
- 120 training objects and 30 test objects per split.
- One row per OID.
- Frozen 15-class order.
- 42 v0.2 features only.
- No feature scaling.
- No hyperparameter search.
- Fixed, predeclared model settings.
- No model artifact saved.

The experiment does not establish physical-source group separation or temporal separation. It does not test class imbalance because the dataset has exactly 10 objects per class.

## 4. Results

Metrics are mean ± standard deviation across the 25 fold scores. They are reference-label agreement metrics only.

| Model | Accuracy | Macro-F1 | Log loss | Multiclass Brier |
|---|---:|---:|---:|---:|
| Uniform-chance reference | 0.0667 ± 0.0385 | 0.0572 ± 0.0366 | 2.7081 ± 0.0000 | 0.9333 ± 0.0000 |
| XGBoost | 0.5547 ± 0.0827 | 0.5183 ± 0.0803 | 1.5277 ± 0.1374 | 0.6358 ± 0.0491 |
| LightGBM | 0.5667 ± 0.0903 | 0.5310 ± 0.0894 | 1.4011 ± 0.2018 | 0.5883 ± 0.0737 |

LightGBM has a slightly higher mean Macro-F1 than XGBoost in this experiment. The difference is small and does not establish that LightGBM is the better scientific model.

### LightGBM class-wise F1

| Class | F1 |
|---|---:|
| SNIa | 0.430 |
| SNIbc | 0.495 |
| SNII | 0.545 |
| SLSN | 0.514 |
| QSO | 0.550 |
| AGN | 0.489 |
| Blazar | 0.414 |
| CV/Nova | 0.850 |
| YSO | 0.588 |
| LPV | 0.769 |
| E | 0.462 |
| DSCT | 0.430 |
| RRL | 0.484 |
| CEP | 0.673 |
| Periodic-Other | 0.752 |

Class-wise differences are large. Some classes have weak recall. The dataset is too small to support strong conclusions.

## 5. Scientific interpretation

The models can reproduce part of the ALeRCE reference-label structure from the 42-feature v0.2 table.

The results do not show that either model correctly identifies the physical class of an astronomical object. The target labels are low-confidence classifier outputs. They are not independent astrophysical truth.

The experiment also does not validate the Preview 6 DR24 feature engine:
- v0.2 uses 42 features.
- Preview 6 DR24-native extraction uses a separate 56-slot schema.
- The schemas are not interchangeable.
- No DR24 transfer test was run.

The following remain `NOT_EVALUATED`:
- calibration;
- uncertainty;
- abstention;
- anomaly detection;
- SHAP;
- independent evaluation;
- temporal generalization;
- physical-source group leakage;
- DR24 transfer.

## 6. Disposition

**Useful preliminary engineering evidence; not scientific model validation.**

Do not use these metrics in a product accuracy claim. Do not select a production model from this comparison. Do not load either estimator into Preview 6.

## 7. Required next work

1. Recover the raw ALeRCE cache and exact input manifest, or acquire a new source-pinned cohort.
2. Obtain a labelled subset with adequate label confidence and explicit provenance.
3. Preserve ALeRCE outputs as reference labels. Add independent labels where available.
4. Verify object identity and physical-source grouping before split construction.
5. Build a separate DR24-native labelled feature cohort. Do not map the 42-feature v0.2 model directly onto the 56-slot DR24 schema.
6. Evaluate class imbalance, temporal separation, calibration, abstention, anomaly detection and SHAP.
7. Run independent evaluation before any scientific accuracy claim.

The v0.2.0 baseline remains unchanged.
