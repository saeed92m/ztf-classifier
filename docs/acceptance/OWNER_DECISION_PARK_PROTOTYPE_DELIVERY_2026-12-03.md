# Project Owner Decision — Park Prototype Delivery

- Decision date: 2026-12-03
- Controlling acceptance source: submitted Park worksheet AP-02-140503
- Status: **BINDING OWNER DECISION**
- Delivery objective: a real, installable, runnable and assessable experimental prototype that fulfils every software capability claimed in the submitted worksheet.

## 1. Current objective

The immediate objective is to make every software claim in AP-02-140503 true in the working product. Each claimed capability must be implemented, integrated into the user workflow, executable with real and eligible inputs, tested, and supported by inspectable evidence.

A feature name in the UI, a design mock, a notebook detached from the application, a fixture-only test, generated output, documentation, or a green CI run does not prove that the capability works.

## 2. Six-month internal schedule withdrawn

The later six-month internal execution schedule is withdrawn. It is no longer the project execution calendar, delivery deadline, prioritisation framework, or progress-measurement basis.

Do not treat the six-month schedule integration branch or its release-payload packaging as an active delivery requirement.

This decision does not rewrite the submitted worksheet. Preserve the original worksheet unchanged. If the submitted form contains phase durations or a six-month planning table, retain it as part of the submitted record. Do not turn the later internal schedule into a new deadline or an additional product acceptance gate.

WKS-14, if retained in the traceability matrix because it maps to a planning statement in the submitted form, must be treated as a documentary claim. It is not a software feature and must not displace implementation of the actual software capabilities.

## 3. Prototype acceptance rule

For every software claim, record:

1. The exact worksheet statement and its traceability ID.
2. The implemented application component and user-visible execution path.
3. The real input data, source, licence/rights status and provenance.
4. The model, method, schema and configuration versions, where applicable.
5. Unit, integration, scientific and end-to-end tests appropriate to the claim.
6. A reproducible output, logs, hashes and limitations.
7. The exact code revision and packaged application revision used for the demonstration.

Use separate states: **NOT IMPLEMENTED**, **IMPLEMENTED**, **INTEGRATED**, **TESTED**, **EVIDENCE REVIEWED**, and **BLOCKED**. Do not collapse these states into a single completion flag.

## 4. Scope of the prototype

Implement the software capabilities that the submitted worksheet claims. The acceptance target includes the relevant data acquisition and provenance, labelled data, preprocessing and QC, feature engineering, model training/comparison and classification, calibrated confidence and uncertainty, abstention, a distinct anomaly method, explainability, independent evaluation, installable application/dashboard, API, batch processing, reports and exports.

The exact worksheet wording controls. This list is a traceability aid, not permission to add unclaimed scope or to represent unavailable functionality as complete.

## 5. Delivery standard

The Park reviewer must be able to install and launch the prototype on the agreed target environment and execute the claimed workflows. The application must show real results and clear failure/limitation states. The handover must include the installer, user instructions, demonstration procedure, evidence package, data/model provenance and known limitations.

No scientific claim is accepted without appropriate scientific evidence. No capability is marked PASS merely because the software builds or its automated workflow is green.

## 6. After Park delivery

After the prototype is delivered and the Park's evaluation result is recorded, continue development toward the long-term product vision. Expand the platform in a controlled way, based on user feedback, scientific evidence and the agreed product strategy.

The long-term vision is the post-delivery development direction. It must not be confused with the current prototype scope.

## 7. Governance

- The submitted worksheet is the controlling acceptance source.
- This owner decision supersedes the later internal six-month execution schedule.
- Preserve historical documents and evidence; mark superseded plans as inactive instead of silently deleting them.
- Do not merge, publish or release a package that presents unimplemented claims as working capabilities.
- Any change to the prototype scope requires a new explicit owner decision.

