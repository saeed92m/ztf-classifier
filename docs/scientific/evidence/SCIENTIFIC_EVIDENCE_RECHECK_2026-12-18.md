# Scientific evidence recheck — 2026-12-18

## Purpose

Re-run the bounded source-backed evidence workflow against the current Preview 6 code line after the active-gate scope correction was merged.

## Provenance

- Repository: `saeed92m/ztf-classifier`
- Main parent revision: `175ce097f19174160bfd6a670973f227b18667cd`
- Execution branch: `ci/heavy/scientific-validation/recheck-main-20261218`
- Trigger: owner-authorized bounded scientific evidence recheck
- The branch change is this evidence-record document only. It does not change application code, data, model, taxonomy, feature schema, thresholds, or acceptance criteria.

## Required outputs

- DR24 source-subset response and immutable evidence manifest.
- ALeRCE live reference response and immutable evidence manifest.
- Source-provenance probe report.
- Frozen ALeRCE 2020-06-09 publisher snapshot manifest, including archive MD5, SHA-256, and member count.
- Exact workflow run, job, artifact, source revision, and artifact digest references.

## Interpretation limits

- Source reachability and response hashes are provenance evidence, not scientific benchmark validation.
- ALeRCE classifier labels remain reference-system outputs, not independent ground truth.
- The frozen publisher archive manifest does not approve the current labelled cohort, taxonomy, source identity, or leakage-safe split.
- Missing or ineligible benchmark evidence remains blocked. No WKS claim is accepted by this recheck.
- Preview 6 and Stable publication remain NO-GO until the full submitted worksheet is supported by exact-release practical evidence.
