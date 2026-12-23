# ZTF Classifier — Project Status & Execution Ledger

**Snapshot date:** 2026-12-23  
**Repository:** https://github.com/saeed92m/ztf-classifier  
**Reviewed main commit:** `4a84ff1bee167b410e200159e2a235fff54fa3d0`  
**Decision:** **Preview 6 = NO-GO** for publication and Park acceptance  
**Acceptance authority:** unchanged Park worksheet AP-02-140503; WKS-01–WKS-15 are internal traceability aliases.

## 1. Executive status

The repository has a working software foundation and several bounded DR24, ALeRCE and experimental modelling investigations. It does not yet have a verified, installed end-to-end scientific product that satisfies the full worksheet.

No WKS item is recorded as finally accepted PASS in this review. This is not a percentage-based progress report. The denominator is the 15 worksheet traceability items, but a numerical completion score is not reported because the items have different evidence requirements and the final acceptance manifest has not been independently reconciled against every exact-release artifact.

The latest published software release remains v1.0.1. The latest published Windows desktop pre-release remains Preview 5. Preview 6 is not published. No Preview 6 tag, stable desktop release, or Park acceptance is claimed.

## 2. Exact repository and workflow evidence

### Main revision

- Branch: `main`
- Commit: `4a84ff1bee167b410e200159e2a235fff54fa3d0`
- Latest commit date: 2026-12-20 09:30:39 UTC
- Commit purpose: record the corrected SCoPe audit rerun method. The new record states that exact-head rerun is still required before object-group counts or label profiles can be used.

### Main workflows on the reviewed commit

| Workflow | Run | Result | Interpretation |
|---|---:|---|---|
| CI | [50607860065](https://github.com/saeed92m/ztf-classifier/actions/runs/50607860065) | PASS | Eight engineering jobs passed, including format, lint, lifecycle, test suite, runtime smoke, package build, dependency audit and CI gate. |
| CodeQL | [50607860016](https://github.com/saeed92m/ztf-classifier/actions/runs/50607860016) | PASS | CodeQL Python analysis completed. |
| Product Scope Audit | [50607859904](https://github.com/saeed92m/ztf-classifier/actions/runs/50607859904) | PASS | Product-scope contract audit completed. |
| Scientific Validation | [50607859990](https://github.com/saeed92m/ztf-classifier/actions/runs/50607859990) | PARTIAL | Benchmark/lifecycle contract job passed. Three source-backed jobs were SKIPPED. This is not scientific validation. |

A successful main CI run is engineering evidence only. The dependency audit result applies to that commit and workflow environment. It does not close the newer security findings in Issues #444 and #445.

No current-main Windows installer or clean-machine acceptance result was verified in this review. Earlier hosted Windows checks are not evidence for the 2026-12-20 main commit.

## 3. WKS acceptance status

Statuses below describe the evidence reviewed on 2026-12-23. Draft PR evidence is identified as draft evidence. It does not become merged-main or exact-release acceptance evidence.

| Item | Status | Verified position and remaining evidence |
|---|---|---|
| WKS-01 — DR24 acquisition | PARTIAL | Bounded DR24 retrieval and checkpoint-resume work exists in draft research/engineering branches. A full, accepted, installed application workflow with current exact-release evidence is not established. |
| WKS-02 — labelled data and provenance | BLOCKED | Candidate label sources and cohort builders exist. No cohort is approved for Preview 6. Source rights, label semantics, identity mapping and object-level leakage controls still need review. |
| WKS-03 — preprocessing and QC | PARTIAL | Raw acquisition and feature-level QC are separated. Experimental policies exist; a production-approved QC policy and complete acceptance evidence are absent. |
| WKS-04 — feature engineering | PARTIAL | DR24 56-slot feature output is experimental and separate from the frozen 42-feature v0.2 contract. Cross-runtime hash differences remain an open reproducibility issue. |
| WKS-05 — XGBoost/LightGBM | BLOCKED | Experimental weak-label model results exist in draft PRs. They do not satisfy the accepted-cohort comparison. LightGBM security remediation is also open. |
| WKS-06 — calibrated confidence | NOT VERIFIED | Experimental calibration work exists. It is not accepted on an approved independent cohort with predeclared criteria. |
| WKS-07 — uncertainty and abstention | NOT VERIFIED | Experimental thresholds and conformal outputs exist. Accepted coverage-risk and uncertainty evidence for the Park cohort is absent. |
| WKS-08 — anomaly detection | NOT VERIFIED | An exploratory Isolation Forest/OOD path is not a validated scientific-anomaly detector. No labelled anomaly ground truth or accepted anomaly evaluation exists. |
| WKS-09 — SHAP explainability | PARTIAL | SHAP additivity was reported as passing on a 192-row experimental weak-label sample in draft PR #440. This is not an accepted model-bound Preview 6 explanation workflow. |
| WKS-10 — independent evaluation | NOT VERIFIED | Independent evaluation approval remains NOT_GRANTED. No accepted source-disjoint evaluation chain is evidenced. |
| WKS-11 — installed desktop product | PARTIAL | Preview 5 remains the latest published desktop pre-release. Preview 6 packaging and hosted checks from earlier revisions do not establish current-main clean-machine acceptance. |
| WKS-12 — API and batch | PARTIAL | Raw DR24 API/batch components exist. A parity-verified, accepted model workflow across GUI, API and batch is not established. |
| WKS-13 — reports and exports | PARTIAL | Provenance and report/export foundations exist. Complete reports for accepted model, calibration, anomaly and independent-evaluation results are not evidenced. |
| WKS-14 — four-phase plan | PARTIAL / DOCUMENTARY | Preserve the submitted four-phase and six-month estimate. The submitted month-by-month grid is blank. Record actual outputs and deviations; do not invent dates or claim phase completion. |
| WKS-15 — documentation and commercialization | PARTIAL | User and technical documentation exist. Written Park evaluation/distribution terms and third-party rights review remain open. |

## 4. Current scientific data work

### 4.1 ALeRCE current TAP acquisition — draft PR #441

The legacy `ztf.object` and `ztf.probability` tables returned HTTP 200 with zero rows. The current populated schema is `alerce_tap`. Draft PR #441 records a successful bounded acquisition of 150 unique ZTF-survey reference OIDs from classifier `lc_classifier_BHRF_forced_phot` v2.2.0.

Evidence:
- Workflow run [50915260156](https://github.com/saeed92m/ztf-classifier/actions/runs/50915260156).
- Artifact ID: `17487621063`.
- Artifact SHA-256: `fb4f6512904a25b7695252ff568c5b0083c0bb1c2caa2ef24fea5468ed840d8b`.

The internal numeric ALeRCE OIDs have not been mapped to DR24 OIDs. `identity_mapping_to_dr24=NOT_ESTABLISHED`. The PR is Draft and is not merged.

### 4.2 Experimental ALeRCE cohort — draft PR #437

The draft cohort report records:
- 123,496 labelled OIDs in the parent labelled subset;
- 117,591 source groups;
- development split counts of 98,735 train, 12,347 validation and 12,379 internal test;
- zero cross-split source-group overlap in that reported cohort;
- 142 candidate features;
- 14 classes meeting the declared experimental support gate;
- SLSN retained in the source cohort but unsupported in the 14-class model run.

This is experimental weak-label data. It is not an approved Preview 6 training or independent-evaluation cohort. Eight unresolved Gaia DR2 numeric source-ID rows were excluded; numeric ID fidelity remains NOT_VERIFIED. The 142-feature candidate schema has no direct name overlap with the frozen 42-feature v0.2 schema. No direct mapping is claimed.

### 4.3 Experimental model evidence — draft PRs #438 and #440

Draft PR #438 reports internal-test weak-label macro-F1 of 0.725760 for XGBoost and 0.716618 for LightGBM. These metrics measure agreement with catalogue-derived weak labels. They do not measure independent astrophysical accuracy.

Draft PR #440 reports:
- disjoint temperature-fit and conformal partitions, each with 5,876 source groups;
- zero overlap between those partitions;
- SHAP raw-margin additivity passing for both models on a 192-row sample at tolerance 1e-4;
- empty conformal sets of 2.34% for XGBoost and 4.39% for LightGBM in the reported test output.

These are experimental results from a draft branch. Independent evaluation approval remains NOT_GRANTED. The models are not integrated into the Windows application and do not replace v0.2.0.

### 4.4 SCoPe audit correction — main commit 4a84ff1

The corrected audit implementation now recognizes `obj_id` as a source-group candidate and profiles all 53 exact label columns. It records that the Parquet file has no publisher split field and no per-assertion label-source field was found by schema review. It does not emit raw source IDs.

The commit explicitly requires an exact-head rerun before using group counts or label profiles. No training or independent evaluation is approved by this correction.

## 5. Security and dependency blockers

| Issue | Status | Current evidence |
|---|---|---|
| [#444 — Pillow CVE-2026-137940](https://github.com/saeed92m/ztf-classifier/issues/444) | OPEN | Portable locks still pin Pillow 13.0.0. The direct VCS pin to the upstream fix failed to build on Ubuntu and Windows due to missing native build dependencies. The temporary wheel artifacts are not a durable package source. |
| [#445 — LightGBM CVE-2026-92786](https://github.com/saeed92m/ztf-classifier/issues/445) | OPEN | LightGBM 4.7.0 remains affected in the relevant locks. Upstream parser hardening is not yet a published patched release. |
| [#443 — LightGBM quarantine](https://github.com/saeed92m/ztf-classifier/pull/443) | OPEN / DRAFT | Proposed quarantine removes LightGBM from dependency locks and experimental training. It is stacked on PR #441 and does not satisfy WKS-05. |

Do not suppress advisories or weaken dependency audit criteria. The successful dependency audit on main run 50607860065 does not close these later-reported issue records.

## 6. Open work and dependencies

- [PR #446](https://github.com/saeed92m/ztf-classifier/pull/446): spatially stratified DR24–ALeRCE matching diagnostic. Exact-head live validation is queued; identity mapping remains NOT_ESTABLISHED.
- [PR #441](https://github.com/saeed92m/ztf-classifier/pull/441): current ALeRCE TAP acquisition. Draft; acquisition passed, but DR24 identity mapping remains unverified.
- [PR #443](https://github.com/saeed92m/ztf-classifier/pull/443): LightGBM quarantine. Draft; full dependency audit remains blocked by Pillow.
- [PR #437](https://github.com/saeed92m/ztf-classifier/pull/437): experimental ALeRCE cohort.
- [PR #438](https://github.com/saeed92m/ztf-classifier/pull/438): experimental weak-label model training.
- [PR #440](https://github.com/saeed92m/ztf-classifier/pull/440): calibration partition and SHAP additivity corrections.
- [PR #436](https://github.com/saeed92m/ztf-classifier/pull/436): AOIC identity-engine and dependency-security validation; candidate generation is not identity confirmation.
- [Issue #253](https://github.com/saeed92m/ztf-classifier/issues/253): DR24 acquisition integration.
- [Issue #282](https://github.com/saeed92m/ztf-classifier/issues/282): original v0.2 production model artifact.
- [Issue #293](https://github.com/saeed92m/ztf-classifier/issues/293): distribution rights and written Park evaluation terms.
- [Issue #414](https://github.com/saeed92m/ztf-classifier/issues/414): scientific validation execution in the installed Workbench.
- [Issue #407](https://github.com/saeed92m/ztf-classifier/issues/407): DR24 feature-output hash drift and QC wording.

## 7. Protected scope and scientific baseline

- Preserve software release v1.0.1 and published Windows Preview 5.
- Preserve scientific baseline v0.2.0: 150 objects, 15 ALeRCE reference classes, 10 objects per class, 42 frozen features, historical cutoff 59447.224132, frozen class order and artifact/schema contracts.
- The original schema-1.0 production model artifact is not authenticated in the accessible repository evidence. A lab-smoke artifact is not a substitute.
- ALeRCE labels are weak/reference labels, not independent astrophysical ground truth.
- DR24-native 56-slot features and experimental 142-feature weak-label models are separate from the frozen v0.2 42-feature contract.
- The former external catalogue-membership reconstruction research line is retired by the Project Owner. It is not a Preview 6 task, blocker, gate, test dependency, report item, release item or progress denominator. Historical records remain only for audit traceability. This is a scope decision, not a claim that the historical scientific discrepancy was resolved.
- CIN, broad cross-platform packaging, GPU/NPU implementation and native-language migration remain deferred unless separately authorized.

## 8. Next controlled actions

1. Complete exact-head review of the SCoPe corrected audit and record the actual output, hashes and limitations.
2. Finish the DR24–ALeRCE spatially stratified identity diagnostic with its positive control. Keep identity mapping unestablished until the evidence supports it.
3. Resolve the Pillow and LightGBM dependency advisories with supported, reproducible cross-platform packages and regression tests.
4. Review the ALeRCE cohort's label provenance, rights, Gaia identifier fidelity, taxonomy, source groups and exclusions before any training approval.
5. Define and approve the WKS-05 comparison protocol. Do not treat the current weak-label experiment as acceptance.
6. Complete held-out calibration, abstention, anomaly, SHAP and independent evaluation only after dataset/model approval.
7. Integrate the accepted scientific path consistently across installed GUI, API, batch, reports and exports.
8. Build Preview 6 from an exact reviewed commit, verify clean Windows install and run the complete owner-controlled demonstration.
9. Record written Park evaluation/distribution terms and third-party rights review before publication.

## 9. Reporting rules

- Use PASS, PARTIAL, BLOCKED, NOT VERIFIED and NOT RUN with exact evidence.
- A skipped job is NOT RUN, never PASS.
- Separate merged-main evidence, draft-branch evidence, historical evidence and owner-reported feedback.
- Do not publish an overall percentage without a fixed, weighted acceptance denominator.
- Do not infer scientific validity from engineering CI, source reachability, model metrics on weak labels, or a successful installer build.


## 10. Evidence addendum — 2026-12-23 20:00 UTC

This addendum records evidence produced after the initial snapshot above. It does not change the reviewed main commit or promote any WKS item to final PASS.

### AOIC / Gaia candidate pilot — draft PR #436

- Exact PR head: `164cdc6eb295a8bc04429d7b02a58b0327bc92c9`.
- Gaia pilot run [51334255366](https://github.com/saeed92m/ztf-classifier/actions/runs/51334255366) passed and produced artifact `17661933638`.
- Independently inspected artifact ZIP SHA-256: `9e356b9ed59b912b428f6a39f0b98f33193769f518dca1d343a9cdd795d6fc9b`.
- The manifest covers 90 ASASSN-V designations and 2,679 Gaia DR3 positional candidates. 86/90 designations have multiple candidates; 4/90 have one. One designation has 281 candidates.
- Median separation is 20.5439 arcsec; the 90th percentile is 28.3359 arcsec, within the 30-arcsec candidate-generation envelope.
- 640/2,679 candidate rows have no proper motion or RUWE and use `astrometric_params_solved=3`.
- The manifest status is `CANDIDATES_ONLY_NOT_IDENTITY_CONFIRMED`. The 30-arcsec query is a retrieval envelope, not an acceptance radius.
- Code review found that the current AOIC score uses one scalar positional uncertainty and an isotropic 2-D Gaussian. It does not use the Gaia correlation fields returned by the candidate query or a full 5-parameter covariance. Keep this score provisional and uncalibrated. Gaia's official DR3 cross-match algorithm uses positional errors, correlations, proper motion and epoch propagation; see [Gaia DR3 cross-match algorithm](https://gea.esac.esa.int/archive/documentation/GDR3/Catalogue_consolidation/chap_crossmatch/sec_crossmatch_algorithm).
- PR #436 CI run [51334255396](https://github.com/saeed92m/ztf-classifier/actions/runs/51334255396) passed Format, Lint, Lifecycle, Test Suite, Runtime Smoke and Build. Dependency Audit and CI Gate failed. The current main and PR branch lock both pin `filelock==4.3.3`; the remaining findings are LightGBM 4.7.0 / CVE-2026-92786 and Pillow 13.0.0 / CVE-2026-137940.

### DR24–ALeRCE spatial diagnostic — draft PR #446

- Current PR head: `2fef4f6ac5ee6a71237473d0e0d3001e26d5f27b`.
- Exact-head Scientific Validation run [51292289451](https://github.com/saeed92m/ztf-classifier/actions/runs/51292289451) passed the benchmark/lifecycle contract job, but all three source-backed jobs were skipped. Exact-head source-backed validation is not complete.
- Earlier source-backed run [51278033183](https://github.com/saeed92m/ztf-classifier/actions/runs/51278033183) passed all four jobs on commit `dc232665df27c39f2572529f391e4ad413d3864c`. It used 150 DR24 objects from 150 distinct HATS partitions. The ALeRCE positive control passed. At 1 arcsec it returned 3 candidate pairs across 2 DR24 OIDs; at 2 and 3 arcsec it returned 4 pairs across 2 OIDs. One DR24 OID has three ALeRCE candidates.
- The earlier source-backed run is not on the current PR head. Its manifest retains `identity_mapping_status=NOT_ESTABLISHED`. It is a positional diagnostic, not a confirmed source-ID crosswalk.

### Security status refresh

- Pillow issue [#444](https://github.com/saeed92m/ztf-classifier/issues/444): the GitHub advisory lists versions through 13.0.0 as affected and no patched version in the database. PyPI still lists 13.0.0 as latest. The upstream fix is merged in [Pillow PR #10641](https://github.com/python-pillow/Pillow/pull/10641), but the official release-tracking issue [#10276](https://github.com/python-pillow/Pillow/issues/10276) schedules 13.1.0 for 2027-01-02. No stable fixed package is currently available.
- LightGBM issue [#445](https://github.com/saeed92m/ztf-classifier/issues/445): the official advisory [GHSA-fhjh-xqqj-cjf5](https://github.com/advisories/GHSA-fhjh-xqqj-cjf5) affects versions through 4.7.0. Upstream PRs [#7366](https://github.com/lightgbm-org/LightGBM/pull/7366) and [#7587](https://github.com/lightgbm-org/LightGBM/pull/7587) remain open. The missing categorical-index and boundary invariants are not yet demonstrated as fixed.
- Project PR #443 remains a draft quarantine proposal. It does not satisfy the required XGBoost/LightGBM comparison; WKS-05 remains BLOCKED. No advisory suppression is permitted.

### Execution boundary

The last verified full DR24 light-curve QC run remains [50170283708](https://github.com/saeed92m/ztf-classifier/actions/runs/50170283708), on commit `27fdff013fd235ae59f8d476ab444e7774ef37b8`, with artifact `17169918219`. No later run was found in the refreshed workflow history. The connected GitHub actions exposed read and rerun operations but no workflow-dispatch operation; the approved fresh run was therefore not started from this session.

No PR was merged, no release was published, and no v0.2.0 baseline artifact, feature contract, taxonomy, class order or acceptance threshold was changed. The retired CPVS catalogue-membership research line remains outside Preview 6 scope.
