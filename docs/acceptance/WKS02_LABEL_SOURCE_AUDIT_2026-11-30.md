# WKS-02 Label-Source Audit — 2026-11-30

**Status:** BLOCKED — no labelled DR24 cohort approved  
**Scope:** Preview 6 worksheet AP-02-140503, claim WKS-02 only  
**Review method:** 16-role multidisciplinary review framework; this is a role-based analysis, not a claim that 16 external specialists participated or voted.

## 1. Acceptance requirement

WKS-02 requires a pinned public label source and version, source identifiers, taxonomy, label provenance, reproducible association to DR24 records, and retained unmatched/ambiguous cases.

A dataset is not accepted because it is public, because it contains a column called `label`, or because a model/reference service returns a class. Label origin and semantics must be explicit.

## 2. Source findings

### 2.1 ZTF DR24

- IRSA's official DR24 release documents the Objects Table and light-curve products. The project’s current `ztf_dr24_source_subset` manifest requests only `oid`, `ra`, `dec`, and `ngoodobsrel`; it has no class labels.
- The current manifest correctly declares `evaluation_role=metadata_probe`, null label fields, an empty class map, and no prediction column.
- The benchmark runner rejects `metadata_probe` inputs as labelled benchmarks.
- IRSA states that most public data hosted by IRSA have no usage restrictions. Use still requires the relevant ZTF/IRSA citations and acknowledgements. The AWS Open Data Registry lists separate DOIs for the Objects Table (10.26131/IRSA597) and Lightcurves (10.26131/IRSA598).
- **Disposition:** approved public observation source; not a label source.

### 2.2 ALeRCE

- The official ALeRCE TAP documentation describes public TAP access to object, detection, feature and probability tables, including the ZTF schema. It recommends TAP for programmatic queries.
- The repository's frozen v0.2 benchmark contains 150 objects, 15 classes and 10 objects per class. Its labels are explicitly ALeRCE reference/weak labels, not independent astrophysical ground truth.
- The current `alerce_reference` manifest declares `evaluation_role=reference_system`, a reference-system taxonomy, and `is_ground_truth=false`.
- The official TAP access material inspected for this audit does not establish a clear data-file license or redistribution permission for a pinned classification-label export. Public query access alone is not treated as a redistribution license.
- ALeRCE outputs may be useful for a clearly named reference-agreement or weak-label experiment. They must not be reported as independent scientific truth. Any use as a training-label source requires explicit label semantics, a pinned query/retrieval snapshot, a rights review, and a separately held-out independent evaluation design.
- **Disposition:** conditional reference/weak-label candidate only; not approved as the WKS-02 cohort.

### 2.3 Excluded candidate families

- BTS: inactive for this Preview 6 scope; do not acquire or substitute it without a new written Project Owner scope decision.
- StarEmbed: deferred until after Park presentation under the active scope freeze.
- CPVS: outside the Preview 6 acceptance path.
- Model-generated or ALeRCE-predicted labels must not be promoted to ground truth.

## 3. Role-based think-tank findings

1. **Chief Scientist / PI:** require a scientifically meaningful taxonomy and explicit label semantics.
2. **ZTF survey specialist:** keep DR24 source-native identifiers and release context intact.
3. **Variable/transient astrophysicist:** verify that each label denotes the intended astrophysical class, not merely a broker output category.
4. **Time-series statistician:** do not derive labels from light-curve features or use feature thresholds as hidden ground truth.
5. **Astroinformatics engineer:** pin query, schema, source version, row count and hashes.
6. **Cross-match specialist:** keep confirmed, ambiguous, unmatched and rejected associations distinct; do not join by coordinate proximity alone.
7. **ML scientist:** distinguish weak-label imitation from independently validated classification.
8. **Benchmark/validation specialist:** reserve independent labelled objects for evaluation and enforce object-level leakage controls.
9. **Software architect:** represent label source, role, taxonomy and identity association as versioned contracts.
10. **Backend engineer:** make source selection explicit and prevent silent fallback.
11. **MLOps/security specialist:** keep live acquisition behind explicit bounded workflow authorization.
12. **QA/reliability engineer:** test missing labels, unknown classes, duplicate IDs, ambiguous matches and forbidden label promotion.
13. **Scientific UX designer:** display label source and evidence limitations in the application.
14. **Product manager:** do not promise a labelled cohort until its rights and scientific fitness are approved.
15. **Documentation specialist:** keep data cards, manifests and acceptance matrices aligned.
16. **Independent Red Team:** reject any WKS-02 PASS claim without a real cohort, source association evidence and an inspectable provenance package.

## 4. Decision

**WKS-02 remains NOT VERIFIED. No labelled public DR24 cohort is approved.**

Do not create a placeholder labelled manifest, assign synthetic labels, or train a model from the DR24 metadata probe. Do not silently use ALeRCE predictions as independent truth.

The next safe sequence is:

1. Obtain written confirmation of data-use and redistribution terms for any candidate label source.
2. Pin the source version or exact query and retrieval timestamp.
3. Freeze taxonomy, class mapping and label semantics.
4. Build a small, bounded association pilot between labelled source IDs and DR24 OIDs.
5. Record confirmed, ambiguous, unmatched and rejected associations with evidence.
6. Validate duplicates and object-level train/calibration/test separation.
7. Only then create the immutable labelled-cohort manifest and proceed to WKS-05.

Heavy external acquisition must remain disabled until resource bounds, query limits, expected storage and retry behavior have been reviewed and the run is explicitly authorized through the approved workflow.

## 5. References

- Park worksheet AP-02-140503, Section 2-10.
- Project manifest: `configs/benchmarks/ztf_dr24_source_subset.json`.
- Project manifest: `configs/benchmarks/alerce_reference.json`.
- Project data card: `docs/DATA_CARD.md`.
- IRSA DR24 release notes: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/dr24/ztf_release_notes_dr24.pdf
- IRSA data-use terms: https://irsa.ipac.caltech.edu/data_use_terms.html
- ZTF Open Data Registry and product DOIs: https://registry.opendata.aws/ztf/
- ALeRCE TAP access guide: https://science.alerce.online/services/accessing-data-tap/
- ALeRCE TAP service metadata: https://tap.alerce.online/tap
