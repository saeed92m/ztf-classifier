from __future__ import annotations

import unittest

import pandas as pd

from scripts.research.wks02_dr24_cluster_photometric_validation import (
    angular_separation_arcsec,
    pairwise_same_filter,
    summarize_lightcurve,
)


class Dr24PhotometricValidationTests(unittest.TestCase):
    def test_summary_uses_only_valid_zero_catflags_epochs(self) -> None:
        frame = pd.DataFrame(
            {
                "hmjd": [1.0, 2.0, 3.0, 4.0],
                "mag": [15.0, 15.2, 15.4, 99.0],
                "magerr": [0.1, 0.1, 0.2, 0.1],
                "clrcoeff": [0.0, 0.0, 0.0, 0.0],
                "catflags": [0, 0, 0, 1],
            }
        )
        result = summarize_lightcurve(frame, 4)
        self.assertEqual(result["retrieved_epoch_count"], 4)
        self.assertEqual(result["good_epoch_count"], 3)
        self.assertAlmostEqual(result["median_mag_good"], 15.2)
        self.assertAlmostEqual(result["p95_p05_mag_good"], 0.38, places=2)

    def test_angular_separation_is_symmetric(self) -> None:
        a = angular_separation_arcsec(10.0, 20.0, 10.00001, 20.00002)
        b = angular_separation_arcsec(10.00001, 20.00002, 10.0, 20.0)
        self.assertAlmostEqual(a, b, places=10)

    def test_same_filter_pair_metrics_are_descriptive(self) -> None:
        records = [
            {
                "canonical_position_cluster_sha256": "cluster",
                "filter": "g",
                "source_id": "ASASSN-V J0001",
                "dr24_oid": "100",
                "objra": 10.0,
                "objdec": 20.0,
                "median_mag_good": 15.0,
                "p95_p05_mag_good": 0.8,
                "good_epoch_count": 50,
                "hmjd_min_good": 1.0,
                "hmjd_max_good": 10.0,
                "fieldid": 100,
                "rcid": 1,
            },
            {
                "canonical_position_cluster_sha256": "cluster",
                "filter": "g",
                "source_id": "ASASSN-V J0001",
                "dr24_oid": "101",
                "objra": 10.0 + 0.05 / 3600,
                "objdec": 20.0,
                "median_mag_good": 15.2,
                "p95_p05_mag_good": 0.9,
                "good_epoch_count": 40,
                "hmjd_min_good": 5.0,
                "hmjd_max_good": 12.0,
                "fieldid": 200,
                "rcid": 2,
            },
        ]
        pairs = pairwise_same_filter(records)
        self.assertEqual(len(pairs), 1)
        self.assertAlmostEqual(pairs[0]["absolute_median_mag_difference"], 0.2)
        self.assertAlmostEqual(pairs[0]["absolute_p95_p05_amplitude_difference"], 0.1)
        self.assertAlmostEqual(pairs[0]["good_epoch_time_overlap_days"], 5.0)


if __name__ == "__main__":
    unittest.main()
