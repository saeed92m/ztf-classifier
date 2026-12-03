# Phase Alpha — StarEmbed Limited Research Decision

**Decision date:** 2026-12-04  
**Decision scope:** one non-production benchmark experiment  
**Status:** OWNER-AUTHORIZED RESEARCH ONLY; PRODUCTION PROMOTION BLOCKED

## 1. Decision

The Project Owner has authorized the team to use available resources to complete Preview 6 Phase Alpha. Under that authorization, this branch may run a limited research benchmark on the published `StarEmbed/ZTF_40k` snapshot.

This decision is limited to:
- the exact immutable dataset revision and file hashes listed below;
- a group-safe, quality-filtered subset;
- a seven-class periodic-variable benchmark;
- model comparison and validation experiments that do not alter the frozen v0.2.0 baseline;
- derived metrics and evidence only.

This decision does **not** approve:
- production use or deployment of the resulting model;
- redistribution of raw data, derived feature tables, or model weights;
- claims of DR24 compatibility or transfer;
- claims that catalogue labels are spectroscopic ground truth;
- use of the `anom` split as proof of astrophysical anomaly discovery.

## 2. Source snapshot

- Dataset: [StarEmbed/ZTF_40k](https://huggingface.co/datasets/StarEmbed/ZTF_40k)
- Paper: [arXiv:2510.06200](https://arxiv.org/abs/2510.06200)
- Publisher-declared license: MIT
- Snapshot: 2026-05 dataset snapshot
- Immutable revision: `33046797fb619f93a991aa4e38a9dc36f27e2d24`
- Source labels: Catalina Surveys Periodic Variable Star Catalog (CSDR1)
- Label limitation: catalogue labels, not per-object spectroscopic confirmations.

### File hashes

| Split file | Bytes | SHA-256 |
|---|---:|---|
| `train-00000-of-00002.parquet` | 190,160,980 | `6a84a4fe8706fa6cff2a908a2b3a0a89bab6e7d564fb53ebd56491757a8746bc` |
| `train-00001-of-00002.parquet` | 189,528,643 | `73cdd608cc3c8e102817317e51fc079fff52de6f46bdcd0ed9a3a4e708cd672d` |
| `validation-00000-of-00001.parquet` | 55,402,738 | `7652e00b09babff33f7a0ebcd3294e4854963b59f0c0d533115300c2aee64726` |
| `test-00000-of-00001.parquet` | 107,760,087 | `4ef77d676d399f8ceb2d6ab9caa652206309e590ebf7196f4477443fb8fe7d2c` |
| `anom-00000-of-00001.parquet` | 15,099,023 | `716f053acf17ff7697ec07fc886d75bc1440545f3c84459373541b566a0c83b1` |

## 3. Required cohort controls

The experiment must:
1. Preserve the publisher's train, validation, test and anomaly splits.
2. Exclude every occurrence of duplicate or cross-split source IDs.
3. Require both g and r bands.
4. Drop individual observations with non-finite magnitude, non-finite time, or non-positive uncertainty.
5. Require at least 32 valid observations across g and r.
6. Require valid period metadata, coordinates and one of the seven published in-distribution classes.
7. Use the published period only as a diagnostic reference. Do not use it as a model feature.
8. Use no i-band observations.
9. Keep the feature schema source-specific. Do not map source MJD directly to DR24 HMJD.
10. Record all exclusions, split counts, hashes, feature definitions, software versions and random seeds.

The previous source audit found 42,585 publisher rows and 42,583 unique source IDs. A curated candidate retained 40,955 rows after the stated exclusions. The training workflow must re-run these checks from the pinned bytes. It must not trust the prior summary alone.

## 4. Known provenance limitation

The paper and dataset card describe ZTF DR23. The public project repository also contains `src/datasets/ZTF/query_csdr1_from_ztf.py`, which queries a DR14 HATS source. The public repository does not establish whether that script is an old exploratory path or the actual generator for the released Parquet files.

Therefore:
- this experiment is a benchmark on the exact published StarEmbed snapshot;
- it is not a DR24 training or transfer experiment;
- the DR14/DR23 lineage question remains open;
- source qualification must not be marked PASS until the lineage is clarified.

The dataset time field is `mjd`, described as exposure-start time. Its time scale and heliocentric correction are not established. Do not convert it to DR24 `hmjd` or mix the two time bases.

## 5. Compute decision

Use CPU execution for this benchmark. XGBoost and LightGBM operate on a compact engineered feature table. The expected dataset size does not justify a 96 GB GPU, a neural-network framework, or a Fortran implementation.

Use Python, NumPy, SciPy, Astropy, scikit-learn, XGBoost and LightGBM. Keep optional explainability tools in the research environment only. Reconsider GPU use only if a measured benchmark shows a real bottleneck or a validated deep-learning method becomes necessary.

## 6. Promotion gate

The workflow may produce research evidence. It must not promote a model or change product defaults. Promotion requires:
- source lineage clarification;
- reviewed taxonomy and label limitations;
- independent test evidence;
- calibration and abstention evidence;
- SHAP sanity and stability checks;
- separate astrophysical anomaly evidence;
- a documented Project Owner decision for production use.

A successful CI run is not scientific acceptance.
