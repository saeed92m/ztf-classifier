# DR24 Sampler Performance Review — 2026-12-09

**Review type:** Simulated 16-role ZTF project think-tank review  
**Scope:** Phase Alpha WKS-01 source-backed DR24 spatial diagnostic sampler  
**PR:** #385  
**Status:** Engineering correction proposed and committed; runtime validation pending

## Governance note

This review applies the 16 specialist perspectives defined in the ZTF Classifier think-tank charter. It is an AI-assisted role-based review, not a claim that 16 external human specialists participated. The Founder / Project Owner retains final project decisions. Scientific acceptance remains evidence-based and independent of this review.

## 1. Evidence reviewed

The latest failed source-backed run before this correction was [48242207368](https://github.com/saeed92m/ztf-classifier/actions/runs/48242207368), commit `95a9a477739e3f177c285ed7be07792840bf0963`, job `148092152625`.

Observed from the job log:

- The job reached its 120-minute execution limit and was cancelled.
- Sample generation completed 17 of 65 batches.
- It read 272 of 1,027 candidate HATS partitions.
- It selected 71 of the required 200 OIDs.
- The final elapsed counter was 6,900.2 seconds.
- No sample/QC artifact was produced.
- The light-curve retrieval stage did not run.

The same log shows individual LSDB `Computing Catalog` progress bars finishing in roughly 24–29 seconds, while the elapsed time between batch summaries was commonly several minutes. This separates the observed delay from the Dask catalog-compute progress itself.

## 2. Root-cause assessment

**High-confidence engineering diagnosis:** most of the avoidable time was spent after each batch had been materialized, in Python-level row processing.

The previous implementation performed all of the following for every row in each candidate partition:

1. Constructed a pandas Series through `DataFrame.iterrows()`.
2. Converted and validated multiple values.
3. Built Python tuples and canonical JSON records.
4. Sorted the complete record list.
5. Serialized and SHA-256 hashed the JSON payload.
6. Repeated row-level HEALPix interval mapping with Python integer parsing.

The source code and timing gaps support this diagnosis. The available logs do not provide a profiler trace, so the exact percentage of runtime attributable to each operation is not known.

## 3. Think-tank decision

Do not increase the GitHub Actions timeout or weaken sample acceptance criteria.

Retain the scientific sampling design and optimize only its implementation:

- Keep sample size 200, seed 20261205, order-3 equal-area strata, and one OID per selected stratum.
- Preserve the existing v4 SHA-256 OID-ranking prefix and tie-break rule. The optimization must not silently change which OID wins within an unchanged partition.
- Replace row-wise pandas processing with vectorized validation and HEALPix interval mapping.
- Replace per-row JSON fingerprint construction with an OID-sorted Arrow IPC representation and SHA-256 fingerprint.
- Version the manifest as v5 because the partition fingerprint representation changes.
- Use the already locked PyArrow dependency; do not add a new package.
- Keep duplicate-OID, partition-boundary, out-of-range-row, and row-order-invariance checks fail-closed.

The new fingerprint is not byte-compatible with the previous JSON fingerprint. Compare v5 fingerprints only with other v5 fingerprints produced under the same recorded software and schema versions.

## 4. Changes committed for validation

On the existing PR #385 branch:

- Vectorized the order-29 HEALPix-to-HATS partition grouping.
- Replaced `iterrows()` and canonical per-row JSON serialization with Arrow IPC serialization after OID sorting.
- Kept the v4 OID-ranking hash prefix unchanged.
- Changed the manifest schema identifier to v5.
- Updated the source-backed workflow assertion to require v5.
- Added regression coverage for nested partition mapping, overlapping partitions, out-of-range rows, row-order invariance, content changes, and unchanged v4 OID selection semantics.

Current reviewed branch head at the time of this document: `57199c7a07b933c8aeeb84a36b201c49c4a138f3`.

## 5. Acceptance gates

WKS-01 remains NOT_ACCEPTED until all gates pass on a single identified commit:

1. Ruff format, lint, and the relevant contract tests pass.
2. The source-backed run produces exactly 200 unique OIDs across 200 unique strata.
3. Every selected partition has a nonzero row count and a valid v5 content fingerprint.
4. The full Lightcurves retrieval and raw-preserving QC stage completes.
5. The retrieval manifest accounts for all requested OIDs, batches, epochs, filter identifiers, and missing records.
6. A second run of the same commit produces identical OID lists, selected partition identities, and v5 partition fingerprints.
7. The evidence artifact is downloaded or inspected and its hashes are recorded.

A contract-test pass is not a source-backed scientific validation pass. A successful diagnostic sample is not a training-cohort approval. No production model, frozen benchmark, feature contract, or release baseline may change as part of this work.

## 6. Risks and open questions

- Arrow IPC fingerprints depend on the recorded Arrow/schema representation. The manifest must record the PyArrow version and schema version.
- Remote HATS partition contents may change. A matching fingerprint across two runs supports repeatability for the observed content; it does not prove immutable remote storage.
- The spatial diagnostic is not a probability sample and must not be used to estimate population prevalence.
- ZTF OIDs are not guaranteed to identify unique astrophysical sources.
- If the optimized implementation remains too slow, the next investigation should evaluate partition metadata and direct Parquet row-group statistics before changing the sampling design.

## 7. Decision

**Proceed with the v5 performance implementation as an experimental branch correction. Do not merge or release it until all acceptance gates pass.** Preview 6 remains NO-GO while the source-backed sample and scientific validation gates remain incomplete.
