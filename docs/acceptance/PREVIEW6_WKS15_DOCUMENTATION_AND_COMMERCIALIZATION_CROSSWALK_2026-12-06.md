# Preview 6 — WKS-15 documentation and commercialization crosswalk

- Date: 2026-12-06
- Controlling acceptance source: AP-02-140503, WKS-15
- Status: PARTIAL — existing documentation is substantial, but several documents describe Preview 5.5 or v0.2.0 only. Preview 6 documentation and commercialization preparation are not complete.
- Release decision: NO-GO

## 1. Acceptance rule

WKS-15 requires complete and truthful user/developer documentation, reproducibility records, packaging information, and a documented software-registration and commercialization preparation status.

A document does not prove that a feature works. A model card does not approve a model. A successful installer build does not establish scientific validity or distribution rights.

This crosswalk records current repository evidence and gaps. It does not authorize a release, distribution, commercial use or a software-registration claim.

## 2. Existing documentation inventory

| Required item | Current repository evidence | Scope / limitation | WKS-15 disposition |
|---|---|---|---|
| User manual | docs/desktop/User_Manual.md | Explicitly identifies Windows Preview 5.5; it documents raw DR24 inspection and experimental feature extraction, not a validated Preview 6 classifier | EXISTS — UPDATE REQUIRED |
| Quick start | docs/desktop/Quick_Start.md | Explicitly identifies Preview 5.5 and its bounded workflow | EXISTS — UPDATE REQUIRED |
| API documentation | docs/api/API_V1.md and related docs/api pages | API v1 contract exists. Exact Preview 6 GUI/API/batch parity is not established by documentation alone | EXISTS — VERIFY AGAINST ACCEPTED BUILD |
| Developer and architecture documentation | docs/architecture, docs/scientific, docs/api, docs/HANDBOOK_UPDATED_v3.1.md | Broad architecture and scientific contracts exist. Current implementation and exact-release references require refresh | EXISTS — UPDATE REQUIRED |
| Model card | docs/MODEL_CARD.md | Describes the frozen v0.2.0 benchmark/model context. No newly accepted Preview 6 model exists | EXISTS — DO NOT RECAST AS PREVIEW 6 MODEL CARD |
| Data card | docs/DATA_CARD.md | Describes the historical benchmark. The current Preview 6 labelled-source and DR24 provenance decisions require a separate versioned record | EXISTS — UPDATE REQUIRED |
| Installation | docs/INSTALLATION.md | Describes v1.0.1 and Preview 5.5. It states Preview 6 is not an official release | EXISTS — UPDATE AFTER ACCEPTANCE |
| Troubleshooting | docs/TROUBLESHOOTING.md | Contains useful support guidance, but includes dated and duplicated historical material. It requires editorial review before a Preview 6 handover | EXISTS — REVIEW REQUIRED |
| Release notes | .github/release-notes/desktop-v0.1.0-preview.6.md | Draft remains explicitly NO-GO. This PR replaces the superseded 2026-12-01 Phase 1-only scope paragraph with the controlling 2026-12-02 full worksheet target. Exact-head evidence, compatibility and release limitations still require refresh before publication | DRAFT — UPDATED; NOT APPROVED FOR RELEASE |
| Changelog | CHANGELOG.md | Latest published software entries are v1.0.1 and v1.0.0. No final Preview 6 release entry exists | UPDATE ONLY AFTER RELEASE APPROVAL |
| Documentation index | docs/DOCUMENTATION_INDEX.md | Last updated 2026-11-29. It does not yet index the new WKS-14 and WKS-15 crosswalks | UPDATE REQUIRED |

## 3. Scientific documentation boundary

The existing model and data cards describe the v0.2.0 baseline. Preserve them as historical, version-specific records.

Do not create a Preview 6 production model card until a model is trained on an approved cohort and its exact artifact, feature schema, taxonomy, training split, calibration, uncertainty, abstention, anomaly method and independent evaluation are accepted.

A future Preview 6 data card must identify:
- exact source release and revision;
- source archive and extracted-file hashes;
- licence, attribution and restrictions;
- label authority and source catalogue per record where available;
- identifier normalization and source-group policy;
- inclusion/exclusion rules and selection function;
- class taxonomy and ambiguity policy;
- split assignments and leakage controls;
- missingness, quality and known limitations.

The current ALeRCE audit is structural evidence. Source-native numeric identifier verification and physical-source identity remain under review. Do not state that the labelled cohort is approved.

## 4. Licensing and distribution status

### Software

The current pyproject metadata declares the software licence as Proprietary. A root LICENSE/LICENCE file and a separate public software licence text were not found in the current repository tree.

**Disposition:** software ownership, contributor/contractor assignments, permitted recipients, licence terms and distribution authority require owner/legal review. Do not infer an open-source licence from the public visibility of the GitHub repository.

### Data

The frozen ALeRCE Zenodo v1 record declares CC-BY-4.0. Attribution and source lineage must be retained. The exact numeric identifier checks and physical cross-match review remain outstanding.

DR24 source terms and all upstream catalogue terms must be recorded separately. A dataset-level licence does not automatically relicense every upstream catalogue or grant commercial redistribution rights.

### Distribution

The current Preview 6 release-notes draft states NO-GO. The installer is unsigned. The current hosted Windows workflow is not Park target-machine acceptance. No public Preview 6 release or commercial distribution is authorized by this document.

## 5. Commercialization and registration preparation checklist

The checklist records evidence status. An unchecked item is not complete.

| Work item | Current status | Required evidence |
|---|---|---|
| Confirm software owner and chain of title | NOT VERIFIED | Ownership record and contributor/contractor assignment review |
| Confirm proprietary licence text and permitted use | NOT COMPLETE | Approved licence/EULA and repository distribution notice |
| Generate software bill of materials (SBOM) | NOT VERIFIED | Release-specific SBOM and third-party notices |
| Review third-party package licences | PARTIAL | Automated dependency audit plus human review of obligations |
| Record data-source licences and attribution | PARTIAL | Source-specific licence register, citations and restrictions |
| Confirm commercial use and redistribution rights for each data source | NOT VERIFIED | Source-specific rights decision; no blanket assumption |
| Define target users, supported platforms and intended use | PARTIAL | Approved product scope and limitations |
| Define warranty, liability, privacy and support terms | NOT COMPLETE | Approved terms and support policy |
| Define support channel and maintenance owner | NOT COMPLETE | Named operational owner, response process and issue policy |
| Define update, rollback and user-data migration policy | PARTIAL | Versioned upgrade/rollback instructions and tested migration |
| Sign Windows installer and establish publisher identity | NOT COMPLETE | Code-signing certificate, signing pipeline and verification |
| Complete clean target-machine installation and uninstall | NOT COMPLETE | Park target-machine evidence, not only hosted runner output |
| Prepare software registration dossier | NOT STARTED | Required forms, technical description, ownership evidence, screenshots, version/hash and test records |
| Confirm commercialization model and pricing | NOT STARTED | Owner-approved business model and cost/support assumptions |
| Approve public release and distribution terms | NOT GRANTED | Written owner approval and completed release gates |

This checklist is a preparation aid. It is not legal advice and does not establish eligibility for any government or intellectual-property registration process.

## 6. Required Preview 6 documentation package

Before WKS-15 can pass, prepare a versioned documentation bundle tied to the exact accepted release commit:

1. Preview 6 user manual and quick start.
2. Installation, upgrade, rollback and uninstall guide.
3. API and batch-processing contract with GUI/API parity evidence.
4. Developer guide and architecture decision record.
5. Scientific data card for the accepted labelled and observational datasets.
6. Model card for the exact accepted model artifact.
7. Feature schema and preprocessing contract.
8. QC policy and source-provenance record.
9. Calibration, uncertainty, abstention, anomaly and explainability method notes.
10. Independent evaluation report and limitations.
11. Release notes with exact commit, workflow run IDs, test results, compatibility and known risks.
12. Support and issue-reporting instructions.
13. Software licence/EULA, third-party notices and SBOM.
14. Source-specific data-rights and attribution register.
15. Software-registration dossier and commercialization checklist.

Items 5–10 depend on scientific acceptance. Do not write them as successful capabilities before the evidence exists.

## 7. Current decision

**WKS-15: PARTIAL.** Existing v0.2.0 and Preview 5.5 documentation provides a strong foundation. It does not yet constitute a complete Preview 6 documentation and commercialization package.

**Preview 6: NO-GO.** Keep the release draft unpublished. Do not create a tag, publish an installer, or distribute the application until the applicable WKS-01 through WKS-15 claims have exact-release evidence and the required rights and product controls are approved.

## 8. Traceability

- Full worksheet acceptance target: docs/acceptance/PREVIEW6_FULL_WORKSHEET_ACCEPTANCE_TARGET_2026-12-02.md
- WKS-14 phase crosswalk: docs/acceptance/PREVIEW6_WKS14_PHASE_CROSSWALK_2026-12-06.md
- Model card: docs/MODEL_CARD.md
- Data card: docs/DATA_CARD.md
- API contract: docs/api/API_V1.md
- Current release-notes draft: .github/release-notes/desktop-v0.1.0-preview.6.md
- Software licence metadata: pyproject.toml
