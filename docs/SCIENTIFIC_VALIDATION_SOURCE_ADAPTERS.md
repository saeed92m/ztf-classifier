> **Scientific scope update — 2026-12-13:** CPVS catalogue-membership reconstruction remains an independent scientific investigation under [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170), not a Preview 6 acceptance source or production adapter. The legacy CPVS adapters remain archived and must not be run or re-enabled as product-validation adapters. Use retained artifacts and separately scoped diagnostics for the scientific root-cause investigation.

---

# Source-backed Scientific Validation Adapters

The validation registry stores source contracts, not mutable external benchmark
data. A registered source is not automatically an active Park benchmark. The
active product gate must use only approved, role-correct evidence sources.

| ID | Source | Role | Evidence requirement |
|---|---|---|---|
| `star_embed_ztf_40k` | StarEmbed ZTF_40k | ground truth | immutable dataset/split/schema hashes |
| `ztf_dr24_source_subset` | DR24 Objects Table HATS metadata sample | metadata probe only | release/query/artifact hashes; no labels; not eligible for training or evaluation |
| `alerce_reference` | ALeRCE TAP | independent reference | query + response hashes + schema |

The legacy CPVS adapters remain archived. They are not active product-validation sources, benchmark inputs, or Preview 6 evidence. Preserve their old artifacts for audit history and use Issue #170 for the separate scientific investigation; do not re-enable the old production adapter path.

ALeRCE now has two distinct lanes: the live TAP adapter remains useful for current-source drift monitoring, while Zenodo 4279623 is the immutable historical reference snapshot for the 2020-06-09 classifier/features/output state.

ALeRCE remains an independent reference system. Its predictions cannot satisfy
ground-truth provenance requirements.

The 150-object `ztf_dr24_source_subset` is a metadata probe. Its query returns
only `oid`, `ra`, `dec`, and `ngoodobsrel`. It contains no class labels.
The manifest therefore declares `evaluation_role=metadata_probe`, null label
fields, and an empty class map. The benchmark runner rejects this role.

The active product gate requires a separate `ztf_dr24_labelled_cohort`
manifest. That manifest and cohort do not exist yet. The product scientific gate
must remain blocked until the project obtains a real labelled cohort and records
the label source, taxonomy, object identity, splits, hashes, and provenance.

## Completion contract

An adapter is accepted only when it can produce an immutable evidence package
containing provenance, source/version identifiers, object/file hashes, schema
metadata, and the checks required by the release gate. Live-source success alone
does not close a historical reproducibility blocker.

StarEmbed is modeled as a five-artifact Parquet package. The adapter now requires a verified 40-character Hugging Face commit SHA before acquisition; unverified revisions or hashes are rejected. Acquisition binds all five artifacts into one evidence manifest. DR24 and ALeRCE remain query-driven and fail closed until their returned artifacts are actually acquired.\n\nThe actual benchmark data are intentionally not committed to Git.


## Archived product adapters; independent research remains open

Historical membership-reconstruction adapters and their source manifests are retained as archived research artifacts. They are not registered as active product sources and must not be used in Preview 6 validation or acceptance. The scientific question remains active under [Issue #170](https://github.com/saeed92m/ztf-classifier/issues/170); archived code is not an approved production implementation.


## DR24 HATS versus Zubercal

The DR24 Lightcurves HATS collection is a native DR24 time-series product. Zubercal is a separate recalibrated PSF-photometry product. They must have separate source adapters and provenance contracts. The project does not currently establish that HATS is an equivalent substitute for the Zubercal product named in the Park dossier. See [DR24 HATS and Zubercal source-product contract v0.1](../architecture/DR24_HATS_VS_ZUBERCAL_SOURCE_CONTRACT_v0.1.md). The primary-product decision remains open until it is confirmed against the approved deliverable.


## DR24 HATS and Zubercal DR20

These products are separate streams. DR24 HATS provides native ZTF lightcurves by ZTF OID. Zubercal DR20 provides PS1-matched recalibrated PSF detections; its `objectid` is a PS1 ID, its time field is MJD(TDB), and its stored `magerr` is scaled by 10,000. Zubercal does not cover sources without suitable PS1 matches. Use DR24 HATS as the primary discovery stream and Zubercal as a supplementary calibration stream. Preserve all source-native fields and match ambiguity. See [DR24 HATS and Zubercal source-product contract v0.1](../architecture/DR24_HATS_VS_ZUBERCAL_SOURCE_CONTRACT_v0.1.md).
