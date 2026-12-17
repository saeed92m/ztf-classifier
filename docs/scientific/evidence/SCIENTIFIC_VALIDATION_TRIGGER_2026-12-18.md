# Scientific validation execution trigger — 2026-12-18

This document supports a controlled GitHub Actions push to the dedicated branch
`ci/heavy/scientific-validation/recheck-main-20261218`.

The push is required because the Scientific Validation workflow runs source-backed
acquisition only on an explicitly dispatched run or a push to its dedicated
`ci/heavy/scientific-validation/**` branch family. The GitHub connector does not
expose the workflow-dispatch operation.

The trigger does not alter application code, scientific methods, benchmark
definitions, labels, model artifacts, thresholds, or worksheet acceptance criteria.
It requests only the existing bounded workflow operations:
- DR24 and ALeRCE source-backed evidence acquisition;
- source-provenance endpoint probe;
- frozen ALeRCE 2020-06-09 publisher snapshot verification.

The workflow artifacts must be inspected. A successful job or reachable source
does not establish labelled-cohort approval or scientific release acceptance.
