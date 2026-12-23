# Preview 6 — Readiness Audit

**Audit date:** 2026-12-23  
**Reviewed main commit:** `4a84ff1bee167b410e200159e2a235fff54fa3d0`  
**Acceptance authority:** Park worksheet AP-02-140503  
**Decision:** **NO-GO** for publication and Park acceptance

## 1. Audit conclusion

The project has a substantial software foundation and useful bounded data, engineering and research evidence. The available evidence does not establish the full installed scientific workflow required by the Park worksheet.

No WKS item is promoted to final accepted PASS in this audit. Preview 6 remains unpublished. The latest published desktop pre-release is Preview 5.

This audit distinguishes merged-main evidence, draft-PR evidence, historical evidence, skipped or unrun evidence and owner decisions. A result from a draft PR is not a result from the reviewed main commit. A successful engineering workflow is not scientific validation.

## 2. Exact-head evidence

Main commit `4a84ff1bee167b410e200159e2a235fff54fa3d0` has:
- CI run 50607860065: all eight jobs PASS;
- CodeQL run 50607860016: PASS;
- Product Scope Audit run 50607859904: PASS;
- Scientific Validation run 50607859990: benchmark/lifecycle contract PASS; historical ALeRCE verification, source provenance acquisition and DR24/ALeRCE source-backed evidence jobs SKIPPED.

No current-main Windows installer or clean-machine owner acceptance was verified.

## 3. Scientific readiness findings

### Label data and source identity

- PR #441 reports successful acquisition of 150 unique ALeRCE ZTF-survey reference OIDs from current classifier v2.2.0.
- These ALeRCE internal numeric OIDs are not mapped to DR24 OIDs. Identity mapping remains NOT_ESTABLISHED.
- PR #446 is a draft diagnostic using spatially stratified DR24 HATS partitions and a positive control. Exact-head validation is queued; no confirmed mapping is claimed.
- PR #437 reports an experimental ALeRCE cohort of 123,496 labelled OIDs and 117,591 source groups. It is not an approved Preview 6 training cohort.
- The SCoPe audit method was corrected in main commit 4a84ff1. The exact-head rerun is still required before using group counts or label profiles.
- Rights, label provenance, Gaia numeric-ID fidelity, taxonomy compatibility and independent-evaluation approval remain open.

### Experimental model work

- PR #438 reports weak-label test macro-F1 0.725760 for XGBoost and 0.716618 for LightGBM.
- PR #440 reports disjoint temperature-fit and conformal partitions and SHAP raw-margin additivity passing on the experimental sample.
- These are draft-branch experimental results against catalogue-derived weak labels. They do not establish independent astrophysical accuracy or Preview 6 acceptance.
- The 142-feature experiment is not mapped to the frozen v0.2 42-feature contract.
- OOD/Isolation Forest output is exploratory and is not a validated scientific-anomaly result.
- Independent evaluation approval remains NOT_GRANTED.

### DR24 feature reproducibility

The DR24-native 56-slot feature path remains experimental. It is separate from the frozen v0.2 42-feature contract. Cross-runtime output-hash differences remain an open reproducibility issue. Do not round values or relax tolerances to force matching hashes.

## 4. Security readiness

- Issue #444 remains open for Pillow CVE-2026-137940. Portable locks still pin Pillow 13.0.0; a direct VCS build of the upstream fix failed on Linux and Windows due to missing native dependencies.
- Issue #445 remains open for LightGBM CVE-2026-92786.
- Draft PR #443 proposes LightGBM quarantine, but the full dependency audit remains blocked by Pillow and WKS-05 still requires the XGBoost/LightGBM comparison.
- The dependency audit passed in main CI run 50607860065, but this does not close the newer security issue records.

## 5. WKS summary

| Item | Status |
|---|---|
| WKS-01 | PARTIAL |
| WKS-02 | BLOCKED |
| WKS-03 | PARTIAL |
| WKS-04 | PARTIAL |
| WKS-05 | BLOCKED |
| WKS-06 | NOT VERIFIED |
| WKS-07 | NOT VERIFIED |
| WKS-08 | NOT VERIFIED |
| WKS-09 | PARTIAL |
| WKS-10 | NOT VERIFIED |
| WKS-11 | PARTIAL |
| WKS-12 | PARTIAL |
| WKS-13 | PARTIAL |
| WKS-14 | PARTIAL / DOCUMENTARY |
| WKS-15 | PARTIAL |

Detailed evidence and limits are in [Project Status & Execution Ledger — 2026-12-23](../PROJECT_STATUS_AND_EXECUTION_LEDGER_2026-12-23.md).

## 6. Scope lock

The former external catalogue-membership reconstruction research line is retired by the Project Owner. It is not part of Preview 6 readiness, acceptance, testing, reporting or release scope. Historical records remain for audit traceability only. This is a scope disposition, not a scientific resolution claim.

Preserve v0.2.0 and its 42-feature contract, Preview 5, the original worksheet and fail-closed scientific gates.

## 7. Exit conditions

Preview 6 remains NO-GO until:
1. WKS claims have reviewed exact-release evidence.
2. A lawful and scientifically approved labelled cohort and identity policy exist.
3. Model comparison, calibration, uncertainty, abstention, anomaly, SHAP and independent evaluation pass their predeclared criteria.
4. GUI, API, batch, reports and exports demonstrate the same accepted workflow.
5. Exact-release CI, security, scientific validation and Windows checks pass.
6. Clean Windows owner acceptance is recorded.
7. Park distribution terms and third-party rights are documented.

No CI result or draft PR overrides these exit conditions.


## 8. Evidence addendum — 2026-12-23 20:00 UTC

The original NO-GO decision remains unchanged. This addendum records later evidence from draft branches.

### WKS-02 / identity

- Gaia pilot run [51334255366](https://github.com/saeed92m/ztf-classifier/actions/runs/51334255366) passed on the current AOIC PR head and produced artifact `17661933638`.
- Artifact inspection found 90 ASASSN-V designations and 2,679 Gaia DR3 positional candidates. 86 designations have multiple candidates and 4 have one. The maximum candidate count for one designation is 281.
- Median separation is 20.5439 arcsec; the 90th percentile is 28.3359 arcsec within the 30-arcsec candidate-generation envelope. 640 candidates have no proper motion or RUWE.
- The artifact explicitly declares `CANDIDATES_ONLY_NOT_IDENTITY_CONFIRMED`. The candidate search does not establish physical identity or DR24 linkage.
- The current AOIC score uses scalar isotropic positional uncertainty and does not use the retrieved Gaia correlation fields. It is not a full covariance-aware identity model and remains uncalibrated.
- PR #446 exact-head Scientific Validation passed only its contract job. Its three source-backed jobs were skipped. The earlier successful source-backed run is tied to a different commit and remains a diagnostic only.
- WKS-02 remains BLOCKED; training and independent evaluation remain unapproved.

### Security

- Pillow 13.0.0 remains the latest PyPI release found. GitHub Advisory Database lists no patched version for CVE-2026-137940. The upstream fix is merged, but Pillow 13.1.0 is scheduled for 2027-01-02 and is not yet a stable package.
- LightGBM through 4.7.0 remains affected by CVE-2026-92786. Upstream PRs #7366 and #7587 remain open; the missing categorical validation requirements are not demonstrated as fixed.
- PR #436 exact-head CI passed engineering jobs but failed Dependency Audit and CI Gate on the two remaining vulnerabilities. PR #443 quarantine does not satisfy WKS-05.
- WKS-05 remains BLOCKED.

### Execution and release boundary

- No new run of the full DR24 light-curve QC workflow was found. The latest verified run remains [50170283708](https://github.com/saeed92m/ztf-classifier/actions/runs/50170283708) on an earlier code revision.
- The connected GitHub integration does not expose a workflow-dispatch action, so the owner-approved fresh run was not started from this session.
- No WKS item is promoted to final PASS. No PR was merged and no release was published.
