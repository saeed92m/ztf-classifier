# DR24 checkpoint restore: epoch CSV column-order audit

**Date:** 2026-12-16  
**Restore workflow:** [Run 49729726291](https://github.com/saeed92m/ztf-classifier/actions/runs/49729726291)  
**Original acquisition revision:** `2e70aa4e6f6e7a2be6681b89d134c8a22b419a0d`  
**Original artifact:** `16472160197`

## Result

The workflow restored the original artifact and resumed all 20 checkpoints. The resume step completed. The strict final assertion failed because the epoch CSV column order changed.

The failure is real. The SHA-256 check was not weakened.

## Verified evidence

| Check | Result |
|---|---:|
| Requested OIDs | 200 |
| Returned OIDs | 200 |
| Missing OIDs | 0 |
| Restored batches | 20 / 20 |
| Catalog queries before / after | 20 / 20 |
| Query attempts before / after | 20 / 20 |
| Epoch rows | 21,365 |
| Summary hash | Unchanged |
| QC hash | Unchanged |
| Epoch CSV hash | Different before normalization |

The original and resumed epoch CSV files both contain 21,365 rows and 2,097,285 bytes. A row-by-row comparison by column name found no value differences.

Original epoch CSV SHA-256:

`5c61ed8e40310896b2ce3729fbff195dad36d1b9bf53f3feb39ac72b61235428`

Resumed epoch CSV SHA-256 before normalization:

`bd75d6c49b4941ee34d48a8b66bf3d4c9a30d7fbac067c774b036415161cd744`

The original column order is:

`objectid, filterid, fieldid, rcid, hmjd, mag, magerr, clrcoeff, catflags`

The resumed file used alphabetical column order:

`catflags, clrcoeff, fieldid, filterid, hmjd, mag, magerr, objectid, rcid`

## Root cause

The sampler writes each checkpoint JSON with `sort_keys=True`. This sorts the keys in every epoch dictionary.

On resume, Python loads the sorted dictionaries. The sampler then calls:

`pd.DataFrame(epochs)`

Pandas uses the first dictionary's key order as the DataFrame column order.

The original retrieval path uses the source payload column order. The resume path uses alphabetical key order. The row values remain the same. The CSV header order changes.

## Correction

Two corrections are in progress:

1. The DR24 sampler on Draft PR #402 now has a declared epoch column list based on `PAYLOAD_COLUMNS`. It builds the DataFrame with that explicit list. A regression test covers checkpoint dictionaries that have alphabetical key order.
2. The main-branch restore workflow will normalize the legacy resumed CSV by reordering fields only. It will not transform values or row order. It will record the source and canonical column order in the retrieval manifest. The final assertion will still require the original SHA-256.

## Scientific limits

The restore result remains a bounded diagnostic. It does not establish an atomic live-catalogue snapshot. OID identity does not establish physical-source identity. It does not approve a training cohort or validate a model.

**Current decision:** `REVISE`. Do not mark the restore as passed until the corrected workflow completes and the normalized epoch CSV matches the original SHA-256.
