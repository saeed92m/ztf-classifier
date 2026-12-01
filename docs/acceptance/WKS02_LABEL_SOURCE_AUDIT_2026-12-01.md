# WKS-02 Label Source and StarEmbed Audit — 2026-12-01

## Execution record

- Workflow: [Scientific Validation run 46626979512](https://github.com/saeed92m/ztf-classifier/actions/runs/46626979512)
- Code revision: `e6c2cef5d97d8022a21e90c4d6648e592e36cf36`
- Artifact ID: `15479110079`
- Artifact SHA-256: `c310cdcbe00077187dc49423abf0080d252c0e9f1f867d0aeda4ab53be3a8aa8`
- Dataset: `StarEmbed/ZTF_40k`
- Hugging Face revision: `33046797fb619f93a991aa4e38a9dc36f27e2d24`
- Declared license: MIT; third-party rights review remains required.

## Snapshot and candidate counts

| Measure | Result |
|---|---:|
| Raw rows | 42,585 |
| Unique source IDs | 42,583 |
| Group-safe Train | 27,996 |
| Group-safe Validation | 3,967 |
| Group-safe Test | 7,953 |
| Supervised candidate total | 39,916 |
| Separate `anom` candidate | 1,039 |
| All candidate splits combined | 40,955 |

The raw snapshot remains **FAIL**. It contains:
- a duplicate `sourceid` within Train: `CSS_J164349.2+401208`;
- source-ID leakage between Train and Test: `CSS_J051729.2+083846`.

The group-safe candidate excludes all occurrences of duplicate or cross-split IDs. It preserves the publisher's split assignments. The original Parquet files remain unchanged.

The source g/r presence counts match arXiv:2510.06200 Table 1 exactly. The group-safe supervised candidate differs from the paper by 10 records: Train -5, Validation -1, Test -4. The audit decomposes this into 6 quality exclusions after published band-presence counts and 4 duplicate occurrences removed for split isolation.

The candidate status is `READY_FOR_FEATURE_ADAPTER`. It is **not an accepted training dataset**. It is not approval to train or redistribute.

## Time-range and `delta_t` diagnostics

| Band | Minimum MJD | Maximum MJD | Compared pairs | Epochs after DR14 cutoff |
|---|---:|---:|---:|---:|
| g | 58202.2578125 | 59829.49609375 | 15,828,913 | 0 |
| r | 58197.125 | 59829.515625 | 22,138,872 | 0 |
| i | 58214.359375 | 59341.40234375 | 1,760,593 | 0 |

No epoch exceeds the DR14 public cutoff MJD 59830 or the DR23 public cutoff MJD 60614. The observed MJD range is compatible with DR14 coverage. It does not prove DR14 origin. The paper claims DR23, while the public builder script points to the DR14 HATS source. Exact source-release lineage remains `NOT_VERIFIED`.

The revised `feat_dynamic_real` diagnostic compared both candidate array offsets and signed/absolute elapsed-time and adjacent-gap alternatives:

- Both offset-0 and offset-1 elapsed-from-first-MJD alternatives had zero mismatches across all 39,728,378 compared pairs.
- Adjacent signed-gap alternatives did not match most pairs.
- The source dataset documentation describes `delta_t` as time-gap days.
- Both elapsed-time offsets match, so the exact array alignment is still ambiguous. Do not claim that the field's semantics or index alignment are resolved.

Offset-0 adjacent signed-gap comparison mismatched 35,022,377 of 39,728,378 pairs. Offset-1 adjacent signed-gap comparison mismatched 32,796,199 pairs. The recorded `delta_t` values contain no negative or non-finite values.

The report therefore retains `ARRAY_ALIGNMENT_AND_SIGN_CONVENTION_NOT_SPECIFIED`. The observed values are strongly consistent with elapsed time from a first-epoch reference, not adjacent gaps. However, both tested offsets match exactly. This is not sufficient to redefine the source field or its array alignment. The source time scale and heliocentric correction are also not established. Do not map source MJD or `delta_t` directly to DR24 HMJD.

## Label and rights limitations

Labels are from the Catalina Surveys Periodic Variable Star Catalog (CSDR1). They are expert-vetted catalogue labels, not per-object spectroscopic confirmations. The dataset declares MIT, but third-party rights review remains required before training or redistribution.

## Disposition

- WKS-02 remains in the Preview 6 development plan.
- No StarEmbed data or model is included in Preview 6.
- Do not train a model from this candidate until source-release lineage, time semantics, label limitations, and rights review are resolved.
- `source_snapshot_status=FAIL` and `curated_candidate.status=READY_FOR_FEATURE_ADAPTER` are distinct results. The latter does not erase the raw snapshot failure.
