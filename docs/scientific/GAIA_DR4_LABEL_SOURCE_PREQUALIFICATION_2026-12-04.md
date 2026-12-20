# Gaia DR4 label-source prequalification — 2026-12-04

## Decision

**Candidate status: PREQUALIFIED FOR A SMALL, READ-ONLY SOURCE AND CROSS-MATCH AUDIT.  
Training status: NOT APPROVED.  
Independent ground-truth status: NOT ESTABLISHED.**

This note records a source prequalification for Phase Alpha WKS-02. It does not authorize dataset ingestion, redistribution, model training, replacement of the frozen v0.2.0 baseline, or a change to the project taxonomy.

## Why this source is worth auditing

Gaia DR4 was released on 2026-12-02. The official ESA documentation describes 66 months of Gaia observations (2014-07-25 through 2020-01-20), epoch photometry and other epoch products, and a supervised variability catalogue covering 36 published best classes from a larger set of 48 trained variability classes. The DR4 overview reports approximately 27 million classified variable stars.

The supervised-classification paper reports that the model input used Gaia photometric time series, mean spectrophotometry and astrometry. It used 158 unique features. This is an independent survey/instrument input path from ZTF photometry, but it does not by itself establish that each class label is correct or that all underlying literature labels are independent of every ZTF publication.

Primary references:
- ESA, Gaia DR4 Documentation release 1.0: https://gea.esac.esa.int/archive/documentation/GDR4/
- Gaia DR4 credit and citation instructions: https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/
- Chornay et al., *Gaia Data Release 4: Supervised Classification of Variable Sources*, arXiv:2612.02893: https://arxiv.org/abs/2612.02893

The ESA DR4 instructions state that Gaia data are open and free to use when ESA/Gaia/DPAC is credited. Use the official ESA archive as the authoritative source. Do not infer the DR4 licence from metadata for a different release or from a third-party mirror. Preserve the required acknowledgements, citations, release identifier and exact source URLs.

## Label semantics and scientific limitations

The DR4 classification paper states that its training sets were assembled by cross-matching Gaia sources with literature catalogues. It also states that:
- literature labels inherit the biases and limitations of their source catalogues;
- some classifications can be mistaken or contradictory;
- earlier Gaia catalogues are included in the literature cross-match, so some dependence on previous Gaia releases exists;
- a random unlabelled “OTHER” set was added as a semi-supervised class;
- the final classifier is not a hierarchical classifier, even where astrophysical classes have parent/child relations;
- the class scores are not automatically calibrated probabilities and may be overconfident;
- no separate, independent validation set was available after the model-selection procedure, so the authors expect some positive bias in the performance estimate.

The paper specifically warns that some AGN and RR scores can be wrong by about an order of magnitude in odds at extreme values. Its reported class assignments must therefore be treated as published classifier outputs or weak reference labels, not as spectroscopic ground truth.

The training-source references and sample counts are documented in the paper's Appendix B. Any downstream cohort must preserve the class, original literature reference, source-level ambiguity and the distinction between:
1. a literature-catalogue label;
2. a Gaia DR4 classifier score or best-class assignment;
3. a spectroscopic or otherwise independently adjudicated classification.

These three evidence types must not be collapsed into one label field.

## Compatibility with the ZTF product

Gaia DR4 time-series coverage ends on 2020-01-20. ZTF observations overlap only part of the Gaia observing interval. The temporal overlap is useful for a cross-survey sample, but it is not proof of object identity.

Gaia DR4's 158-feature schema is not the ZTF feature schema. It contains Gaia-specific photometry, astrometry, spectrophotometry, environment and scan-related features. Do not map Gaia feature values into the frozen ZTF v0.2.0 42-feature schema. For a ZTF classifier, recompute ZTF features from ZTF observations and use Gaia only as a provenance-bearing external label/reference source.

The Gaia taxonomy also differs from the frozen ZTF/ALeRCE benchmark taxonomy. A versioned mapping table is required. Unmapped, ambiguous, composite and out-of-scope classes must remain explicitly unassigned; do not force them into an existing ZTF class.

## Required read-only audit before any training decision

1. Pin the official Gaia DR4 release, table identifiers, documentation version, query text and query timestamp.
2. Select a deterministic sample of ZTF DR24 OIDs with valid coordinates and observation epochs. Include both likely Gaia matches and controls without a candidate match.
3. Query Gaia DR4 source identifiers, positions, proper motions, astrometric uncertainties, epoch reference and classification fields for that sample.
4. Propagate Gaia positions to a declared comparison epoch when proper motion is available. Record both unpropagated and propagated separations.
5. Preserve every candidate neighbour. Record nearest and second-nearest separations, ambiguity, duplicate links, missing proper motion, crowding/blending flags and the reason for each accepted or rejected association.
6. Do not use a fixed one-arcsecond threshold as an assumed truth criterion. Predeclare an uncertainty-aware matching rule and test its false-match behaviour against a control sample.
7. Trace each Gaia class assignment to the source paper's training/reference evidence where possible. Record whether the object was a training source, a cross-match-only reference, or a classifier-only candidate if the archive exposes that distinction.
8. Save raw query results, row counts, table schema, query text, release identifiers, file hashes, source references and an inclusion/exclusion ledger.
9. Keep Gaia catalogue labels and Gaia classifier predictions in separate fields. Do not call either one independent ground truth.
10. Run a leakage audit at physical-object/source-group level before any split. Keep training, calibration and independent evaluation groups disjoint.

## Acceptance gate

The source can be reconsidered for a **weak-label training cohort** only after:
- the official source snapshot and its provenance are pinned;
- the source-use terms and required attribution are recorded;
- the Gaia–ZTF identity audit has measured ambiguity and false-match behaviour;
- the class mapping and out-of-scope policy are approved;
- catalogue labels, Gaia model predictions and independently confirmed labels are separated;
- group-aware training/calibration/test partitions are reproducible.

An independent scientific evaluation must use a separate reference set whose labels are not simply the same Gaia classifier predictions used to train the ZTF model. Suitable independent evidence may include documented spectroscopic classifications with verified rights and object identity.

## Current conclusion

Gaia DR4 is a strong new candidate for WKS-02 because its official data release is public, its taxonomy is broad, its classification methodology is documented, and its input observations come from a different survey. It is **not yet an approved training dataset** and is **not an independent ground-truth set**. No model training or baseline change is authorized by this prequalification.
