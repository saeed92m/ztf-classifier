# SCoPe exact-file audit execution record

- Workstream: AP-02-140503 / WKS-02
- Source: ZTF Source Classification Project (SCoPe)
- Zenodo record: 20057104, version 1.1.2
- Data file: training_set.parquet
- Publisher size: 436,156,804 bytes
- Publisher MD5: d310d280134cd3f09e4ceab9799bf3a9
- Publisher record licence: CC BY 4.0
- Audit script: scripts/research/audit_scope_training_set.py
- Workflow: .github/workflows/wks02-scope-file-audit.yml

## Scope

The workflow downloads only the pinned Parquet file. It checks the publisher size and MD5, calculates SHA-256, records the final retrieval URL and timestamp, and inspects Parquet schema, row groups, null counts, candidate identifiers, label values, split fields, band fields, and provenance fields.

The raw Parquet file is temporary. The workflow removes it before uploading compact JSON and Markdown evidence. It does not commit source data to Git.

## Scientific controls

- Column-name detection is diagnostic. It does not prove a physical-source identity or label meaning.
- Repeated source IDs may represent separate light curves. They are not automatically duplicate records.
- If the file has no split field, the audit must report that published split leakage cannot be measured from the file.
- SCoPe uses ontological and phenomenological labels. Do not force them into the frozen 15-class project taxonomy.
- No source label is promoted to independent astrophysical ground truth.
- Training and independent-evaluation approval remain NOT GRANTED until label provenance, identity grouping, rights, crosswalk, and group-safe splits pass review.

## Current execution state

This record describes the audit procedure only. It does not claim that the download, checksum, Parquet inspection, source identity review, or WKS-02 acceptance has passed. The exact-head workflow artifact is the authority for measured results.
