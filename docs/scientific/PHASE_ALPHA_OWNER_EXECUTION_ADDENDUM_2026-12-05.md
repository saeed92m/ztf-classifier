# Phase Alpha — Project Owner Execution Addendum

**Document ID:** ZTF-ALPHA-OWN-ADD-2026-12-05  
**Date:** 2026-12-05  
**Status:** Binding scope correction for the current Phase Alpha execution  
**Parent documents:** `PHASE_ALPHA_SCIENTIFIC_COMPLETION_PLAN.md`, `PHASE_ALPHA_CLAIM_EVIDENCE_MATRIX.md`, `PHASE_ALPHA_SOURCE_QUALIFICATION_REGISTER.md`

## 1. Authority and precedence

This addendum records the Project Owner's explicit instructions dated 2026-12-05. It supersedes earlier project wording where that wording conflicts with the decisions below.

It does not waive a concrete source licence restriction, data-protection requirement, scientific acceptance test or reproducibility requirement.

## 2. Public-source use

1. Use publicly available and free astronomical datasets for the stated non-commercial research and prototype work when the published terms support that use.
2. Do not require a separate affirmative permission artifact for every public source by default.
3. Record the source, immutable revision or release, retrieval time, URL/DOI, file list, byte sizes, checksums, source identifiers, published terms, attribution and actual intended use.
4. Fail closed when a concrete published restriction is incompatible with the intended use, source lineage cannot be identified, files are corrupt, or scientific eligibility fails.
5. Commercial use, commercial model training, paid services and redistribution remain separate decisions. Do not infer those rights from permission to conduct non-commercial research.
6. A dataset's declared licence does not automatically prove that every upstream component has the same licence. Record any unresolved upstream lineage or rights risk and limit claims accordingly.

## 3. Execution is required

The following are engineering and scientific execution tasks. They must not remain indefinitely as planning items:

- Retrieve and validate representative DR24 full light curves.
- Validate DR24 photometric, time, filter and quality-flag semantics.
- Resolve cross-catalogue identity with epoch-aware astrometry, uncertainty, proper motion where relevant, field/filter/quadrant multiplicity, crowded-field ambiguity and a traceable candidate ledger.
- Validate feature definitions and numerical behaviour.
- Train and compare eligible XGBoost and LightGBM experiments under object-level and temporal leakage controls.
- Evaluate probability calibration, uncertainty and abstention.
- Evaluate OOD detection separately from astrophysical anomaly detection.
- Run SHAP and test explanation fidelity and stability.
- Perform independent or cross-source evaluation where a qualified reference exists.
- Connect accepted scientific methods to the existing API and Preview 5.5 workbench without changing the frozen baseline.

A bounded experiment may proceed as exploratory research when its source and limitations are recorded. It must not be promoted to an approved production cohort or independent scientific validation without the required evidence.

## 4. Think-tank and external review

The 16-role think-tank framework is to be used now as an internal role-based technical review.

- Internal role-based analysis is not external human endorsement.
- External specialist sign-off is not a prerequisite for delivery of the Preview 6 laboratory prototype.
- External scientific review may follow delivery of a usable prototype.
- Internal red-team review must still challenge assumptions, identify failure modes and record unresolved risks.
- A simulated role must never be represented as a named or actual external reviewer.

Update the Alpha exit language accordingly. A12 is an internal red-team and owner disposition gate for this prototype; it is not a requirement to obtain external signatures before prototype delivery.

## 5. CPVS discrepancy is separate

The CPVS reference-membership discrepancy remains an independent scientific audit:

- Parent dataset: 781,602 input rows.
- Published reference: 730,184 unique IDs.
- Reconstructed candidates: 741,786 IDs.
- Excess candidates: 11,602.
- Previously reported missing reference IDs: zero.

These values must be reverified against current artifacts before use. The discrepancy must not block Preview 6 acceptance. It must remain open until a reproducible root cause is established. Do not weaken its validation criteria.

## 6. Acceptance-source interpretation

The exact 10-page submitted application form AP-02-140503 defines six technical process steps and four implementation phases. It does not literally define WKS-01 through WKS-10. The WKS matrix is an internal claim-to-evidence mapping.

Use the application form's actual wording for external or institutional claims. Do not describe the internal WKS matrix as a verbatim section of the form.

## 7. Current evidence snapshot

The following bounded evidence has been obtained. None of it alone closes Phase Alpha.

| Work item | Verified evidence | Current limitation |
|---|---|---|
| DR24 Objects Table | 150 unique OIDs retrieved; response SHA-256 recorded | Lexicographic sample from one HATS partition; not sky-representative; metadata only |
| Live ALeRCE | 150 unique OIDs retrieved; response hash recorded | Eight classes and mixed classifier versions; reference outputs, not ground truth |
| Frozen ALeRCE archive | Pinned MD5 and SHA-256 verified; three expected members present | Does not establish independent truth |
| DR24 full-lightcurve smoke | Five OIDs; 2,069 epoch rows; no missing OIDs; each payload row count matched catalogue `nepochs` | All five are `filterid=1`; small smoke only |
| DR24 stratified sample | A 129-OID sample is pinned from a 90-source class-stratified pilot; a full retrieval/QC workflow has been implemented | Full retrieval and QC result pending |
| Gaia DR4 identity pilot | Epoch-aware cross-match code and unit tests implemented; Gaia query running | Candidate matches are not confirmed physical identities; uncertainty covariance and source-coordinate errors remain limitations |
| StarEmbed experiment | Immutable dataset revision and five Parquet hashes pinned; group-safe split and model pipeline implemented | One source-lineage discrepancy remains; model run pending; labels are catalogue-derived and not independent truth |
| v0.2.0 baseline | Frozen 150-object/15-class/42-feature contract remains unchanged | Original model binary recovery remains deferred under issue #282 |

## 8. Scientific status rules

- A successful source download is not source qualification.
- A positional match is not confirmed physical identity.
- A model run is not independent evaluation.
- A calibration algorithm is not proof of calibrated probabilities.
- A SHAP artifact is not proof of explanation fidelity.
- An OOD score is not an astrophysical discovery.
- A green workflow is not scientific acceptance.
- A source-specific experiment does not change the 15-class v0.2.0 baseline.
- No status becomes PASS until its exact acceptance evidence is inspected and recorded.

## 9. Protected project state

- Preserve v0.2.0, its 42-feature schema, class order and historical cutoff.
- Preserve Preview 5.5 UI/UX.
- Keep scientific computation CPU-only.
- Do not commit raw astronomical observations or source datasets to Git.
- Keep data, models, manifests and derived artifacts versioned separately.
- Do not merge, release, tag or modify `main` without explicit authorization.

## 10. Execution decision

Proceed with the public-source, non-commercial research work described above. Keep all experiments on isolated branches and retain the source-specific limitations.

**Phase Alpha remains OPEN until its exit criteria are met.** This addendum authorizes execution and corrects the governance scope. It does not declare scientific completion.
