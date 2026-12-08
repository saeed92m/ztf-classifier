# Phase Alpha — Public Data Source Terms and Use Decision

**Decision date:** 2026-12-08  
**Scope:** Preview 6 non-commercial research prototype and internal model experiments  
**Decision authority:** Project Owner direction recorded in Issue #374  
**Status:** SOURCE-TERMS QUALIFIED FOR THE DECLARED NON-COMMERCIAL SCOPE  
**Important:** This decision does not approve a scientific training cohort, class labels, physical identities, or commercial redistribution.

## 1. Decision

Use publicly accessible astronomical data for the non-commercial research prototype when the source's published terms support that use. Do not request individual permissions by default. Record the source, exact release/revision, retrieval, source identifiers, file hashes, attribution and any applicable component-level conditions.

The absence of a separate permission letter is not a Preview 6 blocker.

Commercial use, public redistribution of source files, and relicensing are separate decisions. This document does not approve them.

## 2. Source decisions

| Source | Published terms checked | Permitted project use in this scope | Required handling |
|---|---|---|---|
| ZTF DR24 / IRSA | IRSA states that most public hosted data have no usage restrictions. DR24 includes Public Survey and Private Survey products; the release notes document the release boundary and the 550-day proprietary period. | Non-commercial research, raw light-curve analysis, feature experiments and model development on the released DR24 products. | Preserve DR24 release, program/release context, OIDs, query, schema, retrieval timestamp, raw payload hashes and official ZTF acknowledgement. Preserve HMJD and raw quality flags. |
| StarEmbed ZTF_40k | Hugging Face dataset card declares MIT. Pinned revision already recorded in the repository: `33046797fb619f93a991aa4e38a9dc36f27e2d24`. Five Parquet SHA-256 values are recorded in `configs/benchmarks/star_embed_ztf_40k.json`. | Non-commercial research and model experiments using the published pinned dataset. | Cite the paper and dataset. Preserve raw publisher split audit. Use only the separately versioned group-safe derivative for experiments. Treat labels as catalogue-derived, not spectroscopic truth. Keep the paper DR23 vs public preparation-script DR14 lineage discrepancy visible; it is a provenance caveat, not a permission request. |
| LEAVES DR1 | NADC record is public and lists CC BY 4.0. Gaia DR3 variability-classifier data separately display CC BY-NC 3.0 IGO. | Non-commercial research, training experiments and internal evaluation. The CC BY-NC component is compatible with this declared non-commercial scope. | Cite DOI 10.12149/100962; preserve CC BY 4.0 attribution, change notices and the Gaia CC BY-NC 3.0 IGO notice where relevant. Preserve row-level component provenance. Do not use Gaia-derived content for commercial redistribution under this decision. |
| Gaia DR4 | Official ESA DR4 documentation states that Gaia data are open and free to use when ESA/Gaia/DPAC credit is given and specifies required citations. Some Gaia@AIP table metadata display table-level CC BY-NC 3.0 IGO notices. | Non-commercial astrometric and identity-evidence use. | Prefer the official ESA archive for the astrometric workflow. Pin release, table, query and retrieval. Include the official acknowledgement and citations. Respect table-specific terms. |
| ALeRCE TAP | Public TAP access and query documentation are available. The inspected access documentation does not state a blanket licence for bulk label exports. | Reference agreement, historical reproduction and drift monitoring. The existing frozen v0.2.0 benchmark remains unchanged. | Do not use live predictions as independent truth labels. Do not redistribute bulk label exports under an assumed licence. Pin query, schema, retrieval timestamp and response hashes. |

## 3. Source-role decisions

- **ZTF DR24:** observations and photometry. It does not supply the project's class labels.
- **StarEmbed:** seven-class periodic-variable catalogue-label benchmark. It is not a 15-class truth set. Its `anom` split is a known-class OOD holdout, not generic astrophysical anomaly truth.
- **LEAVES:** multi-survey catalogue-labelled variable-star dataset. Preserve its class hierarchy and source component. Its labels are not a homogeneous set of spectroscopic confirmations.
- **Gaia DR4:** astrometric identity evidence. Do not use Gaia variability classes as independent labels in this workflow.
- **ALeRCE:** reference predictions. Do not promote them to independent ground truth. The v0.2.0 benchmark remains a frozen historical benchmark against ALeRCE reference labels.

## 4. Scientific gates remain separate

The source terms decision does not bypass these scientific checks:

1. Exact source revision and file hashes.
2. Source-native object IDs and row-level provenance.
3. Label meaning, hierarchy and class mapping.
4. Duplicate and cross-source identity checks.
5. Ambiguous and unmatched identity handling.
6. Group-independent train, validation, calibration and test splits.
7. Leakage checks across aliases, repeated observations and derived records.
8. Feature and time-system compatibility.
9. Independent evaluation and uncertainty analysis.

These are scientific eligibility checks. They are not requests for individual data permissions.

## 5. Acquisition manifest contract

Every acquired source subset must record:

- `source_id`, source name, publisher and source URL;
- release, revision, DOI or archive identifier;
- published licence/terms URL and exact licence label shown by the publisher;
- project use scope and required attribution;
- retrieval timestamp in UTC;
- query text, query parameters and selection rule;
- source-native identifiers and their namespace;
- original file names, byte sizes, row counts and SHA-256 hashes;
- schema and data types;
- label source, label level, taxonomy version and mapping state;
- exclusions, duplicates, conflicts, ambiguous matches and unmatched records;
- code commit, environment and dependency lock;
- split algorithm, seed, group identifiers and split-file hashes;
- limitations and any unresolved provenance facts.

Do not store large source datasets in Git. Store data in controlled artifacts or local data storage. Commit only small manifests and evidence summaries.

## 6. Reproduction references

- IRSA terms: https://irsa.ipac.caltech.edu/data_use_terms.html
- ZTF DR24 release page: https://www.ztf.caltech.edu/ztf-public-releases.html
- ZTF DR24 release notes: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf
- StarEmbed dataset card: https://huggingface.co/datasets/StarEmbed/ZTF_40k
- StarEmbed paper: https://arxiv.org/abs/2510.06200
- LEAVES NADC record: https://nadc.china-vo.org/res/r100962/?lang=en
- Gaia DR3 variability table terms: https://gaia.aip.de/metadata/gaiadr3/vari_classifier_result/
- Gaia DR4 credit and citation: https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/
- ALeRCE TAP access: https://science.alerce.online/services/accessing-data-tap/

## 7. Completion statement

**Source terms are qualified for the non-commercial research prototype.** The live source-provenance job returned HTTP 200 for all five source endpoints and recorded response hashes and terms metadata. No individual permission request is required by default for the listed sources under the conditions above.

The source-data acquisition manifests and scientific cohort gates remain to be executed and verified. Do not mark WKS-02 or Phase Alpha as PASS on the basis of this terms decision alone.
