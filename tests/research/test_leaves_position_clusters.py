from __future__ import annotations

import unittest

import pandas as pd

from scripts.research.cluster_wks02_leaves_dr24_candidates import (
    analyze_sample,
    angular_separation_arcsec,
    connected_components,
)


class LeavesPositionClusterTests(unittest.TestCase):
    def test_sub_arcsecond_duplicate_oids_cluster(self) -> None:
        group = pd.DataFrame([
            {"dr24_ra_deg": 10.0, "dr24_dec_deg": 20.0},
            {"dr24_ra_deg": 10.0 + 0.05 / 3600, "dr24_dec_deg": 20.0},
        ])
        self.assertLess(angular_separation_arcsec(10.0, 20.0, 10.0 + 0.05 / 3600, 20.0), 0.2)
        self.assertEqual(len(connected_components(group, 0.2)), 1)

    def test_distinct_position_clusters_remain_ambiguous(self) -> None:
        group = pd.DataFrame([
            {"dr24_ra_deg": 10.0, "dr24_dec_deg": 20.0},
            {"dr24_ra_deg": 10.0 + 0.8 / 3600, "dr24_dec_deg": 20.0},
        ])
        self.assertEqual(len(connected_components(group, 0.2)), 2)

    def test_no_candidates_is_not_a_match(self) -> None:
        # The production integration test covers full CSV inputs. This test
        # validates the primitive used to produce an empty component set.
        self.assertEqual(connected_components(pd.DataFrame(columns=["dr24_ra_deg", "dr24_dec_deg"]), 0.2), [])

    def test_angular_separation_is_symmetric(self) -> None:
        a = angular_separation_arcsec(1.0, -2.0, 1.00001, -2.00001)
        b = angular_separation_arcsec(1.00001, -2.00001, 1.0, -2.0)
        self.assertAlmostEqual(a, b, places=10)


if __name__ == "__main__":
    unittest.main()
