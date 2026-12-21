# Owner-authorized scientific validation execution

- Date: 2026-12-21
- Authorization: Repository owner explicitly approved the heavy source-backed validation workload after the workflow's documented upper bound of 210 GitHub Actions runner-minutes was disclosed.
- Trigger: Push to `ci/heavy/scientific-validation/authorized-20261221-run1`.
- Code revision at initial trigger: `3cad2df687af0a4b0067f8e6a48dd56eecd8f089`.
- Scope:
  1. DR24 and ALeRCE source-backed evidence acquisition (45-minute job timeout).
  2. Frozen historical ALeRCE reference verification (150-minute job timeout).
  3. Source provenance acquisition and scientific gate readiness (15-minute job timeout).
- Evidence policy: Record workflow IDs, artifact IDs, hashes, job conclusions, and limitations after GitHub Actions reports them. A successful workflow is not, by itself, independent scientific validation.
- Status at record creation: Execution requested; no heavy-job result is claimed.
- Safety boundary: This branch is isolated. No PR merge, release, production-data change, or baseline replacement is authorized by this record.
