# Phase Alpha — Bounded DR24 and ALeRCE Source Evidence

**Execution:** 2026-12-08  
**Workflow:** [Scientific Validation run 48013611385](https://github.com/saeed92m/ztf-classifier/actions/runs/48013611385)  
**Execution commit:** `f1b74fd3aa38603bcaf6384cff62534c56e94afc`  
**Job:** Execute DR24 and ALeRCE source-backed evidence  
**Artifact:** `scientific-validation-external-source-evidence`, ID `16145844042`  
**Artifact ZIP SHA-256:** `226395c7c9ecf54830cdcdc33b0a230534c0f32d6cae80cbe20dbeff9ff71bb7`

## 1. DR24 Objects Table

- Source: IRSA ZTF DR24 Objects Table, HATS secondary index.
- Release date recorded by query manifest: 2026-01-22.
- Selection: deterministic lexicographic OID order, limit 150.
- Returned rows: 150.
- Unique OIDs: 150.
- Source partitions: one HATS partition.
- `ngoodobsrel = 0`: 57/150.
- `ngoodobsrel` range: 0–119.
- Response TSV SHA-256: `4cc5827cd077252ceca99af587e4091e5cb5b4e7ca00a45d0d3a07bbfaaa52c7`.
- Query manifest SHA-256: `4b0722f629c9ddc180bd42929cd567086968e172c76273631f1939070fa5fbf8`.
- Source partition manifest SHA-256: `6e3a51185fede2660bd0d0479fc85270fcb6215e50b75c6c5d781b1341122806`.
- Evidence manifest SHA-256: `7eae4bc42be86b9517ee5725d17c5abd87a7507eac7b99acf65545afe167692a`.

**Interpretation:** this is a source-backed 150-row metadata retrieval. It is not a light-curve acquisition. The lexicographic first-150 selection and single partition are not representative of the sky or the full DR24 population. The 57 zero-`ngoodobsrel` rows show that this subset cannot be treated as an eligible observation cohort without further filtering and source-level checks.

## 2. ALeRCE reference response

- Source: ALeRCE TAP, `ztf.probability`.
- Query: top 1,000 candidate rows ordered by OID, capped at 150 returned rows.
- Returned rows: 150.
- Unique OIDs: 150.
- Classes in this bounded response:
  - Periodic-Other: 53
  - E: 25
  - LPV: 23
  - YSO: 20
  - CEP: 14
  - RRL: 11
  - CV/Nova: 3
  - SNIa: 1
- Classifier version values:
  - `lc_classifier_1.1.13`: 143
  - `hierarchical_rf_1.1.0`: 7
- Response TSV SHA-256: `5ecdeff0edc52bd7ba920acdf2a28847aa0ed7826d48c15671b1c3db493b8e7d`.
- Response VOTable SHA-256: `e63a326822d6214fff58109209615997740fc9bdf816e59f848afe514d8cbb7d`.
- Query manifest SHA-256: `263ab48d31d5d475fb4ab8c1afd126ca2175b63b640fd09c8a9809d53088e7b7`.
- Evidence manifest SHA-256: `bd7ef20c56074c468a7d4ee206eb8f5042b52bcc7e67903a28fa5fa41aa36521`.

**Interpretation:** these are ALeRCE reference predictions, not independent labels. This lexicographic 150-row response does not represent the 15-class project taxonomy and is not suitable as a final evaluation cohort.

## 3. Evidence package integrity

The uploaded artifact contains eight files. The archive SHA-256 matches the workflow upload digest. The response and query hashes above match the two evidence manifests. Raw DR24 light curves were not included in this bounded query.

## 4. Decision

- DR24 source access and bounded metadata retrieval: **PASS**.
- ALeRCE reference access and bounded response retrieval: **PASS**.
- Representative cohort: **NOT ESTABLISHED**.
- Label truth: **NOT ESTABLISHED**.
- Physical identity: **NOT ESTABLISHED**.
- Training or independent test approval: **NOT GRANTED**.

This evidence proves that the source-backed acquisition path works for these bounded queries. It does not complete dataset qualification or Preview 6 scientific acceptance.
