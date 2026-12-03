# Preview 6 — Full Worksheet Release Scope Decision

- Decision date: 2026-12-02
- Worksheet: AP-02-140503
- Decision authority: Project owner
- Status: **FULL SCOPE APPROVED — IMPLEMENTATION AND ACCEPTANCE EVIDENCE INCOMPLETE**
- Target: Downloadable, installable Windows Preview 6 application
- This decision supersedes the Phase 1-only release profile recorded on 2026-12-01. The earlier record remains historical evidence and must not be deleted.

## 1. Decision

Preview 6 must address **all 15 worksheet claims, WKS-01 through WKS-15**.

A Phase 1-only demonstrator is not Preview 6 acceptance. A data viewer, a feature-only workflow, an installer, green CI, or a mock prediction is not sufficient.

Every functional claim must:
1. Be implemented in the installed product or its supported API/batch workflow.
2. Have an explicit acceptance test.
3. Produce inspectable evidence.
4. Be bound to the exact release commit and artifact hashes.
5. Pass review before publication.

The committed scope manifest must therefore list all 15 WKS claims as `IN_SCOPE`. It must not use a `DEVELOPMENT_PLAN` category to remove worksheet claims from Preview 6.

**IN_SCOPE is not PASS.** The release gate must block publication while any claim lacks implementation or verified evidence.

## 2. Scope

The controlling acceptance matrix is `PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md`.

The full scope includes:
- DR24 ingestion and provenance (WKS-01).
- Approved labelled data, label provenance, source association and reproducible cohort construction (WKS-02).
- Preprocessing and QC (WKS-03).
- Versioned feature extraction (WKS-04).
- XGBoost and LightGBM model training and comparison (WKS-05).
- Calibration and uncertainty (WKS-06).
- Abstention when evidence is insufficient (WKS-07).
- A distinct scientific anomaly method (WKS-08).
- Model-bound explainability, including SHAP (WKS-09).
- Independent leakage-aware evaluation (WKS-10).
- Installed Windows application and dashboard (WKS-11).
- API and batch processing (WKS-12).
- Reports and exports (WKS-13).
- Four-phase schedule and delivery evidence (WKS-14).
- Complete documentation and commercialization preparation (WKS-15).

## 3. Scientific and engineering controls

- Preserve the frozen v0.2.0 baseline and Preview 5. Do not overwrite historical artifacts.
- Any new Preview 6 model must have its own model version, feature schema, data manifest, split manifest, calibration artifact, model card and provenance.
- ALeRCE labels are catalogue-derived reference labels. They are not independent astrophysical ground truth.
- Do not train until WKS-02 source rights, label provenance, identity association and cohort acceptance pass.
- Do not use ALeRCE's 184-column feature table as the frozen v0.2 42-feature input schema. Exact-name overlap is zero.
- Do not use classifier confidence or OOD score as a substitute for a distinct scientific anomaly method.
- Do not claim calibration, abstention, SHAP or independent evaluation from unit tests or synthetic fixtures alone.
- Preserve the CPVS membership discrepancy as an explicit unresolved scientific issue in its own research track. This decision does not resolve CPVS. CPVS is not silently removed from project records and is not a Preview 6 release gate under this scope decision.
- Do not include StarEmbed as a training source until its source lineage, feature/time semantics and rights review are accepted.
- Initial distribution target is Windows and CPU-first. Do not claim macOS/Linux installer support without separate acceptance evidence.

## 4. Schedule and external approvals

The worksheet section 4-1 specifies four phases over six months:
- Phase 1: 2 months.
- Phase 2: 1 month.
- Phase 3: 2 months.
- Phase 4: 1 month.

The month-by-month schedule grid in section 4-2 is blank in the supplied worksheet. No calendar start date or phase overlap is inferred by this decision. WKS-14 remains incomplete until the schedule is populated and reviewed.

The Park evaluation/distribution terms and third-party rights confirmation remain external release gates. No publication or distribution is authorized by this scope decision.

## 5. Release gate

Preview 6 publication is **NO-GO** until:
- All 15 WKS claims have PASS evidence.
- The accepted dataset and model lineage are immutable and traceable.
- Calibration, abstention, anomaly detection, SHAP and independent evaluation pass their defined tests.
- The installed GUI, API, batch and reporting paths demonstrate the accepted scientific workflow.
- Exact-commit CI, scientific validation, security, product-scope and Windows build checks pass. Required source-backed jobs must not be skipped.
- Clean target-machine installation and the Park demonstration are recorded.
- Park evaluation/distribution terms and third-party rights are confirmed.
- All release assets and scientific artifacts have verified hashes and accurate licensing/signature statements.

No workflow success, installer build or manual override can replace a failed scientific or product acceptance gate.
