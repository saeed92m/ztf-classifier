# Commercial-use and model-training rights audit — StarEmbed and candidate sources

**Audit date:** 2026-12-05  
**Repository:** `saeed92m/ztf-classifier`  
**Scope:** Phase Alpha WKS-02 source qualification. This record assesses public licence evidence. It does not provide a legal opinion or grant rights.

## 1. Decision

| Source | Commercial use | Model training | Phase Alpha disposition |
|---|---|---|---|
| StarEmbed ZTF_40k composite | **NOT CLEARED** | **NOT CLEARED** | Do not use for commercial training or redistribute the composite until upstream Catalina rights and licence scope are established |
| ZTF public DR24 observations | Public-data terms state no usage restrictions | Permitted for the public portion, subject to provenance and acknowledgement | Approved as an unlabelled raw-observation source; exclude private-survey data |
| Catalina Surveys periodic variable-star catalogue (CSDR1) | **UNRESOLVED** | **UNRESOLVED** | Dataset-specific licence is not displayed on the VizieR catalogue record; do not rely on the StarEmbed MIT tag to relicense this upstream catalogue |
| Gaia DR4 | **NOT PERMITTED without prior ESA authorisation** | **NOT PERMITTED for commercial use without prior ESA authorisation** | Do not use in a commercial model or commercial product unless ESA grants the required authorisation/licence |
| LEAVES DR1 | CC BY 4.0 declared for the NADC dataset record; component restrictions remain | Candidate only for a verified non-Gaia component subset | Do not approve the full composite; retain the ASAS-SN-only audit as a separate candidate pending component and identity verification |
| DESI DR1 | CC BY 4.0; official terms expressly allow commercial use | Allowed under CC BY 4.0 with required attribution | Rights-cleared auxiliary source, but labels are STAR/GALAXY/QSO and do not replace the 15-class variable/transient taxonomy |

**Current approval state:** `StarEmbed.training_approval=NOT_GRANTED`; `StarEmbed.commercial_use=NOT_CLEARED`. No data were downloaded and no model was trained during this rights audit.

## 2. StarEmbed: what the public records actually say

### 2.1 Separate code and data licences

The StarEmbed GitHub repository's `LICENSE` file is MIT. Its README says: “All the code are under MIT license.” This establishes the repository's software licence. It does not, by itself, establish the licence of every third-party dataset incorporated into the published benchmark.

The Hugging Face repository `StarEmbed/ZTF_40k` has a raw dataset-card YAML declaration:

```yaml
license: mit
```

This is an explicit licence declaration by the dataset uploader for that Hugging Face repository. It is relevant evidence. However, the dataset card says that the data are curated from ZTF observations and the Catalina Surveys Periodic Variable Star Catalog. The repository does not provide a rights schedule that identifies the licence and grant authority for each upstream component. A dataset uploader cannot grant broader rights in third-party material than the uploader holds.

The current StarEmbed GitHub README links to a different Hugging Face repository, `123anonymous123/StarEmbed`. That repository's landing page requires users to agree to share their Hugging Face information before accessing its files. Its visible README identifies ZTF and Catalina as sources but does not state a data licence. Do not treat this gated 160-GB repository as identical to the separate 42,585-row `StarEmbed/ZTF_40k` repository.

### 2.2 Upstream Catalina rights

The Catalina Surveys periodic variable-star catalogue is VizieR catalogue `J/ApJS/213/9`, DOI `10.26093/cds/vizier.22130009`. Its current catalogue record displays an empty `License` field.

CDS's current legal terms say:
- users must comply with the user licence specific to each dataset;
- datasets containing only public information are distributed under an Open Licence, ODbL or CC-BY;
- datasets subject to a contributor-specific licence are distributed under that licence, which is provided on the dataset page.

The Catalina record does not identify which licence applies. The generic CDS statement is not a substitute for the missing dataset-specific licence identifier. ODbL, CC-BY and other open licences can have materially different obligations. Therefore, the Catalina component is not cleared for commercial reuse or commercial model training by this audit.

The original Catalina paper describes a human-classified periodic-variable catalogue. This supports the scientific origin of the labels. It does not create a commercial reuse licence.

### 2.3 ZTF component

IRSA's terms state that most public IRSA datasets have no usage restrictions. ZTF DR24 contains both public and private survey products. The public release notes identify private-survey observations as part of the release products. The project must therefore restrict acquisition to the public survey portion and preserve the release, query and product provenance. The public-data terms do not grant rights to private survey observations.

### 2.4 Provenance and split defects are separate blockers

The StarEmbed paper describes its ZTF observations as DR23. The public preparation script `src/datasets/ZTF/query_csdr1_from_ztf.py` points to the HATS source `ztf_dr14/ztf_source`. This is a source-version discrepancy. The available files do not establish which exact source version produced the released rows. The discrepancy must be resolved from pinned source artifacts and generation manifests.

The public `build_split.py` uses class-stratified `train_test_split` calls. It does not group by physical source ID. The project audit has also reported duplicate identifiers and split overlap in the package. Re-run the audit on pinned dataset bytes. Until then, the publisher's train/validation/test partitions are not accepted as leakage-safe for this project.

These provenance and leakage findings independently prevent training approval, even if the rights issue is later resolved.

## 3. Gaia DR4 is not a commercial fallback

The official ESA Gaia licence page states that Gaia data are distributed under **CC BY-NC 3.0 IGO**.

The official ESA Space Science Archives terms state that:
- data are open and free to use subject to acknowledgement;
- **before any commercial use**, including any use or application that directly or indirectly generates financial gain, the user must send a detailed authorisation/licence request to `data.licences@esa.int`.

Therefore, “open and free to use” does not mean “free for commercial use”. Gaia DR4 classifier outputs and Gaia-derived training labels must not enter the commercial training pipeline without the required ESA authorisation. No such authorisation has been obtained in this audit.

Gaia classifier scores also remain model outputs based on literature-derived training labels. They are weak labels, not independent astrophysical ground truth.

## 4. Alternative source with clear commercial terms: DESI DR1

The official DESI DR1 documentation declares CC BY 4.0. It expressly permits users to share, copy, redistribute, adapt, transform and build upon DESI data for any purpose, including commercially, subject to attribution and the required acknowledgements.

This clears the DESI DR1 data rights for commercial use under CC BY 4.0. It does **not** solve the current variable-star training problem:
- DESI DR1 provides spectroscopic object classes such as STAR, GALAXY and QSO.
- Those labels are not equivalent to the project's 15 variable/transient classes.
- A DESI cross-match can support a bounded source-type or cross-survey diagnostic study. It cannot be used to claim independent validation of the 15-class classifier without an approved scientific mapping and matching protocol.

## 5. Required Phase Alpha controls

1. Preserve the StarEmbed licence declaration and upstream licence evidence separately. Do not collapse them into one licence field.
2. Keep the full StarEmbed composite blocked for commercial training until the Catalina dataset-specific licence and the uploader's authority to license the composite are documented.
3. Restrict ZTF inputs to public survey products. Exclude private survey observations.
4. Keep Gaia-derived rows and Gaia classifier labels out of commercial training unless ESA grants prior commercial authorisation.
5. For LEAVES, maintain component-level source and licence fields. Do not use Gaia-derived components under the CC BY-NC restriction in a commercial model.
6. Re-run StarEmbed source-version, duplicate-ID and split-overlap checks against exact pinned files before any non-commercial benchmark use.
7. For any future approved cohort, record the licence URL, licence version, rights holder, source revision, file SHA-256, permitted activities, attribution text, redistribution rules and approval decision.
8. Keep scientific label quality and legal permission as separate gates. A licence does not make a catalogue label independent ground truth.

## 6. Source register

- StarEmbed source repository: https://github.com/skai-institute/StarEmbed
- StarEmbed ZTF_40k dataset card: https://huggingface.co/datasets/StarEmbed/ZTF_40k
- Current full StarEmbed dataset repository: https://huggingface.co/datasets/123anonymous123/StarEmbed
- StarEmbed paper: https://arxiv.org/abs/2510.06200
- StarEmbed thesis chapter / reuse statement: https://www.mccormick.northwestern.edu/computer-science/documents/nu-cs-2025-31.pdf
- Catalina VizieR record: https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/213/9
- CDS legal terms: https://cds.unistra.fr/legals/
- ZTF IRSA terms: https://irsawebops2.ipac.caltech.edu/data_use_terms.html
- ZTF DR24 release page: https://www.ztf.caltech.edu/ztf-public-releases.html
- ESA Gaia licence: https://www.cosmos.esa.int/web/gaia-users/license
- ESA archive terms: https://www.cosmos.esa.int/web/esdc/terms-and-conditions
- NADC LEAVES DR1 record: https://nadc.china-vo.org/res/r100962/?lang=en
- DESI DR1 licence and release documentation: https://data.desi.lbl.gov/doc/releases/dr1/

## 7. Final decision

**Do not approve StarEmbed ZTF_40k for commercial model training at this time.** The dataset card's MIT declaration is not enough to establish the upstream Catalina rights. The Catalina VizieR record has no visible dataset-specific licence identifier, and the exact ZTF source release used to build the released rows is inconsistent across the paper and public preparation script. The published split builder is not group-aware.

This is a fail-closed rights and provenance decision, not a finding that the dataset is unlawful or that its authors lack rights. The missing evidence prevents this project from asserting commercial permission.

**Phase Alpha remains OPEN. WKS-02 and WKS-05 remain BLOCKED.** The approved ZTF public-observation path can continue for unlabelled acquisition, QC and feature validation. No commercial training on StarEmbed or Gaia data is authorised by this record.
