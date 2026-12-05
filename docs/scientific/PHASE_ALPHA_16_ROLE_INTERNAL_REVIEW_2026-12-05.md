# Phase Alpha — 16-Role Internal Review

**Document ID:** ZTF-ALPHA-16R-2026-12-05  
**Date:** 2026-12-05  
**Review type:** Internal, role-based technical analysis  
**Status:** Review completed; Phase Alpha remains OPEN  
**Parent:** PHASE_ALPHA_SCIENTIFIC_COMPLETION_PLAN.md

> This document applies the 16-role framework defined in the project source. It is an internal role simulation based on the available code, manifests, workflow artifacts and project records. It is not evidence that 16 people or external specialists participated. It must not be presented as external endorsement.

## 1. Evidence set reviewed

- Frozen v0.2.0 baseline contract: 150 objects, 15 classes, 42 features; historical cutoff 59447.224132. No baseline change was made.
- StarEmbed experiment: workflow 47550493219; artifact 15945303762; seven classes; 52 experimental features; pinned dataset revision 33046797fb619f93a991aa4e38a9dc36f27e2d24.
- StarEmbed artifact ZIP SHA-256: b0f8e5affbe65387b33fe269f0c6403e54c3be81403d0980c666696001028b39.
- Gaia DR4 first pilot: workflow 47549471858; 554 candidates for 41 ASAS-SN sources; 40 sources with one candidate within 1 arcsec; one source with multiple candidates.
- Gaia three-way workflow 47550860542: in progress at review time.
- DR24 five-OID full-lightcurve smoke: workflow 47548653762; 2,069 epochs; zero missing OIDs; catalogue nepochs matched; all five OIDs had filterid=1.
- DR24 129-OID batched full-lightcurve workflow 47551108668: in progress at review time.
- Existing API and desktop workbench source on main.
- Current Phase Alpha plan, source register, claim/evidence matrix and owner execution addendum.

## 2. Role-by-role findings

| # | Role | Evidence-based finding | Required action | Review status |
|---:|---|---|---|---|
| 1 | Chief Scientist / PI | The project has a clear time-domain astronomy objective. Current StarEmbed labels are catalogue labels, not independent physical truth. The seven-class experiment cannot support a 15-class scientific claim. | Keep all scientific claims bounded to the exact source, taxonomy, split and experiment. Do not call the experiment a validated astronomical classifier. | PARTIAL |
| 2 | ZTF survey-data specialist | The five-OID smoke validates connectivity and payload shape only. It contains filterid=1 only. The 129-OID full retrieval is still running. DR24 HMJD, released counts and catflags require source-native handling. | Inspect the complete 129-OID artifact; verify filter mapping, HMJD, magnitude, uncertainty, catflags and catalogue epoch counts. Then build a separate sky-stratified DR24 population sample. | PARTIAL |
| 3 | Variable/transient astrophysicist | The current benchmark is periodic-variable focused. The OOD split is not an astrophysical anomaly catalogue. No evidence supports rare-transient discovery claims. | Define the astrophysical anomaly hypothesis and a qualified evaluation population before making discovery claims. | NOT_MET |
| 4 | Astronomical statistics / time-series specialist | The experiment handles irregular g/r observations and positive uncertainties. Three seeds now show stable overall metrics on the fixed split. RRd test F1 and class-conditional conformal coverage remain weak. | Inspect cadence and magnitude bias; evaluate class-conditional calibration and conformal coverage; retain the three-seed variability report. | PARTIAL |
| 5 | Astroinformatics / big-data specialist | The DR24 workflow uses the HATS objectid index. The initial 129-OID single query was too slow and was replaced with 13 batches of at most ten OIDs. Data and model outputs remain outside Git. | Complete batch retrieval and QC; retain source, batch, missing-ID and checksum manifests. Do not infer full-survey coverage from the pilot. | PARTIAL |
| 6 | Cross-matching / catalogue specialist | Gaia DR4 produced 554 candidates for 41 sources. Forty sources have one candidate within 1 arcsec; one source has multiple candidates. The three-way pilot found 123 of 129 DR24 OID rows within 1 arcsec of a unique Gaia candidate propagated to J2000; six rows remain ambiguous for one source. These are positional candidates, not confirmed physical identities. | Complete the Gaia–ASAS-SN–DR24 positional ledger; include propagated coordinates, uncertainties, epoch semantics, crowded-field ambiguity and manual-review flags. | PARTIAL |
| 7 | AI / machine-learning scientist | Across three seeds, XGBoost Macro F1 is 0.7871 ± 0.0068 and balanced accuracy is 0.8080 ± 0.0068. LightGBM Macro F1 is 0.7829 ± 0.0025 and balanced accuracy is 0.7812 ± 0.0026. EW is 67.85% of training data. RRd remains weak. | Investigate RRd class-wise performance and conformal undercoverage. Keep the 52-feature experiment separate from v0.2.0. | PARTIAL |
| 8 | Benchmark / scientific-validation specialist | Object-level source-ID overlap was removed. Temperature, abstention and conformal roles are disjoint. Three-seed overall metrics are stable, but RRd class coverage is poor. No independent cross-survey test exists. | Complete temporal and independent cross-source holdouts. Qualify labels and taxonomy mapping. Do not use the test set for threshold selection. | BLOCKED |
| 9 | Scientific software architect | The production model registry enforces the frozen 42-feature contract and its class order. The StarEmbed model has 52 features and seven classes. Direct registration would violate the architecture contract. | If later required, add a separate experimental registry and API namespace. Do not weaken the production registry. | PASS |
| 10 | Backend / platform engineer | Main already exposes object analysis, feature extraction, prediction, batch prediction, jobs and workbench routes. No StarEmbed experimental runtime endpoint is implemented. | Keep model-serving integration separate from production inference. Define an explicit experimental input/output contract before Beta/Preview 6 integration. | NOT_VERIFIED |
| 11 | MLOps / DevOps / security specialist | Experiments run on isolated branches. Source/model artifacts are hashed and uploaded as workflow artifacts. Heavy workflows now avoid reruns for documentation-only changes. No main merge or release occurred. | Preserve workflow provenance, least-privilege permissions, artifact expiry awareness and explicit release controls. | PARTIAL |
| 12 | QA / reliability engineer | Contract tests cover cohort rules, calibration, conformal prediction, Gaia ambiguity and DR24 sample integrity. Lifecycle CI requires machine-readable cycle records. Source-backed jobs remain in progress. | Complete exact-head CI, integration tests and failure-path tests. A green contract workflow is not scientific acceptance. | PARTIAL |
| 13 | Scientific UX/UI designer | Preview 5.5 remains unchanged. The current model experiment has no integrated user-facing prediction flow. | Keep the existing workbench stable. Define a separate experimental result view only after the API contract is ready. | NOT_VERIFIED |
| 14 | Product manager | The project must deliver a usable laboratory prototype. Alpha evidence is not yet sufficient for product acceptance. External expert sign-off is not a prerequisite for prototype delivery under the Owner decision. | Keep Alpha open until scientific exit criteria pass. Prepare the Preview 6 prototype without weakening scientific gates. | PARTIAL |
| 15 | Scientific documentation / technical communication specialist | The source register, owner addendum, claim matrix and cycle records now distinguish research permission, source lineage, identity and scientific validity. The PR descriptions were updated to match current evidence. | Keep all future reports synchronized with exact-head artifacts and record limitations next to every metric. | PARTIAL |
| 16 | Independent evaluator / Red Team | Main risks are unresolved source lineage, no independent external evaluation, weak OOD separation, poor RRd class-conditional coverage, incomplete DR24 QC and unconfirmed physical identities. | Do not close Alpha. Require evidence for each blocker and record the Owner's disposition. External review may follow prototype delivery. | BLOCKED |

## 3. Cross-cutting decisions

1. **No baseline change.** The v0.2.0 42-feature, 15-class contract remains frozen.
2. **No false identity.** Gaia/DR24 positional proximity is not physical identity.
3. **No false anomaly claim.** Current OOD metrics do not establish astrophysical anomaly detection.
4. **No class-conditional conformal claim.** RRd coverage is too low.
5. **No independent-validation claim.** The StarEmbed test split is held out within one source lineage; no independent cross-survey evaluation exists.
6. **No external sign-off gate.** Internal role-based review is sufficient for this stage; external scientific review may follow a usable prototype.
7. **No CPVS coupling.** The 11,602 excess-ID discrepancy remains a separate audit and does not block Preview 6.
8. **No production registry bypass.** The 52-feature, seven-class experiment must not enter the 42-feature production registry.
9. **No release action.** No merge, tag, release or main-branch modification is approved.

## 4. Internal review outcome

**A12 internal review:** completed as a role-based internal analysis.

**Phase Alpha:** OPEN — not complete.

The evidence supports a controlled experimental model run and bounded data-acquisition pilots. It does not support an accepted training cohort, independent scientific validation, physical-source identity approval or a reliable astrophysical anomaly detector.

## 5. Required next evidence

1. Complete and inspect the 129-OID DR24 full-lightcurve QC artifact.
2. Complete and inspect the Gaia–ASAS-SN–DR24 three-way positional association.
3. Investigate RRd class-wise performance and conformal undercoverage; retain the completed three-seed comparison as experimental evidence.
4. Resolve the StarEmbed source-generation lineage and upstream rights or keep the dataset restricted to the current bounded experiment.
5. Complete an independent cross-survey evaluation with a traceable reference and explicit taxonomy crosswalk.
6. Investigate RRd class-conditional undercoverage and weak OOD performance.
7. Complete the internal owner disposition for each WKS claim.

No claim is promoted to PASS by this review.


## Post-review evidence update — three model seeds

Follow-up PR #379 completed model seeds 43 and 44. Seed 42 was already complete. The three runs share the same dataset revision, source-manifest hash, feature-schema hash, cohort counts and validation-role source-ID hashes.

- XGBoost Macro F1 mean ± SD: 0.7871 ± 0.0068.
- LightGBM Macro F1 mean ± SD: 0.7829 ± 0.0025.
- XGBoost balanced accuracy: 0.8080 ± 0.0068.
- LightGBM balanced accuracy: 0.7812 ± 0.0026.
- RRd remains weak. XGBoost mean F1 is 0.4848; LightGBM mean F1 is 0.4278.
- RRd conformal class coverage remains poor at target miscoverage 10%.
- Isolation Forest OOD ROC-AUC remains weak at 0.628–0.638.
- SHAP global-rank stability is 0.9979–0.9990 across seeds.

The full metrics and artifact hashes are in PR #379 and PHASE_ALPHA_STAREMBED_MULTI_SEED_REPORT_2026-12-05.md. This improves seed stability evidence for the fixed experiment. It does not establish independent scientific validity or close the source-lineage, DR24, physical-identity or cross-survey blockers.
