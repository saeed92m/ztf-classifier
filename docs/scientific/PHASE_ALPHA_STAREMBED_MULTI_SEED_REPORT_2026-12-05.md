# Phase Alpha — StarEmbed Three-Seed Stability Report

**Date:** 2026-12-05  
**Status:** Three-seed experimental comparison completed; not a scientific PASS  
**Scope:** StarEmbed seven-class, 52-feature research experiment only

## 1. Reproducibility controls

All three runs used the same immutable dataset and the same object-level splits.

| Control | Verified value |
|---|---|
| Dataset revision | 33046797fb619f93a991aa4e38a9dc36f27e2d24 |
| Source manifest SHA-256 | 2c117947af8fc2c137fd948235208a4bfa97a9f3123b5bd48acd1ed3dae3efd6 |
| Feature schema SHA-256 | f86eb4dd5f081d93be7b56a4db02b8b1d34643e2110d34e5bc6a47264671379d |
| Cohort | 27,996 train; 3,967 validation; 7,953 test; 1,039 OOD |
| Feature count | 52 |
| Class order | EA, EW, LPV, RRab, RRc, RRd, RS CVn |
| Calibration subset | 1,983 objects; identical source-ID hash in all runs |
| Abstention subset | 992 objects; identical source-ID hash in all runs |
| Conformal subset | 992 objects; identical source-ID hash in all runs |

One within-split duplicate source ID and one train/test overlap were excluded before all three runs. No source-ID overlap remained in the curated cohort.

## 2. Run and artifact provenance

| Model seed | Workflow run | Artifact ID | ZIP SHA-256 |
|---:|---:|---:|---|
| 42 | 47550493219 | 15945303762 | b0f8e5affbe65387b33fe269f0c6403e54c3be81403d0980c666696001028b39 |
| 43 | 47552155565 | 15946760478 | 4453070d95b428b60a034a8aeb43b54b5958c34e089e1378e8c7bb1f8be39410 |
| 44 | 47552155565 | 15946351980 | b827f3c921bb84860b97995d293078bb590c7e6e4e95416c3c9ecf188a8cae89 |

The seed-43 and seed-44 model training steps completed and uploaded their artifacts. The workflow then failed in a post-run assertion because it expected the wrong manifest status string. The actual status was EXPERIMENTAL_MODEL_RUN_COMPLETE. The workflow assertion was corrected in a later commit. The failure was in the workflow check, not in model training or artifact generation. No new training run was needed to inspect the uploaded artifacts.

## 3. Test performance across seeds

Values are mean ± sample standard deviation across three seeds. These are descriptive between-seed statistics, not confidence intervals.

### XGBoost

| Metric | Mean ± SD | Range |
|---|---:|---:|
| Accuracy | 0.8965 ± 0.0012 | 0.8956–0.8979 |
| Balanced accuracy | 0.8080 ± 0.0068 | 0.8014–0.8151 |
| Macro F1 | 0.7871 ± 0.0068 | 0.7797–0.7931 |
| Weighted F1 | 0.8998 ± 0.0012 | 0.8988–0.9011 |
| Log loss | 0.3104 ± 0.0002 | 0.3101–0.3106 |
| Multiclass Brier | 0.1596 ± 0.0004 | 0.1594–0.1600 |
| ECE, 15 bins | 0.0077 ± 0.0019 | 0.0058–0.0096 |

### LightGBM

| Metric | Mean ± SD | Range |
|---|---:|---:|
| Accuracy | 0.9036 ± 0.0006 | 0.9031–0.9043 |
| Balanced accuracy | 0.7812 ± 0.0026 | 0.7782–0.7828 |
| Macro F1 | 0.7829 ± 0.0025 | 0.7801–0.7848 |
| Weighted F1 | 0.9042 ± 0.0007 | 0.9036–0.9049 |
| Log loss | 0.2912 ± 0.0024 | 0.2885–0.2929 |
| Multiclass Brier | 0.1455 ± 0.0015 | 0.1439–0.1467 |
| ECE, 15 bins | 0.0057 ± 0.0011 | 0.0047–0.0069 |

Overall metrics are reasonably stable across these three seeds. LightGBM has higher accuracy and weighted F1. XGBoost has higher balanced accuracy. Macro F1 is close.

## 4. Class-wise stability

| Class | XGBoost F1 mean ± SD | LightGBM F1 mean ± SD |
|---|---:|---:|
| EA | 0.8547 ± 0.0016 | 0.8555 ± 0.0012 |
| EW | 0.9356 ± 0.0005 | 0.9410 ± 0.0008 |
| LPV | 0.8738 ± 0.0054 | 0.8818 ± 0.0074 |
| RRab | 0.8877 ± 0.0018 | 0.8944 ± 0.0027 |
| RRc | 0.8606 ± 0.0021 | 0.8684 ± 0.0017 |
| RRd | 0.4848 ± 0.0422 | 0.4278 ± 0.0096 |
| RS CVn | 0.6125 ± 0.0060 | 0.6115 ± 0.0038 |

RRd remains the weakest class. XGBoost RRd F1 also varies more across seeds. This is a material class-level limitation.

## 5. Calibration, abstention and conformal prediction

### Temperature scaling

- XGBoost temperature: 1.1581 ± 0.0012.
- LightGBM temperature: 1.4438 ± 0.0058.

### Abstention at an 80% validation target

| Model | Test coverage range | Test risk range |
|---|---:|---:|
| XGBoost | 78.3–79.6% | 4.11–4.45% |
| LightGBM | 78.5–79.8% | 3.60–3.80% |

### Split-conformal marginal coverage

| Model | Target miscoverage | Mean test coverage | Between-seed range |
|---|---:|---:|---:|
| XGBoost | 10% | 90.33% | 90.20–90.51% |
| XGBoost | 5% | 94.49% | 94.23–94.78% |
| LightGBM | 10% | 89.82% | 89.64–90.04% |
| LightGBM | 5% | 94.94% | 94.66–95.30% |

Marginal coverage is near the nominal target on this fixed test split. It does not imply class-conditional coverage.

At target miscoverage 10%, RRd class coverage ranges:
- XGBoost: 42.2–44.6%.
- LightGBM: 27.7–31.3%.

At target miscoverage 5%, RRd class coverage ranges:
- XGBoost: 60.2–62.7%.
- LightGBM: 44.6–53.0%.

The RRd undercoverage remains severe. Do not claim class-conditional conformal coverage.

## 6. OOD and SHAP

| Diagnostic | Mean ± SD across seeds | Interpretation |
|---|---:|---|
| Isolation Forest OOD ROC-AUC | 0.6344 ± 0.0058 | Weak discrimination |
| Isolation Forest average precision | 0.1717 ± 0.0008 | Weak discrimination |
| XGBoost confidence OOD ROC-AUC | 0.6556 ± 0.0011 | Weak discrimination |
| LightGBM confidence OOD ROC-AUC | 0.6661 ± 0.0015 | Weak discrimination |

SHAP diagnostics:
- Global importance rank Spearman correlation: 0.9979–0.9990 across the two disjoint test samples in each run.
- Maximum additivity error: 6.68e-6 to 8.11e-6.
- SHAP remains model attribution. It is not causal evidence or an astrophysical explanation.

The OOD experiment does not establish astrophysical anomaly detection.

## 7. Scientific interpretation

**Supported:** Overall test metrics are reasonably stable across model seeds on this one fixed dataset, split and feature schema.

**Not supported:**
- Independent scientific validity.
- Generalization to other surveys or source populations.
- Class-conditional conformal coverage.
- Reliable OOD or astrophysical anomaly detection.
- Production readiness.
- Replacement of the frozen 15-class, 42-feature v0.2.0 baseline.

The source labels remain catalogue-derived. The StarEmbed source-generation lineage and upstream rights remain unresolved. The experiment remains non-commercial and experimental.

## 8. Decision

The three-seed experiment closes the one-seed stability question for this specific StarEmbed cohort at a bounded level. It does not close Phase Alpha.

Open scientific blockers:
1. StarEmbed source-generation lineage and upstream rights.
2. DR24 full-lightcurve QC and representative sky-stratified sampling.
3. Gaia/DR24 physical identity and epoch/uncertainty validation.
4. Independent cross-survey evaluation with a traceable reference.
5. RRd class-conditional undercoverage.
6. Weak OOD discrimination and the separate astrophysical anomaly claim.

No WKS claim is promoted to PASS by this report.
