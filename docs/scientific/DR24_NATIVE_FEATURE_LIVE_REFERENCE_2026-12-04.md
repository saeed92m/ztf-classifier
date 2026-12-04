# DR24 native feature live reference — 2026-12-04

**WKS relevance:** WKS-01 source acquisition; WKS-03 quality selection; WKS-04 feature implementation  
**Disposition:** `BOUNDED_LIVE_IMPLEMENTATION_CHECK_PASS`; not a representative scientific validation.

## Reproducible execution

- Workflow: [DR24 API Live Smoke](https://github.com/saeed92m/ztf-classifier/actions/runs/47390826816)
- Run ID: `47390826816`
- Code revision: `cee8be2309a766f0bb76579f72ed89ef530c5429`
- Artifact ID: `15870911131`
- Artifact archive SHA-256: `ee5b4dcfcc3167038621a4163cc532af5883e005dbf81cf08160e2c732d0bacd`
- Source: IRSA ZTF DR24 Lightcurves HATS
- Index: `objectid`

The live workflow passed. It retrieved three pinned OIDs and reproduced their expected raw payload hashes. It also retrieved a two-OID batch with no missing OIDs.

## Object-level evidence

| OID | Filter | Field | RCID | Epochs | `catflags=0` epochs | Raw payload SHA-256 |
|---:|---|---:|---:|---:|---:|---|
| 264114400013085 | g | 264 | 55 | 78 | 71 | `735ee15135670a1a28b03b76edfb394e9c0c193d528f3da56ebb593468baf2a0` |
| 264214400000912 | r | 264 | 55 | 123 | 115 | `a37f6fa2ee91009805b6fab3a5563b793cba9e84f6a82ec333bae507442c70ae` |
| 278115200026587 | g | 278 | 57 | 216 | 191 | `03d865e1ce0dc76c721eb09534f0441370c45d4fbb1fffb715e5433899d2ed5f` |

Total returned epochs: **417**. The observed point flags in this fixed sample were `0` and `32768`.

## Independent numerical checks

For each object, the integration test called the DR24 native feature endpoint with `strict_clean`. It then independently recomputed these basic statistics directly from the returned raw epochs with NumPy:

- observation count;
- mean and median native magnitude;
- sample standard deviation;
- inverse-variance weighted mean;
- median absolute deviation;
- peak-to-peak amplitude;
- RMS about the weighted mean;
- HMJD baseline.

All comparisons passed with absolute tolerance (10^{-10}). This is an independent calculation of the basic feature values from the same raw observations; it is not an independent astrophysical truth set.

The feature endpoint returned the 56-slot `ztf-dr24-native-feature-v1` schema. It retained HMJD and native DR24 magnitudes. It did not apply time conversion, color correction or cross-OID grouping. Each output reported `classification_status=NOT_EVALUATED`.

## Acceptance boundary

- **WKS-01:** this three-OID API acquisition subtask passes. It does not prove complete DR24 acquisition or application-wide source selection.
- **WKS-03:** the strict-clean selection is exercised on these three curves. This does not establish a production quality policy or quantify selection bias across the survey.
- **WKS-04:** basic numerical feature implementation passes this bounded live reference. Periodicity still requires its separate independent numerical tests and broader real-data validation.
- No physical-source identity is inferred across OIDs.
- No model was trained or invoked.
- No classifier performance, calibration, abstention, anomaly detection, SHAP or independent scientific evaluation is established.

The raw light curves are not committed to Git. The compact manifest is retained in the workflow artifact.
