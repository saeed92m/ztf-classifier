# Preview 6 Release Scope Decision — 2026-12-01

> **Current owner direction — 2026-12-02:** The Phase 1-only release profile below is superseded as the final Preview 6 acceptance target. Preview 6 must demonstrate the full functional and technical claims in worksheet AP-02-140503 (WKS-01–WKS-15) in the installed Windows application. See [the full worksheet acceptance target](PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md). This historical decision and its exact evidence are retained for traceability; they must not be used to claim that the full worksheet has been met. Publication remains NO-GO until the new target passes.

## Decision

Preview 6 is scoped as a **Phase 1 experimental DR24 feature-analysis demonstrator**.

It is not a validated classifier release. The product will claim only the implemented and testable functions listed below. Capabilities that are not implemented or validated remain in the development plan. They must not appear as completed product functions.

This interpretation follows the official AP-02-140503 worksheet, Section 2-10. That section states that capabilities that are not implemented or validated must remain in the development plan and must not be presented as validated results.

## Review method

A 16-seat, role-based review was conducted using the ZTF Classifier Think Tank charter and the current acceptance evidence. The review covered astronomy, ZTF data, data provenance, time-series analysis, machine learning, statistics, scientific validation, software architecture, API engineering, desktop engineering, QA, security, UX, documentation, release engineering, and commercialization.

**Review limitation:** this was a simulated role-based review. It was not a live meeting and it is not external expert approval.

The review reached one consistent conclusion: do not delay a useful Phase 1 demonstrator to imply that future model capabilities are already complete. Do not weaken the acceptance criteria for any capability that Preview 6 actually claims.

## Preview 6 claims

The following worksheet mappings are in scope for this release. Each must have exact-release-commit evidence before publication.

| WKS | Preview 6 claim |
|---|---|
| WKS-01 | Bounded retrieval of public ZTF DR24 light curves with source and payload provenance |
| WKS-03 | Experimental preprocessing and documented quality-control policies |
| WKS-04 | Versioned DR24-native feature extraction with feature-order and output hashes |
| WKS-11 | Windows desktop workbench for the bounded DR24 feature-analysis workflow |
| WKS-12 | API retrieval and bounded multi-object batch acquisition |
| WKS-13 | Raw JSON export and downloadable Markdown feature-analysis report |
| WKS-15 | User documentation, quick start, release notes, and Park demonstrator brief |

These are operational demonstrator claims. They do not establish astrophysical classification accuracy or independent scientific validation.

## Development-plan items — not claimed as complete

The following items remain in the development plan for Preview 6. Their status is not PASS.

| WKS | Reason |
|---|---|
| WKS-02 | Preview 6 does not include a labelled training cohort. The StarEmbed source audit remains separate and unresolved. No StarEmbed data is packaged or used for training in this release. |
| WKS-05 | No Preview 6 classifier is trained or invoked. |
| WKS-06 | No calibrated class probabilities or uncertainty estimates are claimed. |
| WKS-07 | No validated abstention or rejection policy is claimed. |
| WKS-08 | No scientific anomaly/OOD detection capability is claimed. |
| WKS-09 | No SHAP explanations are claimed for Preview 6. |
| WKS-10 | No independent model evaluation is claimed. |
| WKS-14 | The four-phase schedule is not complete. Preview 6 demonstrates Phase 1 functions; later phases remain planned. |

The Preview 6 DR24 path must continue to return `NOT_EVALUATED` for classification. The UI, API, report, README, and release notes must not imply that a model prediction was produced.

## Scientific and product limitations

- The DR24 feature workflow operates on one OID and its native filter at a time.
- It does not group nearby OIDs or assert physical-source identity.
- It does not apply time-system conversion or colour correction.
- The DR24 time column is HMJD, the heliocentric-based exposure-midpoint time supplied by the source.
- Feature values are experimental outputs. They are not validated class predictions.
- The live smoke is a bounded sample. It does not establish full-catalogue performance.
- The Windows install, launch, GUI smoke, and uninstall checks run on a hosted Windows runner. A separate target-machine acceptance test has not been recorded.
- The installer is unsigned and checksummed. Do not describe it as digitally signed.
- The StarEmbed dataset and its unresolved DR14/DR23 source-lineage question are outside this release. Do not bundle the dataset or a model trained from it.

## Release gate

Publication is permitted only when all of the following are true:

1. Every claimed WKS item above has PASS evidence from the exact release commit.
2. The Windows build manifest and live DR24 smoke report both identify the exact release commit.
3. CI, CodeQL, Product Scope Audit, and the DR24 Workbench UI Contract pass on that commit.
4. The Windows installer, User Manual, Quick Start, Park demonstrator brief, live smoke report, and runtime evidence manifest are checksummed.
5. The release notes state the development-plan items and all limitations above.
6. The release owner confirms Park evaluation/distribution terms and third-party rights for the files that are actually shipped.

The committed scope manifest must not contain a self-referential `source_revision` value. Exact commit binding is verified at build time using the runtime Windows build manifest, the live smoke report, and GitHub Actions run metadata. The runtime evidence manifest is generated after the build and is included in the release assets.

## Decision status

**Scoped release profile approved for implementation. Publication remains NO-GO until the release gate passes and the required owner confirmations are supplied.**


> **Superseded for final acceptance on 2026-12-02:** The Project Owner has directed that Preview 6 must demonstrate the complete functional and technical claims of AP-02-140503 in the installed Windows product. The Phase 1-only profile below is retained as historical decision context and is not the final acceptance target. See [Preview 6 — Full Park Worksheet Acceptance Target](PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md). Publication remains NO-GO until all applicable worksheet claims pass with exact-release evidence.

## Owner decision update — 2026-12-03

The Project Owner reaffirmed the full worksheet delivery target and withdrew the later internal six-month execution schedule. Preserve the submitted worksheet unchanged. Its four phases and durations remain documentary source content; the blank month allocation grid must not be filled with inferred dates. WKS-14 is not a software capability.

Preview 5.5 UI/UX has been accepted and frozen by the owner. Preview 6 remains NO-GO until all applicable worksheet claims have exact-release evidence in the installed product.

See [Owner Decision — 2026-12-03](OWNER_DECISION_PARK_PROTOTYPE_DELIVERY_2026-12-03.md) and [Preview 6 Status Review — 2026-12-03](PREVIEW6_STATUS_REVIEW_2026-12-03.md).
