# Scientific validation source-run trigger — 2026-12-08

Purpose: execute the repository's existing heavy source-backed scientific-validation jobs on the exact Phase Alpha PR #399 source tree.

Branch: `ci/heavy/scientific-validation/dr24-alerce/phase-alpha-20261208`
Base PR head: `b99c71243b7fad41b287440536f0160f7b00afc2`

Expected jobs:
- DR24 and live ALeRCE bounded source evidence.
- Pinned StarEmbed and LEAVES source snapshot verification.
- Source provenance endpoint probe.

This trigger does not approve a dataset, establish independent ground truth, approve training/calibration/test cohorts, or change the frozen v0.2.0 baseline. Any unavailable or failed source must remain NOT_VERIFIED or BLOCKED. No raw source data is committed to Git.
