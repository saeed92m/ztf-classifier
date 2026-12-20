# SCoPe corrected audit rerun

The first exact-file run (50606783477) verified the pinned Zenodo bytes and captured the full Parquet schema. The first-pass heuristic did not identify obj_id or the 53 label columns. Direct schema inspection found those fields, so the audit implementation was corrected.

The corrected script now:
- treats ztf_id as a per-light-curve row identifier;
- treats obj_id as the source-group candidate;
- profiles all 53 exact SCoPe label columns;
- measures rows and filters per obj_id;
- counts repeated obj_id/filter pairs;
- checks label-value variation across light curves in the same obj_id;
- summarizes shared exact Gaia, AllWISE and PS1 IDs as candidate identity links;
- does not emit raw source IDs;
- records that no publisher split field exists in the Parquet file;
- records that no per-assertion label-source field was found by schema review.

The corrected tests cover the source grouping, multilabel profile, external-ID links, and the absence of a split field. The exact-head rerun is required before using any object-group counts or label profiles. Training and independent evaluation remain NOT_GRANTED.
