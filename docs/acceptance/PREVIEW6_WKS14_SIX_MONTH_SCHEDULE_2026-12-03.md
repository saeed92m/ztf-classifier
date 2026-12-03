# WKS-14 — Six-Month Delivery Schedule

- Worksheet: AP-02-140503
- Schedule revision: 2026-12-03
- Status: **SCHEDULE DRAFTED — OWNER KICK-OFF DATE AND APPROVAL REQUIRED**
- Planning basis: worksheet section 4-1 fixes the phase durations at 2 + 1 + 2 + 1 = 6 months.
- Calendar dates: intentionally not invented. Month 1 begins on the owner-approved project restart/kick-off date.

## 1. Month-by-month schedule for worksheet section 4-2

| Month | Phase | Planned work | Exit milestone / evidence |
|---|---|---|---|
| M1 | Phase 1 — Infrastructure, data and feature engineering | Pin the DR24 retrieval contract; complete source and rights review for a labelled dataset; define identity and exclusion rules; validate raw-preserving QC; freeze the feature schema and numerical reference tests | Reproducible DR24 sample manifest; approved labelled-source decision; dataset/cohort plan; QC test report; feature schema and hashes |
| M2 | Phase 1 — Infrastructure, data and feature engineering | Build and review the reproducible labelled cohort; record source revisions, labels, exclusions and hashes; create leakage-safe object-level splits; validate feature extraction on the approved cohort | Signed-off dataset manifest and split manifest; cohort audit; feature validation report; Phase 1 gate review |
| M3 | Phase 2 — Main model (XGBoost / LightGBM) | Train both model families on the approved cohort; record environment, configuration, seeds and artifact hashes; compare class-wise performance; select a model only under predeclared criteria | Reproducible training runs; model artifacts; comparison report; confusion matrices and per-class metrics; model card draft |
| M4 | Phase 3 — Uncertainty, anomaly and validation | Fit calibration on a disjoint calibration split; define and test uncertainty and abstention; implement a distinct anomaly method; start SHAP explanations tied to the selected model | Calibration artifact and diagnostics; abstention policy and coverage-risk report; anomaly method specification and initial evaluation; SHAP implementation evidence |
| M5 | Phase 3 — Uncertainty, anomaly and validation | Complete SHAP sanity/stability tests; run independent leakage-aware evaluation; assess failure modes and limitations; freeze scientific artifacts and acceptance thresholds | Independent evaluation report; leakage audit; SHAP stability report; final model/data/feature lineage and hashes; Phase 3 gate review |
| M6 | Phase 4 — Dashboard, documentation and commercialization | Integrate the accepted workflow into the Windows application, API and batch path; verify GUI/API parity; generate scientific reports and exports; complete installation tests, documentation, licensing and commercialization preparation | Clean-machine install and end-to-end demo evidence; API/batch parity report; report/export examples; user/developer docs; release notes; rights and commercialization checklist |

## 2. Phase dependencies

The phases are planned as sequential gates. The schedule does not assume parallel execution of dependent scientific work.

1. Phase 1 must pass before model training starts. In particular, the labelled source, rights, cohort, split and feature contract must be approved.
2. Phase 2 must pass before calibration, model-bound SHAP and model-dependent evaluation are accepted.
3. Phase 3 must pass before the final scientific workflow is integrated and presented as validated in Phase 4.
4. Phase 4 may prepare documentation and UI scaffolding earlier, but final acceptance depends on the frozen outputs from Phases 1–3.

A failed gate pauses dependent work. It does not justify lowering acceptance criteria or substituting synthetic results.

## 3. Responsibility by role

| Responsibility | Accountable role | Assignment status |
|---|---|---|
| Scope, budget, Park communication and final approvals | Project owner / CEO | Role identified; named owner approval of this schedule pending |
| Data engineering, provenance and reproducible cohort | Data/Scientific Software Engineer | Person not yet recorded in the supplied team roster |
| QC and feature validation | Scientific Software Engineer | Person not yet recorded in the supplied team roster |
| Model training, calibration, abstention and anomaly evaluation | ML Engineer | Person not yet recorded in the supplied team roster |
| Astronomy review and scientific interpretation | Astronomy domain reviewer | Appointment/availability not yet evidenced |
| Windows application, API, batch, reports and packaging | Software Engineer | Person not yet recorded in the supplied team roster |
| Rights, licensing and commercialization review | Legal/commercial advisor | Appointment/engagement not yet evidenced |

Roles are responsibilities, not claims that these people have been hired or assigned.

## 4. Verified status at schedule revision

| Phase | Current status | Evidence-based note |
|---|---|---|
| Phase 1 | PARTIAL | DR24 acquisition, diagnostic QC and experimental feature extraction exist. An approved labelled training cohort and full Phase 1 gate evidence are not yet available. |
| Phase 2 | NOT STARTED | No approved cohort is available for the required reproducible XGBoost/LightGBM comparison. |
| Phase 3 | NOT STARTED | No Preview 6 model exists on which to validate calibration, abstention, model-bound explanations and independent evaluation. |
| Phase 4 | PARTIAL | Windows installer and basic GUI lifecycle evidence exist on hosted runners; target-machine acceptance, integrated scientific workflow, scientific reports and commercialization evidence remain open. |

These statuses describe the evidence reviewed on 2026-12-03. They are not completion percentages.

## 5. Schedule controls and deviations

- Total planned duration remains six months, as specified in worksheet section 4-1.
- The month allocation above fills the blank month grid in worksheet section 4-2. It is a relative schedule, not a claim that the work has already been completed.
- No calendar start date is recorded because the owner has not supplied or approved a kick-off date.
- No phase overlap is assumed for dependent scientific work.
- Any delay, scope change, phase overlap or acceptance-threshold change must be recorded with its reason, impact and owner approval.
- The schedule must be reviewed at each phase gate. Actual completion dates and deviations must be added from project records, not estimated retrospectively.

## 6. WKS-14 acceptance checklist

- [x] Four worksheet phases and their durations mapped to the six-month plan.
- [x] Month-by-month M1–M6 allocation drafted for worksheet section 4-2.
- [x] Phase outputs, dependencies and exit milestones defined.
- [x] Current phase status recorded from available project evidence.
- [ ] Calendar kick-off date and month-to-calendar mapping approved by the project owner.
- [ ] Named delivery owners and astronomy/legal review appointments recorded.
- [ ] Actual milestone dates, completed outputs and deviations updated as work proceeds.
- [ ] Owner review and approval recorded.

**WKS-14 remains PARTIAL until the outstanding owner and execution records are complete.**
