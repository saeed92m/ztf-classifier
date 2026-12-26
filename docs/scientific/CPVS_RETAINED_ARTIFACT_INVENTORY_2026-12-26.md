# CPVS retained-artifact inventory — 2026-12-26

## Purpose and status

This is a bounded, reproducible inventory of the retained GitHub Actions artifact from run `38635891449`, artifact `11935357767`, named `scientific-validation-heavy`.

**Result: archive integrity and several internal counts are independently reproduced. Published-membership comparison is NOT independently reproducible from this artifact alone. Root cause remains NOT PROVEN.**

This report does not change a selector, threshold, training cohort, feature, taxonomy, model, or the frozen v0.2.0 baseline.

## Artifact identity

- Repository: `saeed92m/ztf-classifier`
- Workflow run: [38635891449](https://github.com/saeed92m/ztf-classifier/actions/runs/38635891449)
- Artifact ID: `11935357767`
- Artifact name: `scientific-validation-heavy`
- ZIP size: `34,104,786` bytes
- Independently recomputed ZIP SHA-256: `346cd0a22d1490c9d3c5f6ff290ca2377e1c5458895c0c0d4b616b0708630c36`
- GitHub artifact expiry reported on 2026-12-26: `2027-01-12T20:53:45Z`

The recomputed ZIP SHA-256 matches the historical inventory comment on Issue #170.

## Independently recomputed file hashes

| File | Bytes | SHA-256 |
|---|---:|---|
| `parent_metadata.tsv` | 94,367,016 | `3675b1274f73fcb15d47e7a780f194ef8fa335cd248c6ff53ea4f01559c86591` |
| `selected.tsv` | 5,085,593 | `699ff34bcf8dd4b5043eed48384973cb5109fd86ca260f831a502097370238df` |
| `selection_diagnostics.json` | 11,700,390 | `7e763d8804a57d75d1633d0a4089a4a6ac5aa40bb4695964d35e645b67ad5b61` |
| `membership_audit.json` | 1,004 | `4c1a082569820af26cbca80320a4913a00e1849446b0ca0205fc872b5ce89c5c` |
| `cpvs_reconstruction_status.json` | 356 | `aa4e91fc18dd4090b79cfc6b8ac716cf2c90dd5ef274934fa8b02ecad4bef11a` |
| `selected.tsv.diagnostic.json` | 2,098 | `7c6ae465f3316f1c9e547e56911abe63af709fc739434477f7fe62845201e965` |

Both photometry download logs in this artifact are zero bytes. The raw g/r photometry archives are not present.

## Recomputed object-level facts

- `parent_metadata.tsv`: 781,602 data rows and 781,602 unique `Seq` values. The observed `Seq` range is 1–781,604.
- `selected.tsv`: 741,786 rows and 741,786 unique `SourceID` values.
- All 741,786 selected SourceIDs are present in the parent `Seq` set.
- The parent metadata table has 15 columns, including `Seq`, periods, magnitudes, detection counts, fit statistics and type. It does **not** contain a ZTF object-name column.
- `selection_diagnostics.json` contains 11,602 candidate-only records. Their `source_id` values are 11,602 unique IDs.
- SHA-256 of the sorted candidate-only IDs encoded as one decimal ID per line with a final newline: `b891e2ef5a79841f23a7d4c8f5d45087280ba5de515d3f39463d9c1465286643`.
- The stored 100-ID sample contains 100 unique candidate-only IDs. It is the first 100 IDs in ascending order from the candidate-only list. It is **not** a fixed sample from the full 781,602-object parent population.
- No fixed 1,000-object sample from the full parent population is present in this artifact.

The stored `membership_audit.json` reports 730,184 published IDs, 730,184 intersection, 11,602 candidate-only IDs and zero published-only IDs. These aggregate values are preserved as historical reported results. They cannot be independently recomputed from this ZIP because the complete published Table 4 rows are absent.

## Diagnostic evidence — not a selection rule

The stored diagnostics report:

- 11,585 of 11,602 candidate-only objects have at least one parent mean magnitude marked unknown/missing.
- 17 candidate-only objects have both parent mean magnitudes non-zero.
- 14 candidate-only objects have zero `Ng` or `Nr`.
- Applying a diagnostic-only non-zero-parent-mean-magnitude filter gives 730,201 candidates, 730,184 published intersection, 17 candidate-only and zero published-only objects.
- The artifact explicitly records `selection_policy_changed=false` and labels these checks diagnostic-only.

This correlation is a lead for source-methodology investigation. It is not proof that the published authors used a parent mean-magnitude filter. It must not be added to production selection without primary-source evidence and a reproducible root cause.

## Missing evidence

This artifact does not contain:

1. The complete published VizieR `J/ApJ/932/118/table4.dat` membership rows.
2. The complete parent ZTF-name-to-`Seq` crosswalk.
3. The raw parent Table 2 ZIP itself. The artifact contains acquisition metadata that records a previous ZIP size of 63,989,551 bytes and SHA-256 `0f3ca5d4e71f674c38b3c08553c12cca0c32d2d31f776166ab29ce80a75cf138`, but not the ZIP bytes.
4. The raw g/r light-curve archives or their download logs with any content.
5. Candidate-level derivation inputs sufficient to reproduce all 741,786 candidates from raw observations.

The primary published-membership source remains VizieR Table 4. Its rights terms require a CDS usage review. The secondary Zenodo 5764899 archive must not replace the primary source until object-level equivalence is demonstrated and documented.

## Reproduction procedure

1. Download artifact 11935357767 from workflow run 38635891449.
2. Verify the ZIP:
   `sha256sum scientific-validation-heavy.zip`
3. List and extract the ZIP:
   `unzip -l scientific-validation-heavy.zip`
   `unzip -q scientific-validation-heavy.zip -d cpvs-artifact`
4. Hash every extracted file:
   `find cpvs-artifact -type f -print0 | sort -z | xargs -0 sha256sum`
5. Parse `parent_metadata.tsv` after the VizieR metadata and unit/dash rows; retain only numeric `Seq` rows. Parse `selected.tsv` as unique integer `SourceID` values.
6. Parse `selection_diagnostics.json`; verify the 11,602 unique `candidate_only_all_objects` IDs and hash their sorted newline-delimited decimal representation.
7. Do not treat the stored membership aggregates as a newly reproduced reference comparison. That requires the complete Table 4 rows and complete name-to-`Seq` crosswalk.

## Next bounded actions

1. Verify the source bytes and rights for the exact parent Table 2 snapshot and primary VizieR Table 4 membership source.
2. Restore or acquire only the missing exact source files after the source version, byte limits, rights and retrieval authorization are recorded.
3. Build the complete normalized ZTF-name-to-`Seq` crosswalk.
4. Recompute the full object-level published membership comparison.
5. Create the required predeclared 100-object diagnostic and fixed 1,000-object sample from the full parent population, including reference members and non-members.
6. Calculate FP/FN and record all discrepant IDs, provenance, hashes, commands and intermediate outputs.
7. Identify a reproducible root cause before changing code or methodology.

No scientific resolution is claimed.
