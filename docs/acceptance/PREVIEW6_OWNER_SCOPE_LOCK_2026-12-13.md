# Preview 6 owner scope lock — 2026-12-13

- Authority: Project Owner
- Controlling acceptance source: the unchanged 10-page Park worksheet AP-02-140503
- Interpretation: worksheet §2-10 explicitly requires scientific revalidation of the discrepancy between the reconstructed CPVS candidate set and the published CPVS reference until its cause is determined. This remains an open scientific-completion commitment under Issue #170. It is tracked separately from WKS-01–WKS-15 and from the DR24 product-validation path. The submitted worksheet itself remains unchanged.
- Internal traceability: WKS-01–WKS-15
- Delivery: installable Windows application with exact-release evidence

## Binding decision

Worksheet §2-10 explicitly names the discrepancy between the reconstructed CPVS candidate set and the published CPVS reference as a scientific revalidation item to be followed until its cause is determined. This is an active worksheet-level scientific-completion commitment. Track it under [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170), separately from the WKS-01–WKS-15 product traceability aliases and the DR24 product-validation path. Do not silently map it to one of the 15 WKS items without an approved crosswalk. Its root cause remains NOT_PROVEN.

Do not import CPVS candidates into the Preview 6 training cohort, do not change production selectors or filtering rules, and do not treat archived CPVS scripts as approved production adapters. Continue the investigation from retained, hash-verified artifacts and source-backed diagnostics. Reverify historical counts before presenting them as current. Root cause remains NOT_PROVEN.

The CPVS investigation is not a DR24 product-function gate, training input, production-selector rule, or WKS-01–WKS-15 denominator. However, it is an explicit §2-10 worksheet scientific-revalidation commitment. It must remain visible in overall scientific readiness, the project risk register, and final handover until the cause is established. Engineering work on independent product components may proceed in parallel, but the unresolved issue must not be reported as complete or hidden from the Project Owner or Park.

Historical artifacts and old adapters remain archived for traceability. The separate Issue #170 investigation remains active.

## Acceptance boundary

- AP-02-140503 is the only acceptance basis. WKS identifiers are internal traceability aliases, not text printed in the submitted worksheet.
- WKS-01–WKS-13 and WKS-15 require working product behavior and inspectable evidence tied to the exact release commit.
- WKS-14 is a documentary crosswalk to the four submitted phases, their durations, budgets, outputs, and actual deviations. Do not invent dates or fill the blank month grid.
- WKS-02 still requires a lawful, pinned, traceable labelled dataset, explicit label provenance, source identity handling, and leakage-safe splits. CPVS is not an approved WKS-02 cohort and does not replace these requirements.
- Preserve the frozen v0.2.0 baseline, published Preview 5, and the Preview 5.5 release artifact. This Owner directive authorizes removal of only the retired dashboard panel from the unreleased Preview 6 branch; no broader UI/UX redesign is included. Do not weaken scientific criteria or claim unsupported results.
- A skipped or unrun check is NOT RUN / NOT VERIFIED, never PASS.
- Preview 6 remains NO-GO until all applicable worksheet claims pass with exact-release evidence and the clean Windows owner test is recorded.

This decision supersedes older notes that either treated CPVS as a DR24 product-function gate or retired it completely. The §2-10 scientific-revalidation commitment remains active until the root cause is established. Issue #170 remains OPEN.
