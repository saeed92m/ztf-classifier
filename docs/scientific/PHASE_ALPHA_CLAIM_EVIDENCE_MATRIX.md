# Phase Alpha — Scientific Claim and Evidence Matrix

**Document ID:** ZTF-ALPHA-MTX-001  
**Status:** Initial audit matrix — open and subject to exact-head revalidation  
**Parent:** ZTF-ALPHA-SCI-001  
**Rule:** Status describes available evidence, not task completion.

## Status vocabulary

- **PASS:** the exact claim passed its declared scientific acceptance test and has inspectable evidence.
- **PARTIAL:** a bounded part passed; the full claim is not established.
- **BLOCKED:** a required prerequisite is absent or disallowed.
- **NOT_VERIFIED:** code or a proposal exists, but the required scientific evidence is absent.
- **NOT_MET:** the current method does not satisfy the claim.
- **OUT_OF_SCOPE:** explicitly excluded by the approved scope; do not silently reintroduce.

A CI job that is skipped is not a PASS. A test fixture is not external scientific evidence. A source retrieval is not a label validation. A model output is not ground truth.

## Claim matrix

| Worksheet claim | Scientific question | Audited status | Alpha work required | Minimum acceptance evidence |
|---|---|---|---|---|
| WKS-01 — DR24 ingestion | Are source-native observations retrieved completely and interpreted correctly? | PARTIAL | Pin source release/query/schema; verify object and epoch identity; preserve raw payload; audit retrieval completeness, missingness and source failures | Exact source/query manifest, object and payload hashes, source-native identifiers, reproducible retrieval report, failure and missing-record ledger |
| WKS-02 — labelled data and provenance | Are labels valid for the stated scientific target and legally usable? | BLOCKED | Qualify StarEmbed and LEAVES separately; reconcile source lineage, rights, taxonomy, duplicates and label semantics; keep ALeRCE as reference lane | Approved source and rights decision, exact revision/hashes, taxonomy, label provenance, exclusions, ambiguity ledger and independent source review |
| WKS-03 — preprocessing and QC | Do QC rules reject invalid measurements without creating unacceptable scientific selection bias? | PARTIAL | Validate DR24 flag semantics; compare strict and permissive policies; study missingness, cadence, calibration and class-dependent exclusions | Raw-preserving audit, QC policy version, per-reason counts, sensitivity report, numerical edge tests and selection-bias analysis |
| WKS-04 — feature engineering | Are features mathematically correct, reproducible and appropriate for the declared observation regime? | PARTIAL | Validate frozen 42-feature baseline and experimental 56-slot DR24 schema independently; check units, cutoffs, eligibility and numerical stability | Feature definitions, source columns, units, reference implementation/fixtures, temporal leakage audit, output hashes and per-feature validation report |
| WKS-05 — XGBoost/LightGBM | Do models generalize on an approved labelled cohort under a fair experiment? | BLOCKED | Approve labelled cohort first; register split and search protocol; compare both models on identical inputs and tuning budget | Approved cohort, split hashes, leakage report, model hashes, class-wise metrics, confidence intervals and independent test report |
| WKS-06 — calibration and uncertainty | Do predicted probabilities and uncertainty estimates correspond to observed outcomes? | NOT_VERIFIED for Preview 6 | Separate calibration from test data; measure class-wise and subgroup calibration; evaluate under temporal/source shift | Locked calibration split, reliability diagrams, Brier/log-loss, calibration uncertainty and shift analysis |
| WKS-07 — abstention | Can the system safely reject predictions when evidence is insufficient? | NOT_VERIFIED end-to-end | Predeclare abstention rule; measure accepted-prediction risk against coverage; test sparse, noisy, missing-band and OOD inputs | Versioned policy, coverage-risk curves, per-class results, failure cases and independent test evidence |
| WKS-08 — anomaly detection | Does a distinct method identify scientifically meaningful anomalies rather than merely unfamiliar inputs? | NOT_MET | Define anomaly hypothesis and evaluation population; compare statistical baselines and candidate methods; quantify false-positive burden; require follow-up evidence | Distinct anomaly method, labelled/expert-reviewed evaluation, false-positive analysis, robustness study and case-level evidence |
| WKS-09 — explainability/SHAP | Are explanations faithful, stable and correctly limited to model behavior? | NOT_VERIFIED | Evaluate exact accepted model/schema; run sanity, additivity, perturbation and stability checks; inspect correlated features | Reproducible SHAP artifacts, sanity/stability reports, subgroup analysis and interpretation limits |
| WKS-10 — independent evaluation | Does performance hold on objects and observations not used in training, selection or calibration? | NOT_VERIFIED | Use object-grouped, temporal and source/survey holdouts; assess label quality and population shift | Locked independent cohort, group/time leakage report, per-class metrics, confidence intervals and reproducible report |

## Cross-cutting scientific controls

| Control | Required for | Acceptance evidence |
|---|---|---|
| Baseline immutability | WKS-04 to WKS-10 | Hash-verified v0.2.0 dataset, feature schema, model identity and class order; no mutation |
| Label ontology | WKS-02, WKS-05, WKS-10 | Versioned taxonomy and explicit mapping states; no forced class mapping |
| Physical-source identity | WKS-01, WKS-02, WKS-05, WKS-10 | Source IDs, identity groups, match ambiguity and object-level split manifest |
| Temporal causality | WKS-03, WKS-04, WKS-05, WKS-10 | Cutoff-aware feature audit and future-observation leakage report |
| Selection bias | WKS-02, WKS-03, WKS-05, WKS-10 | Inclusion/exclusion ledger and source/class/cadence subgroup analysis |
| Reproducibility | All scientific claims | Commit, environment, source hashes, configs, seeds, manifests, outputs and command logs |
| Independent challenge | All final claims | Red-team report and explicit disposition of every objection |

## Phase boundary

WKS-01 through WKS-10 contain the primary scientific evidence path. Engineering work may be needed to make these tests executable, but it must remain limited to scientific evidence generation during Alpha.

WKS-11 through WKS-13 and WKS-15 are primarily product/engineering acceptance claims and are assigned to Phase Beta, except that their scientific input/output contracts must be defined during Alpha.

WKS-14 is documentary traceability to the original worksheet. It is not a scientific software feature and does not authorize a new internal execution calendar.

## Immediate blockers

1. No labelled Preview 6 cohort is approved.
2. StarEmbed source lineage and upstream rights are unresolved; raw split overlap must remain visible separately from any group-safe derivative.
3. LEAVES source-component rights, label conflicts, identifier quality and taxonomy require resolution.
4. Legacy v0.2.0 production-weight authentication remains unresolved but is explicitly deferred until after Preview 6 by Issue #282; it is not an Alpha acceptance gate unless the Project Owner reopens that scope. Preserve the limitation and do not substitute the lab-smoke artifact.
5. DR24 QC policies are diagnostic, not production-approved.
6. The DR24-native feature schema has not been independently validated as a model input.
7. No Preview 6 independent model evaluation is established.
8. Calibration, abstention, anomaly and SHAP evidence is incomplete or absent.

## Prohibited shortcuts

- Do not train on unapproved labels.
- Do not promote ALeRCE outputs to ground truth.
- Do not merge source taxonomies to increase sample count.
- Do not use random row splits when object identity or repeated observations can cross splits.
- Do not select thresholds on the final test set.
- Do not use OOD as a synonym for astrophysical anomaly.
- Do not call SHAP a causal explanation.
- Do not call skipped source-backed jobs successful validation.
- Do not change the v0.2.0 baseline to make a new data source fit.

## Review record

This matrix is a role-based 16-specialty internal review plan. It is not a record of external expert participation. A role-based internal reviewer must challenge each claim and link evidence before a status changes. The Project Owner records the disposition. External specialist sign-off is not a prerequisite for delivery of the Preview 6 laboratory prototype; external review may follow prototype delivery.


## Source qualification update — 2026-12-03

See [Phase Alpha Scientific Source Qualification Register](PHASE_ALPHA_SOURCE_QUALIFICATION_REGISTER.md) for the detailed source findings and acceptance gates.

Newly verified external-source constraints:
- DR24 mixes Public and Private Survey epochs. All i-band epochs in DR24 are from Private Survey time.
- Objects Table collapsed metrics can include unreleased epochs; `nobsrel` and `ngoodobsrel` describe released epochs. The public lightcurve population must not be inferred from all-program counts.
- DR24 `hmjd` is heliocentric-based and exposure-midpoint; `mag` assumes g-r=0 in AB; `magerr` excludes zeropoint/systematic uncertainty; `catflags` must remain bit-aware.
- The Objects Table is reference-image seeded and is not a complete single-epoch transient catalogue.
- StarEmbed is a seven-class periodic-variable benchmark candidate. Its held-out `anom` split is a known-class OOD experiment, not evidence of generic astrophysical anomaly discovery. Source lineage and exact upstream reuse terms remain open.
- LEAVES is a multi-survey dataset (ASAS-SN, Gaia DR3 and ZTF DR2), not raw DR24. Its CC BY 4.0 landing-page statement does not by itself resolve every upstream component's rights; Gaia DR3 variability-classifier results display CC BY-NC 3.0 IGO. Component-level rights review is required.

These findings refine the source plan. They do not change any claim to PASS. WKS-01 remains PARTIAL, WKS-02 and WKS-05 remain BLOCKED, and WKS-03/WKS-04 remain PARTIAL until project-native source-backed evidence is generated and reviewed.


## Source-backed evidence reassessment — 2026-12-05

Review record: [Phase Alpha Think-Tank Decision Review](PHASE_ALPHA_THINK_TANK_DECISION_REVIEW_2026-12-05.md).

Workflow `47499531414` completed all four jobs on main commit `56f502f70e82eaa03c36dc8fa58c643a27da4917`. The run verified bounded retrieval and manifest checks for:
- 150 unique DR24 Objects Table OIDs;
- 150 live ALeRCE classifier outputs;
- the pinned frozen ALeRCE archive hash and expected member names;
- source endpoint reachability and contract/lifecycle checks.

This evidence does not qualify a labelled cohort.

Important limitations discovered:
- The DR24 sample used lexicographic OID selection. All 150 records were in one HATS spatial partition (`Norder=3, Npix=257`). It is a connectivity/schema smoke only.
- The live ALeRCE sample contains eight predicted classes and two classifier-version values. It is reference output, not ground truth.
- The frozen archive manifest verifies the archive hash and expected file names. The workflow artifact did not include the full archive for a new row-level audit.
- The current DR24 acquisition smoke retrieved Objects Table metadata, not the full HATS light-curve arrays.

**Status decision:** WKS-01 remains PARTIAL. WKS-02 remains BLOCKED. WKS-05 remains BLOCKED. WKS-10 remains NOT_VERIFIED. No model training or independent scientific validation is established.

### New source-lane decisions

- Gaia DR4 `vari_classifier_result`: conditional non-commercial weak-label/candidate-prioritisation lane only; supervised scores are not independent truth; CC BY-NC 3.0 IGO.
- BTS/TNS: prioritised candidate for a spectroscopic transient-only independent reference lane; exact snapshot, rights, source identity and selection effects still require qualification.
- OGLE: conditional variable-star research lane; inspected Atlas terms restrict use to non-commercial scientific or educational activities.
- PLAsTiCC: approved for `SIMULATION_ONLY` software/method tests under its CC BY 4.0 dataset record; not real ZTF validation.

No new status is PASS. The source register and review document contain the detailed acceptance conditions.
