# ZTF Classifier — Six-Month Worksheet Delivery Schedule

- Worksheet: AP-02-140503
- Prepared: 2026-12-03
- Basis: Sections 4-1 and 4-2 of the submitted Park acceptance worksheet
- Status: **Planning baseline prepared; owner approval and calendar start date pending**
- Schedule length: **6 months**
- Sequencing: **Sequential phase gates**. A phase may begin only when its required inputs from the previous phase are accepted. Documentation and UI work may proceed in parallel when they do not depend on unvalidated scientific outputs.

## 1. Schedule

| Phase | Worksheet scope | Duration | Planned window | Dependency | Exit deliverables |
|---|---|---:|---|---|---|
| 1 | Infrastructure, data and feature engineering | 2 months | Month 1–2 | Project start | Development environment; pinned DR24 data access; approved labelled subset and provenance; QC policy; versioned feature set; reproducible data/feature manifests |
| 2 | Main model (XGBoost / LightGBM) | 1 month | Month 3 | Phase 1 data and feature contracts accepted | Reproducible training runs; model-family comparison; object/source-aware splits; model artifacts; per-class metrics; initial evaluation report |
| 3 | Uncertainty, anomaly detection and validation | 2 months | Month 4–5 | Phase 2 model and held-out data accepted | Calibrated confidence and uncertainty; abstention policy; separate anomaly method; SHAP explanations; independent leakage-aware evaluation; scientific limitations report |
| 4 | Dashboard, documentation and commercialization preparation | 1 month | Month 6 | Accepted end-to-end scientific workflow | Integrated dashboard; GUI/API/batch parity; scientific reports and exports; user/developer documentation; release package; licensing and commercialization checklist |

## 2. Month-by-month work

| Month | Main work | Required review gate |
|---|---|---|
| 1 | Reproducible environment, DR24 acquisition, source inventory, data-rights review, provenance and raw-data contracts | Source and rights review; ingestion repeatability |
| 2 | Labelled-cohort approval, identity and ambiguity policy, QC validation, feature schema and numerical reference tests | Dataset manifest, leakage-safe split plan, QC and feature review |
| 3 | XGBoost and LightGBM training, controlled comparison, model selection and initial evaluation | Reproducible training and model-artifact review |
| 4 | Calibration, uncertainty, abstention and distinct anomaly method | Held-out calibration and anomaly-method review |
| 5 | SHAP, independent evaluation, robustness and failure-mode tests | Independent scientific evaluation review |
| 6 | Integrate accepted workflow into Windows GUI/API/batch, reports, exports, documentation and commercialization package | Clean-machine acceptance and Park demonstration rehearsal |

## 3. Current evidence-based status (2026-12-03)

| Phase | Status | Evidence available | Remaining work |
|---|---|---|---|
| 1 | **IN PROGRESS — PARTIAL** | DR24 acquisition/API smoke evidence exists; experimental QC and 56-slot feature extraction exist; Windows workbench and export foundations exist | Repeat the complete workflow on the exact release commit; validate QC and feature outputs; approve a rights-reviewed labelled cohort and reproducible splits |
| 2 | **BLOCKED — NOT STARTED** | Research audits of candidate public labelled sources exist | Approve one dataset and its rights/lineage; build the cohort; run reproducible XGBoost/LightGBM comparison |
| 3 | **BLOCKED — NOT STARTED** | Frozen v0.2 calibration components exist but are not evidence for a new DR24 model | Requires the accepted Phase 2 model and disjoint held-out data; implement and evaluate calibration, abstention, anomaly, SHAP and independent evaluation |
| 4 | **IN PROGRESS — PARTIAL** | Windows installer/GUI smoke and user documentation have been produced on hosted runners | Clean target-machine acceptance; integrate accepted scientific workflow; complete reports/exports, API parity, release notes, rights and commercialization review |

## 4. Schedule controls and deviations

1. The six-month duration and four phase durations reproduce the submitted worksheet: 2 + 1 + 2 + 1 months.
2. The worksheet does not provide a calendar start date. Month 1 therefore starts on the date approved by the project owner and the Park; no calendar dates are invented here.
3. The current repository evidence does not prove completion of Phase 1. Phase 1 remains partial.
4. Phase 2 and Phase 3 cannot be reported as complete until the labelled cohort, model and independent evaluation pass their scientific gates.
5. Phase 4 has partial engineering evidence. A hosted-runner installer test is not a substitute for clean target-machine acceptance.
6. If a phase gate fails, dependent work moves with it. The team must record the cause, impact, revised window and approving owner. The team must not shorten validation to preserve the original dates.
7. This schedule is a project planning artifact. It is not proof of work completed, funding approval, Park acceptance or commercialization authorization.

## 5. Acceptance evidence to retain

For each phase, retain the approved inputs, owner and review date, source revisions, dataset/model/schema identifiers, configuration, test logs, output hashes, limitations, deviations and approval decision. Bind final evidence to the exact release commit and release artifact hashes.

## 6. Delivery responsibilities

| Responsibility | Accountable role | Assignment status |
|---|---|---|
| Scope, budget, Park communication and final approvals | Project owner / CEO | Role identified; approval of this schedule pending |
| Data engineering, provenance and reproducible cohort | Data / scientific software engineer | Named person not recorded |
| QC and feature validation | Scientific software engineer | Named person not recorded |
| Model training, calibration, abstention and anomaly evaluation | ML engineer | Named person not recorded |
| Astronomy review and scientific interpretation | Astronomy domain reviewer | Appointment not evidenced |
| Windows application, API, batch, reports and packaging | Software engineer | Named person not recorded |
| Rights, licensing and commercialization review | Legal / commercial advisor | Appointment not evidenced |

These are required responsibilities. This table does not claim that these people have been hired or assigned.

## 7. WKS-14 acceptance checklist

- [x] Four worksheet phases and their durations mapped to the six-month plan.
- [x] Month-by-month M1–M6 allocation drafted for worksheet section 4-2.
- [x] Phase outputs, dependencies and review gates defined.
- [x] Current phase status recorded from available project evidence.
- [ ] Calendar kick-off date and month-to-calendar mapping approved by the project owner.
- [ ] Named delivery owners and astronomy/legal review appointments recorded.
- [ ] Actual milestone dates, completed outputs and deviations updated from project records.
- [ ] Project owner review and approval recorded.

## 8. Approval record

- Project owner approval: **PENDING**
- Park review / schedule acceptance: **PENDING**
- Calendar start date: **PENDING**
- Named delivery owners: **PENDING**
- Actual milestone register: **PENDING**
- Baseline revision: **2026-12-03**

**WKS-14 remains PARTIAL until the pending approval and execution records are complete.**
