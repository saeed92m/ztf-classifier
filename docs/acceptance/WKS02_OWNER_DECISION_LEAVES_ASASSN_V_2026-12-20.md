# WKS-02 Owner Decision — LEAVES DR1 ASASSN-V Subset

**Decision status:** PENDING  
**Decision owner:** Project Owner  
**Purpose:** Record the source-scope and rights decision required to close WKS-02.

## Proposed source scope

Use only the `ASASSN-V` namespace from LEAVES DR1.

- NADC record: https://nadc.china-vo.org/res/r100962/?lang=en
- DOI: `10.12149/100962`
- Label file: `LEAVES_labels_10classes.csv`
- Verified source SHA-256: `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`
- NADC record licence: CC BY 4.0. Attribution is required.
- The source labels are catalogue-derived. They are not independent spectroscopic ground truth.

## Included candidate labels

The proposed candidate crosswalk maps these eight ASAS-SN leaf labels to five frozen project classes:

| LEAVES label | Project class | Mapping |
|---|---|---|
| EA, EW | E | Narrower source subtypes |
| RRAB, RRC | RRL | Narrower source subtypes |
| CEP | CEP | Direct |
| SR, M | LPV | Narrower source subtypes |
| DSCT | DSCT | Direct |

The `ROT` label is a candidate mapping to `Periodic-Other`. It remains excluded until an astrophysics review approves that mapping.

## Mandatory exclusions

- Exclude all `GaiaID` rows. The Gaia-derived component has upstream CC BY-NC 3.0 IGO terms.
- Exclude all `ZTFJ` rows. The ZTF component is outside the active Preview 6 WKS-02 scope.
- Exclude `AP` and all non-variable control rows. They are not confirmed negative astrophysical truth.
- Exclude all 81 ASASSN-V IDs with conflicting class labels.
- Exclude all 409 ASASSN-V IDs with unparseable coordinate designations.
- Do not auto-resolve conflicting labels or merge cross-survey positional candidates.

## Use restrictions

1. Preserve each original ASASSN-V identifier and its source-label provenance.
2. Keep every band for one source ID in the same split.
3. Treat the labels as catalogue-derived weak labels.
4. Do not use this source as independent evaluation ground truth.
5. Do not change the frozen 15-class taxonomy or the v0.2.0 baseline.
6. Do not train a model until WKS-02 is formally accepted.
7. Do not commit raw source data or light curves to Git.
8. Keep the 100-object and 90-object DR24 associations as candidate-only evidence. They do not prove physical identity.

## Remaining technical limitations

- The source supports five of the 15 frozen target classes in the proposed candidate cohort.
- `ROT` remains excluded pending taxonomy review.
- The split is source-native, grouped by exact ASASSN-V ID. Cross-survey identity is not fully resolved.
- The label CSV does not contain light curves. The 100k-lightcurve target remains deferred until after Preview 6.
- The official NADC record licence is CC BY 4.0. The final rights decision must also account for any upstream ASAS-SN terms identified by the source-rights review.

## Decision required

Approve or reject the ASASSN-V-only LEAVES DR1 subset as a **catalogue-derived weak-label source cohort** under the scope and exclusions above.

**Decision:** PENDING  
**Owner rationale:** Not yet recorded.

Approval of this source cohort does not approve model training, independent evaluation, or use of the excluded GaiaID, ZTFJ, AP, ROT, conflicting, or unparseable records.
