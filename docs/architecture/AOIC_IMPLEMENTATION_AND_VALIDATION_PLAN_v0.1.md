# AOIC — Astronomical Object Identity & Cross-match

**Status:** Engineering foundation implemented; scientific calibration and live catalogue integration are not complete.  
**Scope:** WKS-02, LEAVES DR1 ASASSN-V subset ↔ public ZTF DR24 g/r.

## Why the existing match is not identity

The current WKS-02 script performs a 1–10 arcsec DR24 cone search and retains candidates. It does not propagate proper motion, combine positional covariance, model local source density, inspect blends, or validate variability at the target position. A successful OID light-curve query proves only that the archive returned a light curve for that OID.

ZTF OIDs are survey/release object identifiers scoped by the ZTF catalogue construction. They are not global physical-star identifiers. One astrophysical source can have multiple OIDs across filters and overlapping fields. Never collapse OIDs by numeric similarity or assume a one-to-one mapping.

## Research findings and primary references

1. **ZTF DR24 release and archive model:** https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf
2. **ZTF explanatory supplement:** https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_explanatory_supplement.pdf
3. **ZTF light-curve API:** https://irsa.ipac.caltech.edu/docs/program_interface/ztf_lightcurve_api.html
4. **ZTF forced-photometry guide:** https://irsa.ipac.caltech.edu/data/ZTF/docs/ztf_zfps_userguide.pdf
5. **Gaia DR3 archive:** https://gea.esac.esa.int/archive/
6. **Gaia DR3 cross-match documentation:** https://gea.esac.esa.int/archive/documentation/GDR3/Data_processing/chap_cu3pre/sec_cu3pre_process/ssec_cu3pre_process_xm.html
7. **Gaia cross-identification guidance:** https://www.cosmos.esa.int/web/gaia-users/archive/combine-with-other-data
8. **Budavári & Szalay, Probabilistic Cross-Identification of Astronomical Sources:** https://arxiv.org/abs/0707.1611
9. **Sutherland & Saunders, Likelihood ratio method:** https://adsabs.harvard.edu/pdf/1992MNRAS.259..413S
10. **ASAS-SN Sky Patrol:** https://asas-sn.osu.edu/ and https://asas-sn.github.io/skypatrol/getting_started.html
11. **LEAVES DR1 paper:** https://doi.org/10.3847/1538-4365/ad33c6
12. **LEAVES DR1 data record:** https://nadc.china-vo.org/res/r100962/?lang=en

The research report identified a key provenance gap: the LEAVES paper describes multi-survey construction and label harmonization, but does not provide a complete row-level ASASSN-V ↔ ZTF DR2 ↔ Gaia DR3 identity crosswalk. Do not assume that a Gaia DR3 source_id is present for every ASASSN-V record in the LEAVES label CSV. Verify the actual schema and upstream catalogue joins before relying on Gaia as a pivot.

## Recommended association pipeline

1. Resolve each ASASSN-V designation to a versioned ASAS-SN catalogue record. Preserve the original designation exactly.
2. Where a reliable Gaia DR3 counterpart exists, propagate its astrometry from Gaia reference epoch to a representative ZTF observation epoch. Preserve the Gaia source_id, astrometric solution type, uncertainties, covariance, RUWE and match evidence.
3. Generate all DR24 candidates. Retain all OIDs and their filter, field, CCD/quadrant, reference coordinates, and release.
4. Score candidates with epoch-aware positional residuals, combined covariance, local source density, and a likelihood-ratio/Bayesian model.
5. Treat photometric consistency, variability period agreement, Gaia multiplicity/RUWE, crowding and image inspection as separate evidence channels.
6. Keep OID multiplicity. A physical-source hypothesis may link several OIDs; do not choose a single OID merely because it has the longest light curve.
7. Record PROBABLE, AMBIGUOUS, UNMATCHED or REJECTED. A score alone must never emit CONFIRMED.
8. Calibrate thresholds using independent positive controls, negative/shifted-position controls, and a held-out validation set. Report false-match and false-nonmatch rates with confidence intervals.
9. Confirm only after independent evidence review and a versioned, auditable decision. A period match is supporting evidence, not proof by itself.

## Engineering foundation in this branch

`src/ztf_classifier/domain/aoic.py` implements dependency-free primitives for:
- finite/range validation of astrometric inputs;
- fail-closed rejection when an astrometric reference epoch is unknown;
- first-order proper-motion propagation in the local tangent plane;
- RA wrap handling;
- positional residuals and combined diagonal variance;
- local-density likelihood ratios and candidate posterior ranking;
- explicit ambiguous/unmatched/rejected/probable states;
- a hard rule that the scoring engine never claims physical identity confirmation.

An input with unknown astrometric reference epoch is rejected before propagation or scoring. A J2000 designation equinox must not be used as a substitute for that epoch.

The propagation is intentionally limited. It does **not** implement parallax, perspective acceleration, full 5-parameter Gaia covariance propagation, correlated RA/Dec covariance, or binary photocentre modelling. Those are not silently approximated. High-PM, nearby, crowded, blended, binary and pole-adjacent sources require an upgraded astrometric model or manual review.

## Calibration policy

No numeric threshold in the prototype is scientifically approved. Default thresholds are engineering placeholders. They must not be used to approve a training cohort. Calibration requires a labelled control set and a held-out evaluation set, stratified by class, magnitude, Galactic latitude, proper motion, local density and multiplicity.

Do not adopt a fixed minimum coverage such as 70% as an acceptance criterion. Coverage is a descriptive result, not a substitute for identity precision.

## WKS-02 status and gates

- Source-native LEAVES grouping: existing evidence only.
- DR24 candidate search: existing bounded evidence only.
- AOIC astrometric and likelihood primitives: implemented in this branch; unknown reference epochs fail closed.
- Live ASAS-SN/Gaia/DR24 data integration: not implemented.
- Gaia pivot coverage and identity: unverified.
- Blend/forced-photometry validation: not performed.
- Threshold calibration and independent validation: not performed.
- Training approval: NOT_GRANTED.
- Independent evaluation approval: NOT_GRANTED.
- No raw astronomical data is stored in Git.
- Frozen v0.2.0 baseline and 15-class taxonomy are unchanged.

## Next implementation stages

A. Add versioned catalogue adapters for ASAS-SN, Gaia DR3 and DR24 with request limits, caching outside Git, provenance and reproducible snapshots.  
B. Implement full Gaia covariance propagation with Astropy and explicit parallax handling where needed.  
C. Extend DR24 extraction to retain OID/filter/field/CCD/RCID and coverage/quality metadata.  
D. Build control samples and calibrate LR/posterior thresholds without using the final held-out set.  
E. Run independent forced-photometry/image review on stratified samples.  
F. Produce a complete source-to-OID provenance ledger and scientific acceptance report.

Until stages A–F pass their gates, AOIC is an engineering prototype, not a validated identity resolver.
