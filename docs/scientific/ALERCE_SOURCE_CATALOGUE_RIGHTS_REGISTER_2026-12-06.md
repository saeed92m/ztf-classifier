# ALeRCE frozen labelled-set — upstream catalogue rights register

- Review date: 2026-12-06
- Intended project use: NONCOMMERCIAL_RESEARCH_PREVIEW
- Dataset: ALeRCE Light Curve Classifier labelled set, Zenodo record 4279623, v1
- Dataset DOI: https://doi.org/10.5281/zenodo.4279623
- Dataset-level licence shown by Zenodo: CC-BY-4.0
- Status: PARTIAL — dataset-level terms are recorded; several upstream catalogue-specific licences remain unverified.
- This register is a provenance and rights record. It is not legal advice and does not grant distribution or commercial rights.

## 1. Governing rule

The Zenodo record declares CC-BY-4.0 for the published ALeRCE dataset. Preserve the dataset citation, attribution, licence link and change notices.

The ALeRCE paper states that labels were gathered from external catalogues and literature. A dataset-level licence does not automatically prove that every upstream catalogue contributor granted the same downstream rights.

The project-owner decision for the laboratory preview is:
- Do not require an individual permission letter by default.
- Public/free datasets may be used for noncommercial research when their published terms support the intended use and provenance is complete.
- Record each source's actual terms and restrictions.
- Do not infer commercial redistribution rights from public access or from a different dataset's licence.

## 2. Label-source mapping

The following mapping is copied from the ALeRCE paper's class-level source table. It is not proof of the catalogue used for each individual CSV row. The per-row fields source and id_source must be audited separately.

| ALeRCE class | Published rows | Paper's source catalogue(s) |
|---|---:|---|
| SNIa | 1,272 | TNS |
| SNIbc | 94 | TNS |
| SNII | 328 | TNS |
| SLSN | 24 | TNS |
| QSO | 26,168 | MILLIQUAS class Q |
| AGN | 4,667 | Oh2015; MILLIQUAS class A |
| Blazar | 1,267 | ROMABZCAT; MILLIQUAS class B |
| YSO | 1,740 | SIMBAD |
| CV/Nova | 871 | TNS; ASAS-SN; JAbril |
| LPV | 14,076 | CRTS; ASAS-SN; Gaia DR2 |
| E | 37,901 | CRTS; ASAS-SN; LINEAR |
| DSCT | 732 | CRTS; ASAS-SN; LINEAR; Gaia DR2 |
| RRL | 32,482 | CRTS; ASAS-SN; LINEAR; Gaia DR2 |
| CEP | 618 | CRTS; ASAS-SN |
| Periodic-Other | 1,256 | CRTS; LINEAR |
| **Total** | **123,496** | |

## 3. Source-specific terms and evidence

| Source | Official evidence inspected | What the evidence supports | Current rights disposition |
|---|---|---|---|
| ALeRCE Zenodo v1 | [Zenodo record 4279623](https://zenodo.org/records/4279623) | The published ALeRCE archive declares CC-BY-4.0. Dataset citation and attribution are required | DATASET-LEVEL LICENCE VERIFIED; upstream component rights remain separately recorded |
| Gaia DR2 | [ESA Gaia DR2 credit and citation instructions](https://gea.esac.esa.int/archive/documentation/GDR2/Miscellaneous/sec_credit_and_citation_instructions/) | Official documentation says Gaia data are open and free to use provided credit is given to ESA/Gaia/DPAC | OPEN-FREE-WITH-CREDIT EVIDENCE; preserve official acknowledgement and DOI citations |
| SIMBAD | [SIMBAD service page](https://simbad.cds.unistra.fr/simbad/) | The service states that use is free without registration under ODbL and requests citation of original paper references | ODbL DECLARED; preserve ODbL attribution and original references |
| CDS / VizieR catalogue family | [CDS General Terms](https://cds.unistra.fr/legals/) | Every dataset has its own user licence. Public-information datasets are distributed under an Open Licence, ODbL or CC-BY. A contributor-specific licence takes precedence where declared | GENERAL RULE VERIFIED; exact licence must be checked on each catalogue record |
| Oh2015 | [VizieR J/ApJS/219/1](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/ApJS/219/1) | The catalogue record provides the source table and ReadMe. The accessible record metadata did not expose a specific licence field in this review | DATASET-SPECIFIC LICENCE NOT IDENTIFIED; do not infer commercial redistribution rights |
| MILLIQUAS | [VizieR catalogue service](https://vizier.cds.unistra.fr/) | Catalogue is cited by the ALeRCE paper. The exact record-level licence was not captured in this review | NOT VERIFIED; inspect exact VizieR record and contributor terms |
| ROMABZCAT | [VizieR catalogue service](https://vizier.cds.unistra.fr/) | Catalogue is cited by the ALeRCE paper. The exact record-level licence was not captured in this review | NOT VERIFIED; inspect exact VizieR record and contributor terms |
| CRTS | [VizieR catalogue service](https://vizier.cds.unistra.fr/) | Catalogue is cited by the ALeRCE paper. The exact record-level licence was not captured in this review | NOT VERIFIED; inspect exact VizieR record and contributor terms |
| LINEAR | [VizieR catalogue service](https://vizier.cds.unistra.fr/) | Catalogue is cited by the ALeRCE paper. The exact record-level licence was not captured in this review | NOT VERIFIED; inspect exact VizieR record and contributor terms |
| TNS | [TNS FAQ](https://www.wis-tns.org/content/faq) | Public reports can be searched and downloaded. TNS also supports proprietary reports and restricted group access. The FAQ is not a blanket redistribution licence | PUBLIC ACCESS DOCUMENTED; DATA LICENCE AND REDISTRIBUTION TERMS NOT VERIFIED |
| ASAS-SN | [ASAS-SN project site](https://asas-sn.osu.edu/) | The catalogue is a cited source in the ALeRCE paper. A specific licence for the exact source table was not established in this review | NOT VERIFIED; record the exact catalogue release and terms |
| JAbril | [VizieR catalogue service](https://vizier.cds.unistra.fr/) | The ALeRCE paper cites this source for CV/Nova labels. The exact catalogue record and licence were not established in this review | NOT VERIFIED; resolve exact catalogue identifier and contributor terms |

### Interpretation

- NOT VERIFIED means this review did not capture a specific licence for the exact source table. It does not mean that the source is prohibited.
- Public access is not the same as a licence to redistribute.
- The CDS general terms establish the licensing framework for CDS-managed datasets. They do not identify which licence applies to a particular VizieR catalogue when its record metadata is blank.
- Gaia DR2 and SIMBAD have explicit official use/attribution statements in the sources listed above.
- TNS public/proprietary access controls must be respected. Do not use proprietary records.
- Do not remove source-specific attribution when combining labels into the ALeRCE table.

## 4. Identifier and provenance checks

The frozen ALeRCE CSV contains the fields oid, classALeRCE, source and id_source.

Required controls:
1. Preserve source as part of the external identifier key. The same token in two catalogues is not the same identifier.
2. Preserve the raw id_source token and its exact parsed representation.
3. Never convert 64-bit source IDs through binary floating point.
4. Verify numeric IDs against the source-native catalogue where a public source table is available.
5. Keep unparseable, unmatched and ambiguous identifiers in an explicit ledger.
6. Group all ALeRCE OIDs that share the same verified (source, id_source) pair into one split group.
7. Do not claim physical-source identity from identifier equality alone. Preserve positional ambiguity and source-match uncertainty.
8. Do not use a catalogue-derived ALeRCE label as independent astrophysical ground truth.

Current implementation and evidence are tracked in [WKS-02 source audit PR #388](https://github.com/saeed92m/ztf-classifier/pull/388). Its exact source-ID verification and DR24 identity audit remain pending at the time of this register.

## 5. Use decision

| Use | Current decision |
|---|---|
| Noncommercial laboratory research on the published ALeRCE dataset | CONDITIONAL — dataset-level CC-BY-4.0 is recorded; retain provenance and attribution; complete source-ID and cohort checks |
| Internal experimentation without public redistribution | CONDITIONAL — follow the published dataset terms and retain source-specific provenance |
| Public redistribution of the original archive or extracted upstream catalogue data | NOT APPROVED by this register |
| Commercial model training or commercial redistribution | NOT APPROVED by this register |
| Independent evaluation against astrophysical truth | NOT SUPPORTED — labels are catalogue/literature-derived references, not independent ground truth |

This register does not override the project owner's later rights decision or any dataset-specific contributor licence. Update it when exact catalogue records or written terms are verified.

## 6. Required next actions

1. Complete the exact ALeRCE archive audit and inspect the source-ID fidelity report.
2. Verify all numeric source identifiers against the original catalogue tables where available.
3. Resolve exact VizieR catalogue identifiers and record-level licence fields for MILLIQUAS, ROMABZCAT, CRTS, LINEAR and JAbril.
4. Inspect the exact ASAS-SN source release and its use terms.
5. Record TNS public-data terms and ensure no proprietary records are present.
6. Create an object-level source-group manifest and leakage-safe split after identity ambiguity is reviewed.
7. Keep WKS-02 BLOCKED until provenance, source identity, rights and split evidence are complete.

## 7. References

- Sánchez-Sáez et al. (2021), ALeRCE Light Curve Classifier, Astronomical Journal.
- Zenodo record 4279623, DOI 10.5281/zenodo.4279623.
- CDS General Terms and Conditions, updated 2026-01-07.
- Gaia DR2 Documentation release 1.2, credit and citation instructions.
- SIMBAD service page and ODbL statement.
- TNS FAQ, public/proprietary report access.
