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
| 2 | ZTF survey-data specialist | The 129-OID full-lightcurve pilot completed: 52,347 epochs, 129/129 payload counts match catalogue nepochs, both g/r filters are present, and all raw HMJD/mag/magerr values are finite with positive magerr. Strict-clean retention is 87.33%; bit-15-clear retention is 89.34%. The sample is class-stratified, not sky-stratified. | Build a deterministic sky-stratified DR24 population sample. Validate feature-specific catflags semantics and measure class/cadence/magnitude selection bias on that sample. | PARTIAL |
| 3 | Variable/transient astrophysicist | The current benchmark is periodic-variable focused. The OOD split is not an astrophysical anomaly catalogue. No evidence supports rare-transient discovery claims. | Define the astrophysical anomaly hypothesis and a qualified evaluation population before making discovery claims. | NOT_MET |
| 4 | Astronomical statistics / time-series specialist | The experiment handles irregular g/r observations and positive uncertainties. Three seeds now show stable overall metrics on the fixed split. RRd test F1 and class-conditional conformal coverage remain weak. | Inspect cadence and magnitude bias; evaluate class-conditional calibration and conformal coverage; retain the three-seed variability report. | PARTIAL |
| 5 | Astroinformatics / big-data specialist | The DR24 workflow uses the HATS objectid index. Thirteen batches of at most ten OIDs completed: 129/129 OIDs returned, 52,347 epochs and no missing IDs. Data and model outputs remain outside Git. | Retain source, batch, missing-ID and checksum manifests. Build a representative sky-stratified sample and do not infer full-survey coverage from the pilot. | PARTIAL |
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

1. Build a deterministic sky-stratified DR24 population sample and repeat the raw-preserving QC analysis.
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


## Post-review evidence update — DR24 full-lightcurve QC

Workflow 47551108668 completed successfully. Artifact 15946711240; ZIP SHA-256 3da31936abe7170c442d4845a83377ad70d14e92e730825f94ff6e1f74d027f6.

- 129 OIDs from 41 sources; 52,347 epochs.
- 129/129 payload row counts match catalogue nepochs; zero missing OIDs.
- All HMJD, magnitude and magerr values are finite; all magerr values are positive.
- filterid 1 = g and filterid 2 = r; 65 g OIDs and 64 r OIDs.
- Strict-clean catflags==0 retention: 87.33%. Bit-15-clear likely-usable retention: 89.34%.
- The sample is class-stratified, not a representative sky-stratified DR24 sample. QC thresholds remain diagnostic only.

## Evidence Update — 2026-12-06

This addendum updates the 2026-12-05 role review. It does not change any gate to PASS.

### New exact repository checkpoint
- Main: `71ff2db08a21cab533a42497ad01ba257988609b`.
- Branch inventory: 423 refs across five pages.
- Pull requests: 363 total; 28 open (22 Draft), 188 merged, 147 closed without merge.
- Issues: 9 open.
- Latest GitHub Release: `desktop-v0.1.0-preview.5`. Preview 5.5 remains the Owner-accepted local UI baseline from a workflow artifact, not the latest GitHub Release.
- Main CI, CodeQL and Product Scope Audit passed. Main Scientific Validation passed only the benchmark/lifecycle contract; DR24/ALeRCE source evidence, immutable historical ALeRCE and source-provenance jobs were skipped.

### New source and acquisition evidence
- DR24 main-branch probe [47548653762](https://github.com/saeed92m/ztf-classifier/actions/runs/47548653762): 5/5 OIDs returned, 2,069 epochs, no missing OIDs; all five OIDs are g-band only. Raw HMJD/mag/magerr retained; no conversion, correction, QC filtering or normalization.
- PR #376 129-OID diagnostic: 52,347 epochs, 129/129 payload counts match catalogue `nepochs`; 41 external source IDs, 9 classes, 56 experimental feature slots. About 52.8% of feature slots are null. Thirty-three of 129 OIDs change selected epochs/features between QC policies. Sample is class-stratified, not sky-stratified; no physical identity or classification is established.
- PR #385 200-OID sky-stratified workflow [47634131903](https://github.com/saeed92m/ztf-classifier/actions/runs/47634131903) failed during full-lightcurve acquisition and uploaded no artifact. Job logs were not retrievable. The exact cause is UNKNOWN; do not infer timeout, cancellation or upstream service failure.
- Previous ALeRCE source audit artifact 16005168367: 123,496 labelled rows, 15 classes, no blank labels and no exact duplicate rows. 5,699 namespaced source-ID pairs map to multiple DR24 OIDs. Exact numeric source-ID fidelity was NOT_VERIFIED: 32,059/32,320 Gaia DR2 rows had coordinate corroboration, while 261 rows/258 tokens remained unresolved after one TAP 503 batch. Oh2015 rows were recovered, but two tokens map to multiple source-native IDs. Physical identity and training approval remain NOT_GRANTED.
- ALeRCE/DR24 positional pilot: 100/100 within 10 arcsec; 88 within 1 arcsec; 85 with multiple OIDs within 1 arcsec; 80 with multiple filter codes. This is not physical identity.
- Exact-head PR #388 run [47692714176](https://github.com/saeed92m/ztf-classifier/actions/runs/47692714176) is in progress. Its result must be inspected before source-ID fidelity status changes.

### Updated role dissent and controls
- **Chief Scientist / Astrophysicist:** reject any claim that catalogue labels or positional matches establish independent astrophysical truth.
- **ZTF Specialist / Big Data Engineer:** the 129-OID pilot proves bounded retrieval only; the 200-OID population sample has no evidence artifact.
- **Statistician / ML Scientist:** the StarEmbed three-seed comparison is useful experimental evidence, but RRd class-wise and conformal performance remain weak.
- **Cross-Match Specialist:** 123/129 Gaia positional matches are candidates; six remain ambiguous. ALeRCE exact numeric ID verification is not complete.
- **Validation Specialist / Red Team:** no accepted cohort, independent cross-survey evaluation or scientific PASS exists.
- **Software Architect:** retain 42-feature v0.2.0, 52-feature StarEmbed and 56-slot DR24 schemas as distinct contracts.
- **MLOps / QA:** a successful main workflow with skipped source-backed jobs is not scientific validation. A failed run without logs cannot be diagnosed by guess.
- **Product Manager / UX:** Phase Alpha remains first; Beta implementation waits. Preserve the accepted Preview 5.5 UI/UX.
- **Documentation Specialist:** Notion status and scope pages have been updated to the 2026-12-06 mission order. This PR remains open and unmerged.

### Independent challenge
The strongest disagreement is between experimental model usefulness and source qualification. StarEmbed can support a bounded seven-class experiment, but its source-generation lineage and upstream rights remain unresolved. It cannot be promoted to the Preview 6 training cohort. Gaia/DR24 proximity remains positional association, not physical identity. Current OOD scores do not satisfy the astrophysical anomaly claim. The 200-OID failure remains unexplained until logs or a reproducible isolated rerun are available.

**Review outcome:** Phase Alpha remains OPEN. No merge, tag, release or main-branch change is authorized by this addendum.
