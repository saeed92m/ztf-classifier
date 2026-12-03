# DR24 source-evidence execution

**Purpose:** Run the source-backed DR24 and ALeRCE evidence workflow against the exact Preview 6 full-scope candidate commit.

**Candidate commit:** `931594fbcb21fd2319d571714a8be100b4b34e69`

**Workflow:** `.github/workflows/scientific-validation.yml`

**Expected evidence:** Query inputs, source response files, retrieval timestamps, source metadata, row counts, and SHA-256 hashes. The workflow artifact is evidence of source access and retrieval only. It does not establish scientific validity, model accuracy, or acceptance of a training cohort.

**Release policy:** No model, baseline, dataset, or acceptance threshold changes are authorized by this run.
