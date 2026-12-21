# ALeRCE TAP diagnostic rerun

- Purpose: preserve source responses and inspect an unfiltered sample when the registered ALeRCE reference query returns zero rows.
- Code revision containing diagnostics: `5f8b45649e295159b379ff218555fa73569a502c`.
- Triggering commit: this documentation-only commit on the authorized heavy-validation branch.
- The diagnostic code preserves the primary VOTable before validation and, on an empty result, records an unfiltered `ztf.probability` sample plus classifier-name counts.
- It does not relax the registered classifier, object-ID, or ranking criteria.
- No new source result is claimed until GitHub Actions completes and its artifacts are inspected.
