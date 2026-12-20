# WKS-02 — 16-Role Think-Tank Review

**Date:** 2026-12-20  
**Scope:** WKS-02 only  
**Review target:** LEAVES DR1, ASASSN-V-only candidate label cohort  
**Status:** TECHNICAL REVIEW COMPLETE; OWNER DECISION AND FINAL DR24 PILOT EVIDENCE PENDING

## Review integrity

This review applies the project's proposed 16-seat think-tank structure as a role-based technical review. It does **not** claim that 16 external specialists or human reviewers participated. Each role is assessed against the available source record, repository evidence, reproducible workflow, and explicit WKS-02 constraints.

The review does not change the frozen 15-class taxonomy, v0.2.0 baseline, or active source scope.

## Evidence baseline

- Source: LEAVES DR1, NADC DOI `10.12149/100962`.
- Label file: `LEAVES_labels_10classes.csv`.
- Pinned SHA-256: `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`.
- NADC record licence: CC BY 4.0.
- Previously audited file: 34,523,288 bytes; 1,112,515 rows; 1,100,564 unique IDs.
- Previously audited namespaces: ASASSN-V 475,303; ZTFJ 477,947; GaiaID 12,722; AP 134,592.
- ASASSN-V exclusions: 81 conflicting IDs and 409 unparseable IDs; 474,813 parseable, single-label ASASSN-V IDs remained before class-crosswalk exclusions.
- Publisher summary versus CSV: 1,112,545 versus 1,112,515 rows. The 30-row difference remains recorded. It is not silently repaired or treated as 30 missing objects.
- Current validation workflow: run `50614238692`. The source download, parser/audit tests, cohort generation and cohort validation steps have passed. The DR24 candidate-search steps are still running at the time of this review.
- Candidate cohort: only the ASASSN-V namespace. GaiaID, ZTFJ and AP/non-variable controls are excluded.
- No light-curve archive or raw astronomical data is committed to Git. The 100k-lightcurve target remains deferred until after Preview 6.

## Sixteen-role review

| # | Think-tank role | WKS-02 assessment | Result |
|---:|---|---|---|
| 1 | Chief Scientist / Principal Investigator | LEAVES can provide catalogue-derived labels for a limited subset. It does not cover the frozen 15-class taxonomy. The source must not be described as independent astrophysical truth. | PARTIAL |
| 2 | ZTF survey and data specialist | ZTFJ rows are outside the active WKS-02 cohort. DR24 is an observation source, not a label source. The bounded DR24 search can establish candidate links only. | PARTIAL |
| 3 | Variable/transient astrophysicist | EA/EW map to E; RRAB/RRC to RRL; CEP to CEP; SR/M to LPV; DSCT to DSCT. ROT remains excluded pending explicit review for Periodic-Other. | PARTIAL |
| 4 | Astronomical statistics and time-series specialist | The 81 conflicting IDs and 409 unparseable IDs are excluded in full. Bands are grouped by source ID. The 30-row publisher discrepancy remains visible. | PASS WITH RECORDED LIMITATIONS |
| 5 | Astroinformatics and big-data engineer | The official label file is hash-pinned. The cohort builder records namespace, source-class, exclusion and split evidence. The 4.08-GB light-curve collection is not downloaded for this Preview 6 scope. | PASS |
| 6 | Cross-matching and catalogue specialist | Exact ASASSN-V identifiers are the source-native grouping key. DR24 candidates are not treated as confirmed identities. Unmatched and ambiguous cases must remain in the evidence. | PARTIAL |
| 7 | Senior AI/ML scientist | The cohort is a weak-label candidate source. No model training is approved. No baseline model, feature set, class order or threshold is changed. | PASS WITH TRAINING BLOCK |
| 8 | Scientific validation and benchmark specialist | The source-native split is not independent evaluation. ALeRCE remains reference/weak-label material, not independent ground truth. | PASS WITH EVALUATION BLOCK |
| 9 | Scientific software architect | The implementation separates source audit, label crosswalk, cohort manifest, group-split manifest and DR24 candidate evidence. Each artifact has a version or hash. | PASS |
| 10 | Backend and platform engineer | The workflow builds the cohort through a reproducible command and produces machine-readable evidence. No production service or public API is changed. | PASS |
| 11 | MLOps, DevOps and infrastructure security specialist | The workflow pins the source hash, uses bounded dependencies and uploads audit evidence without uploading the source CSV. No secrets or production credentials are required. | PASS |
| 12 | QA and reliability engineer | Deterministic tests cover source parsing, hash mismatch, conflicting labels, malformed IDs, crosswalk rules, deterministic grouping and split isolation. The current workflow test step passed. | PASS |
| 13 | Scientific UX/UI specialist | Any future interface must display source provenance, catalogue-label status, exclusions and candidate-match uncertainty. It must not present these labels as confirmed truth or claim 15-class coverage. | DESIGN REQUIREMENT |
| 14 | Product manager and commercialization strategist | The source supports five candidate target classes, not the full product taxonomy. The 100k-lightcurve target is deferred. Product claims must reflect this limited scope. | PARTIAL |
| 15 | Scientific documentation and technical communications specialist | The crosswalk, owner decision record, audit report and manifests must preserve attribution, exclusions, version, hash and limitations. | PASS |
| 16 | Independent evaluator / Red Team | The principal risks are overclaiming identity, treating catalogue labels as truth, ignoring the 30-row difference, and granting training approval before rights and scope review. | BLOCK UNTIL OWNER DECISION |

## Crosswalk decision

The candidate cohort includes eight source labels mapped to five frozen project classes:

| Source label | Project class | Mapping status | Candidate cohort |
|---|---|---|---|
| EA | E | Narrower subtype | Included |
| EW | E | Narrower subtype | Included |
| RRAB | RRL | Narrower subtype | Included |
| RRC | RRL | Narrower subtype | Included |
| CEP | CEP | Direct | Included |
| SR | LPV | Narrower subtype | Included |
| M | LPV | Narrower subtype | Included |
| DSCT | DSCT | Direct | Included |
| ROT | Periodic-Other | Candidate only; review required | Excluded |
| Non-var | None | Control only | Excluded |

The GaiaID parent labels EB, LPV and RR are excluded with the GaiaID namespace. They are not used to fill the active cohort.

## Identity and leakage decision

1. Group all bands and rows with the same exact ASASSN-V source identifier.
2. Do not equate a catalogue OID with a physical source identity.
3. Treat DR24 positional results as candidate links only.
4. Do not automatically merge multiple candidates or aliases.
5. Preserve unmatched and ambiguous records.
6. The generated 80/10/10 source-native split is a candidate partition, not approval for model training or independent evaluation.
7. Cross-survey physical identity remains unresolved outside the bounded DR24 samples.

## Rights and governance decision

- The NADC record displays CC BY 4.0. Preserve attribution and record changes.
- Exclude GaiaID rows because the Gaia-derived component has upstream CC BY-NC 3.0 IGO terms.
- Exclude ZTFJ rows under the active Preview 6 scope decision.
- Exclude AP/non-variable controls from target-class training.
- The ASASSN-V-only subset remains a candidate pending the project owner's explicit rights and scope approval.
- The source-rights deep-research review is in progress. Do not treat it as complete until its cited result is available and assessed.
- No model training, public release, merge, or baseline modification is authorized by this review.

## Consolidated decision

**Technical package:** READY FOR FINAL EVIDENCE REVIEW.  
**Scientific source status:** CONDITIONAL CANDIDATE.  
**Training approval:** NOT GRANTED.  
**Independent-evaluation approval:** NOT GRANTED.  
**WKS-02 acceptance:** NOT CLOSED.

WKS-02 can close only after:

1. The current workflow finishes and its artifact is inspected.
2. The 100-object and 90-object DR24 candidate evidence is verified and its ambiguous/unmatched cases are retained.
3. The source-rights review resolves or explicitly bounds the ASASSN-V upstream terms.
4. The project owner records the ASASSN-V-only source-scope decision.
5. The final acceptance report records the exact cohort counts, split hashes, exclusion counts, workflow run, and remaining limitations.

No other workstream is in scope for this review.
