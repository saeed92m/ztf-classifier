# Phase Alpha — ZTF SN Ia DR2 bounded source audit

**Audit date:** 2026-12-04  
**WKS relevance:** WKS-01 source acquisition; WKS-02 source and label provenance; WKS-10 candidate independent evaluation lane  
**Disposition:** `SOURCE_ACQUISITION_PASS`; `RIGHTS_REVIEW_BLOCKED`; `NOT_APPROVED_FOR_TRAINING_OR_FINAL_EVALUATION`

## 1. Reproducible execution

- Repository: `saeed92m/ztf-classifier`
- Audit code commit: `aa27e92ae37fc59f18abe18fc581f5cee95d69ad`
- Workflow: [Phase Alpha ZTF SN Ia DR2 Source Audit](https://github.com/saeed92m/ztf-classifier/actions/runs/47389395765)
- Workflow run: `47389395765`
- Artifact: `15868303771` (`phase-alpha-ztf-snia-dr2-audit-aa27e92ae37fc59f18abe18fc581f5cee95d69ad`)
- Artifact archive SHA-256: `2e46ed429de938c6e70a298cb7ef375bcae628e48f88bdc1baea92a8b7f3fa6e`
- Manifest SHA-256: `5a02a9f6384833344a80e78adca3196319e2584d7e5b1d877205655bc05df230`
- Metadata payload SHA-256: `00235b02cea086603fe3e6c7436ae2605e33500fc9c7b661373ac7dcd175fa9e`
- Fixed sample size: 100; random seed: 42
- Sample identifier-list SHA-256: `bb46d130b96a32bab678d9578d725b304a79ab25b73dbf9a9da1c08e34f13a8b`

The workflow acquired the metadata and downloaded all 100 selected light curves. It reported 100 downloaded and 0 failed. It stored the compact manifest as a workflow artifact. It did not store raw light curves in Git.

## 2. Source snapshot findings

The acquired metadata contained:

- 3,628 rows and 3,628 unique `ztfname` identifiers.
- 3,591 light curves reported by the release.
- 36 rows with missing `t0`.
- Raw `sn_type` counts: `snia=666`, `snia-cosmo=2800`, `snia-pec=162`.
- `lccoverage_flag` counts: 651 zero, 2,959 one, 18 missing.
- `fitquality_flag` counts: 700 zero, 2,910 one, 18 missing.

The 37-row difference between metadata targets and released light curves is recorded as a source-population distinction. This audit does not infer a light curve for a metadata-only target.

For the fixed sample, each returned light curve was parsed and hashed. The audit retained the source-native columns, including MJD, filter, flux, flux error, magnitude, magnitude error, field, quadrant, point flag, baseline indicator and baseline-correction fields.

## 3. Scientific limits

1. This is a bounded source-acquisition audit. It is not a representative sample and is not a training or final test cohort.
2. The source contains spectroscopically confirmed Type Ia supernovae. It does not provide the full project taxonomy or a balanced set of negative classes. It cannot establish full multiclass performance or a false-positive rate.
3. The audit records raw release-level and epoch-level flags. It does not validate their semantics or approve a production quality mask.
4. The audit preserves source-native MJD. It does not establish a time-scale conversion to DR24 HMJD.
5. SALT2-derived quantities are excluded from any proposed model-input contract because they are derived from the same light curves.
6. The release photometry has documented calibration limitations. It must not be presented as cosmology-grade data.
7. Public download access is confirmed. A separate licence for the underlying light-curve data, commercial ML training, redistribution and derivative use has not been verified. The Apache-2.0 licence in the `ztfcosmo` repository applies to that software repository; it is not evidence that the remote light-curve data carry the same licence.

## 4. Acceptance decision

- **WKS-01:** this bounded source-acquisition subtask passes. Full DR24 ingestion remains a separate requirement.
- **WKS-02:** not passed. The source is not approved for training until data-use rights, label semantics, exclusions and taxonomy mapping receive review.
- **WKS-10:** not passed. The source may support a future SN Ia-specific independent evaluation after rights approval, a predeclared object-level split, quality policy and source/time reconciliation. It cannot alone validate the complete project taxonomy.
- **WKS-05 through WKS-09:** no model was trained and no calibration, abstention, anomaly or SHAP claim is established by this audit.

Keep PR #362 in Draft. Do not train on this source, redistribute its light curves, or claim scientific acceptance until the rights and evaluation gates are closed.

## 5. Source references

- [ZTF SN Ia DR2 release portal](https://ztfcosmo.in2p3.fr/)
- [ZTF SN Ia DR2 data-access software repository](https://github.com/ZwickyTransientFacility/ztfcosmo)
- [Rigault et al., ZTF SN Ia DR2 data release paper](https://doi.org/10.1051/0004-6361/202450392)
- [IRSA data-use terms](https://irsa.ipac.caltech.edu/data_use_terms.html) — these terms describe data hosted by IRSA; they do not establish the licence for a separate ztfcosmo-hosted data endpoint.
