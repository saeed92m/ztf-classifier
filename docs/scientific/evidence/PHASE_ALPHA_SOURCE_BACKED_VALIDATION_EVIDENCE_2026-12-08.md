# Phase Alpha source-backed validation evidence — 2026-12-08

**Disposition:** SOURCE ACQUISITION PASS; SCIENTIFIC COHORT APPROVAL NOT GRANTED  
**PR source head:** `b99c71243b7fad41b287440536f0160f7b00afc2`  
**Evidence-trigger commit:** `5401c28bcc010cf5880c09c09e1aaa85b3510392`  
**Workflow:** [Scientific Validation run 48101074395](https://github.com/saeed92m/ztf-classifier/actions/runs/48101074395)

## 1. Exact execution and jobs

The heavy workflow ran from a branch created from the PR #399 head. The only additional commit added a trigger/evidence note. No application code, source registry, model, or acceptance threshold changed.

| Job | Result | Evidence |
|---|---|---|
| Validate benchmark and lifecycle contracts | PASS | Run 48101074395 |
| Snapshot StarEmbed and LEAVES sources | PASS | Artifact 16187131290 |
| Source provenance endpoint probe | PASS | Artifact 16185841712 |
| DR24 and live ALeRCE source-backed evidence | PASS | Artifact 16185826923 |
| Frozen historical ALeRCE reference | SKIPPED in this run | Reused verified artifact from run 48013611385; see §5 |

The overall workflow completed successfully. The skipped historical-reference job is covered by a separate successful run and a retained artifact. This is not a model-validation pass.

## 2. DR24 and live ALeRCE source evidence

Artifact: `scientific-validation-external-source-evidence.zip`  
Artifact ID: `16185826923`  
Artifact SHA-256: `7f9f5dc1d4bb033e4ca3d5d98974bec768dbe80b8ce9a41637f6b3a10fa8f205`

### DR24 Objects Table

- Source: IRSA ZTF DR24 Objects Table HATS.
- Release date: 2026-01-22.
- Selection: first 150 OIDs from the HATS secondary index, ordered lexicographically.
- Returned rows: 150.
- Response SHA-256: `4cc5827cd077252ceca99af587e4091e5cb5b4e7ca00a45d0d3a07bbfaaa52c7`.
- Query manifest SHA-256: `c46fd2bc5ff3feca43908b1286236898be27e6b4a4f4a20c202542aba3fcce71`.
- Source partition manifest SHA-256: `6e3a51185fede2660bd0d0479fc85270fcb6215e50b75c6c5d781b1341122806`.

This is a deterministic source-acquisition subset. It is not a representative sky sample, a labelled cohort, or an independent test set.

### Live ALeRCE reference

- Endpoint: `https://tap.alerce.online/tap`.
- Query: top-ranked `lc_classifier` probability rows, ordered by OID and classifier version.
- Returned rows: 150.
- Response SHA-256: `5ecdeff0edc52bd7ba920acdf2a28847aa0ed7826d48c15671b1c3db493b8e7d`.
- Query manifest SHA-256: `91a240499972df6b6b64d16a88d635dd1ca2f5e2b9cc216ad6f8835af66b083b`.
- Raw VOTable SHA-256: `18d5b301b17db0a35ddcf4d03195e7e884ed019b15031295d93ad51bccc6c731`.

ALeRCE output is a reference-system result. It is not independent ground truth. The TAP interface was reachable, but no blanket dataset redistribution licence was identified in the inspected public TAP documentation.

## 3. Pinned label-source snapshot

Artifact: `phase-alpha-label-source-snapshot.zip`  
Artifact ID: `16187131290`  
Artifact SHA-256: `2584d326e8fcc23b7fdcd022ccddfdf9bb9f385ee631eec07e86187dcf016aa0`

### StarEmbed ZTF_40k

- Revision: `33046797fb619f93a991aa4e38a9dc36f27e2d24`.
- All five Parquet file hashes matched the pinned registry.
- Total rows: 42,585.
- Status: `PINNED_FILES_VERIFIED`.

Limitations remain:
- The paper describes ZTF DR23, while a public preparation script refers to DR14.
- Publisher split overlap remains disqualifying for direct use.
- The source is not approved for training until the separately audited group-safe derivative is revalidated.

### LEAVES DR1

- Download status: HTTP 200.
- Rows: 1,112,515.
- File size: 34,523,288 bytes.
- SHA-256: `ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8`.
- Unique source IDs: 1,100,564.
- Conflicting source IDs: 81.
- Exact duplicate rows: 0.
- Null IDs and null classes: 0.
- Status: `SOURCE_FILE_SNAPSHOTTED`.

The 81 conflicts require a declared label-resolution policy. Do not silently choose a class or merge hierarchical labels into another taxonomy.

## 4. Source provenance probe

Artifact: `scientific-validation-provenance.zip`  
Artifact ID: `16185841712`  
Artifact SHA-256: `db0f4615b53fedd433ab27672465d9438df244f929f51d4b71d2a1bdfcc75b9e`

Five registered sources were reachable:
- StarEmbed ZTF_40k.
- LEAVES DR1.
- ZTF DR24.
- Gaia DR4 documentation.
- ALeRCE TAP capabilities.

The probe records source terms, allowed use, attribution, version, HTTP status and response hash. Reachability and response hashes are provenance evidence only. They do not validate labels, identity, model performance, or ground truth.

## 5. Frozen historical ALeRCE reference

A separate successful Scientific Validation run [48013611385](https://github.com/saeed92m/ztf-classifier/actions/runs/48013611385) completed all four jobs, including the immutable historical reference job.

- Artifact ID: `16146327635`.
- Artifact ZIP SHA-256: `c76bace981600093c5c237f79e85ba99579493c535d51ce341c205a6b1b089cd`.
- Benchmark: `alerce_reference_frozen_20200609`.
- Zenodo record: `4279623`.
- Archive MD5: `f0c8c47fb530613718a3cf0c4678a3e4`.
- Archive SHA-256: `427c258d7c53d8709845818add42af71968887f81271b39e568ba7e384952878`.
- Required members verified: 3.

The archive was downloaded and verified in that successful run. The archive itself was removed before artifact upload; the compact evidence manifest is retained. The 2026-12-08 run 48101074395 skipped this 1.18 GB acquisition step because it is an explicit heavy workflow stage. The prior successful artifact is the retained evidence for this immutable reference.

## 6. Scientific disposition

**Source acquisition and provenance: PASS.**  
**Training cohort approval: NOT_GRANTED.**  
**Calibration cohort approval: NOT_GRANTED.**  
**Independent test cohort approval: NOT_GRANTED.**  
**Model performance validation: NOT_EVALUATED.**

Reasons:
1. StarEmbed has unresolved publisher split overlap and a DR23/DR14 lineage caveat.
2. LEAVES has 81 conflicting source IDs.
3. ALeRCE predictions are reference outputs, not independent ground truth.
4. The 150-row DR24 subset is lexicographic and unlabelled.
5. Physical-source identity and leakage-safe source grouping are not approved.
6. No independent labelled cohort, locked calibration cohort, or untouched test cohort is approved.
7. No real-data model training or independent performance evaluation was performed by this workflow.

The successful workflow closes the skipped source-acquisition gap. It does not close the scientific model-validation gate. Preserve the fail-closed status and do not report Phase Alpha or Preview 6 as scientifically validated.
