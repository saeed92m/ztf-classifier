# Phase Alpha — Public Source Terms Probe

**Execution:** 2026-12-08  
**Workflow:** [Scientific Validation run 48013611385](https://github.com/saeed92m/ztf-classifier/actions/runs/48013611385)  
**Commit:** `f1b74fd3aa38603bcaf6384cff62534c56e94afc`  
**Job:** Source provenance acquisition and scientific gate readiness  
**Artifact:** `scientific-validation-provenance`, ID `16145589599`  
**Artifact ZIP SHA-256:** `53675e713f74f041319f4b7d54e8f3429602edddad57dbaa8cd2078b9b062be1`  
**Extracted `source_probe.json` SHA-256:** `b8672ba1d5d4733c78aab4fb84c6f03ff5eddab842d4e29ae3d5e2213be604af`

## Result

<badge>All five source endpoints reachable</badge>

The workflow ran the updated source-provenance probe. It returned HTTP 200 for all five active source endpoints. It recorded response byte counts, response SHA-256 values, source versions, published terms, permitted use, attribution and rights notes.

| Source | HTTP | Response bytes | Response SHA-256 |
|---|---:|---:|---|
| StarEmbed ZTF_40k | 200 | 431,766 | `5ab293f42a3613f0785d52c0a55f7f6d6b84a0d780d97f7c5be2ec16795c8a2d` |
| LEAVES DR1 / NADC | 200 | 46,586 | `4ecdefb52a6ac3c7c67260471d4a809a5ce13399cf18151da9f6d129bb6e0993` |
| ZTF DR24 / IRSA | 200 | 678 | `86a4bde43abd55dc1f4337e93dd53d0368fa1db6f32dd5776c7c88981b5618dc` |
| Gaia DR4 / ESA | 200 | 17,755 | `bdf0e2a69c5ea52a41a87832da080c2a777b5325a588578fca4f263d4425c7e0` |
| ALeRCE TAP capabilities | 200 | 20,944 | `f2705093cdb5c6d54f814732540ee89f50aae45326723b1c3ebb7ff0243477cd` |

## Interpretation

This is verified endpoint-reachability and terms-metadata evidence. It is not a download or hash verification of the underlying astronomical datasets.

- StarEmbed's dataset card was reachable. Its publisher-declared MIT terms were captured.
- The NADC LEAVES record was reachable. Its CC BY 4.0 notice was captured. This probe did not download the 32.92 MB label CSV.
- The IRSA DR24 release page was reachable. The source registry captured IRSA's public-data terms and the need to preserve survey-program provenance.
- The official Gaia DR4 credit page was reachable. The source registry captured the ESA/Gaia/DPAC attribution requirement.
- ALeRCE TAP capabilities were reachable. The access page does not grant a blanket licence for bulk label export; ALeRCE remains reference-only.

The source probe does not validate scientific labels, physical identity, group membership, feature compatibility, or independent test splits.

## Next data action

Acquire the exact pinned StarEmbed files and the official NADC LEAVES label file in a bounded source-snapshot job. Record each file's size, SHA-256, schema and row counts. Do not upload the raw datasets as workflow artifacts. Keep scientific cohort approval separate.
