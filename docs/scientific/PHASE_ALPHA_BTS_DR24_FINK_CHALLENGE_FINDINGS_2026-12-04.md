# Phase Alpha — BTS / DR24 / Fink Challenge Findings

**Review date:** 2026-12-04  
**Status:** Research diagnostic; not a training cohort  
**Scope:** 20 manually selected BTS/TNS transients with source-native light-curve retrieval tests

## 1. Purpose

This diagnostic tests whether two different ZTF data products can supply light curves for a fixed set of known transients:

1. ZTF DR24 light curves through the read-only SNAD API mirror.
2. ZTF alert-stream light curves through the Fink public API.

The BTS/TNS classifications are the reference labels. Fink classifier outputs were not requested or used.

The sample is manually curated from public BTS Sample Explorer search results. It is not random, complete or representative. It must not be used as a model training set.

## 2. DR24 retrieval result

Workflow run: `47226760228`  
Commit: `6f8459c089350bf8c19c416151cb72a037a2471d`  
Artifact ID: `15784640826`  
Artifact SHA-256: `3632e3496d1a2542f48e454d7d23d03148ae94d61881b168a137c89c2caef3fe`

| BTS group | Objects requested | Objects with DR24 OID candidates | Objects with peak coverage | Candidate OIDs |
|---|---:|---:|---:|---:|
| Rare / peculiar (LRN, LBV, ILRT) | 4 | 3 | 3 | 6 |
| SLSN-I | 5 | 5 | 5 | 25 |
| Common SN sample | 11 | 2 | 2 | 9 |
| **Total** | **20** | **10** | **10** | **40** |

The cone search used a one-arcsecond radius. It returned 40 OID/filter/field/quadrant records for 10 BTS objects. It returned no DR24 Objects Table candidate for the other 10 objects in this bounded sample.

### Example: SN2018don / ZTF18aajqcue

The one-arcsecond query returned nine OIDs:
- three g-band OIDs;
- three r-band OIDs;
- three i-band OIDs;
- three field/quadrant combinations.

The nine OIDs contain 6,092 strict-clean observations in total. Each returned count equals its `ngoodobs` metadata count. Each candidate is within one arcsecond of the BTS position. Each has observations within 30 days of the published BTS peak.

This is strong evidence that one physical transient can appear under multiple DR24 OIDs. It is not permission to merge those OIDs automatically.

### Important identity finding

The pipeline must preserve:
- original DR24 OID;
- filter ID;
- field ID;
- quadrant ID;
- source coordinates;
- source-native time;
- cross-match method;
- match separation;
- match ambiguity;
- source and payload hashes.

Do not use coordinate proximity alone as a physical-source merge rule. The current report marks multi-OID cases as candidates only. It does not merge them.

## 3. DR24 API semantics verified from source code

The SNAD API response field named `mjd` maps to the ZTF DR24 `lightcurve.hmjd` field in the pinned source code.

The API's v3 query applies:
- `catflags = 0`;
- `magerr > 0`.

Therefore, the API returns a strict-clean subset. It does not return the rejected epochs or the original `catflags` values.

Pinned source code:
- HMJD mapping: https://github.com/snad-space/snad-ztf-db/blob/a67532063db057990e71f309275a44435c6b92fd/scripts/insert_ztf_dr24.py
- Strict-clean filter: https://github.com/snad-space/snad-ztf-db/blob/a67532063db057990e71f309275a44435c6b92fd/app/app/v3.py

**Decision:** use this API as a secondary DR24 validation path. Keep IRSA/HATS as the source for raw epoch and QC-policy sensitivity work.

## 4. Fink alert-stream result

Workflow run: `47226177061`  
Commit: `edc90c0191b66420c6dfbb2b4857aa4bd22c23b7`  
Artifact ID: `15782454663`  
Artifact SHA-256: `7d8abe65901d6de5c6f0f9be80d342168959e8be11675563336319c96b9dde29`

| BTS group | Objects requested | Objects returned by Fink | Valid detections |
|---|---:|---:|---:|
| Rare / peculiar | 4 | 3 | 218 |
| SLSN-I | 5 | 4 | 896 |
| Common SN sample | 11 | 10 | 474 |
| **Total** | **20** | **17** | **1,588** |

The Fink response contained 5,539 alert rows, including valid detections, upper limits and bad-quality alerts. The workflow retained only compact summary evidence. It did not upload raw alert records.

The three objects not returned were:
- `ZTF19aadyppr`;
- `ZTF18ablwafp`;
- `ZTF19abxtcio`.

The returned SLSN-I alert records did not cover the published BTS peak dates. Their first returned valid detections were hundreds of days after the peak. In contrast, the DR24 cone queries found historical peak coverage for all five SLSN-I objects.

For the three returned rare/peculiar objects and the common SN objects, the alert stream generally covered the BTS peak.

**Decision:** use the Fink API as an alert-stream diagnostic and possible live-data adapter. Do not treat its response as a complete historical light curve for every object.

## 5. Combined interpretation

The two data products are complementary:

| Requirement | DR24 Objects Table / HATS | Fink alert stream |
|---|---|---|
| Historical multi-year light curves | Strong where an OID exists | Incomplete for some older objects |
| Strict-clean epochs | Available through the SNAD mirror | Valid detections tagged separately |
| Raw quality flags and policy sensitivity | Use IRSA/HATS raw payload | Alert quality tags available |
| Transients absent from reference-seeded Objects Table | May be absent | Can return alert-object light curves |
| Live candidate discovery | Not the primary path | Better suited to alert-stream workflows |

The DR24 Objects Table is not a complete transient catalogue. The project must not claim that an object-table-only pipeline covers all single-epoch transients.

## 6. Rights and use limits

- BTS/TNS metadata: public access; no explicit dataset licence was established in the explorer documentation. Clarification has been requested. No training approval.
- Fink API data: public API access; reuse and derived-model terms remain unconfirmed. Clarification has been requested. No training approval.
- DR24: public ZTF data release; this diagnostic stores no raw light curves in Git or in the workflow artifact.
- This sample is for ingestion, identity and coverage diagnostics only. It does not authorize training, model promotion or commercial redistribution.

## 7. Phase Alpha actions

1. Keep DR24 and alert-stream data as separate source adapters.
2. Preserve HMJD and JD as separate time contracts.
3. Use IRSA/HATS for raw DR24 observations and flag-sensitivity tests.
4. Use the alert stream for objects that do not appear in the reference-seeded DR24 Objects Table.
5. Implement a physical-source identity audit before grouping multiple OIDs.
6. Keep the 20-object BTS sample as a case-study challenge set only.
7. Do not mark WKS-08 PASS from this small sample. It supports case-level evidence, not a statistically complete anomaly-validation cohort.

