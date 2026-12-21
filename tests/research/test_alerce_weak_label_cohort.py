from __future__ import annotations

import unittest

from scripts.research.build_alerce_weak_label_cohort import assign_group_splits


class ALeRCEWeakLabelCohortTests(unittest.TestCase):
    def setUp(self) -> None:
        self.rows = [
            {
                "oid": "A1",
                "classALeRCE": "SNIa",
                "source": "TNS",
                "id_source": "SN 2020aa",
            },
            {
                "oid": "A2",
                "classALeRCE": "SNIa",
                "source": "TNS",
                "id_source": "SN 2020aa",
            },
            {
                "oid": "B1",
                "classALeRCE": "SNIa",
                "source": "TNS",
                "id_source": "SN 2020bb",
            },
            {
                "oid": "C1",
                "classALeRCE": "AGN",
                "source": "MILLIQUAS",
                "id_source": "QSO 1",
            },
            {
                "oid": "D1",
                "classALeRCE": "AGN",
                "source": "GAIADR2VS",
                "id_source": "1.0e+18",
            },
            {
                "oid": "E1",
                "classALeRCE": "AGN",
                "source": "GAIADR2VS",
                "id_source": "1.1e+18",
            },
        ]

    def test_grouped_oids_stay_in_one_split(self) -> None:
        mapping = {
            "mappings": [
                {
                    "alerce_oid": "D1",
                    "resolution_status": "RECOVERED",
                    "recovered_source_native_id": "10000000000000001",
                },
                {
                    "alerce_oid": "E1",
                    "resolution_status": "RECOVERED",
                    "recovered_source_native_id": "10000000000000002",
                },
            ]
        }
        split, _assignments, details = assign_group_splits(
            self.rows, set(), mapping, seed="test"
        )
        self.assertEqual(split["A1"], split["A2"])
        self.assertEqual(details["summary"]["cross_split_group_overlap_count"], 0)

    def test_benchmark_group_is_excluded_as_a_whole(self) -> None:
        mapping = {"mappings": []}
        split, _, details = assign_group_splits(self.rows, {"A1"}, mapping, seed="test")
        self.assertEqual(split["A1"], "excluded_benchmark_overlap")
        self.assertEqual(split["A2"], "excluded_benchmark_overlap")
        self.assertEqual(
            details["summary"]["benchmark_oids_present_in_source_labels"], 1
        )

    def test_absent_benchmark_oids_are_reported_without_failing(self) -> None:
        mapping = {"mappings": []}
        split, _, details = assign_group_splits(
            self.rows, {"NOT_IN_ALERCE"}, mapping, seed="test"
        )
        self.assertNotIn("NOT_IN_ALERCE", split)
        self.assertEqual(
            details["summary"]["benchmark_oids_present_in_source_labels"], 0
        )
        self.assertEqual(
            details["summary"]["benchmark_oids_absent_from_source_labels"], 1
        )
        self.assertIn(split["A1"], {"train", "validation", "test"})

    def test_unresolved_numeric_source_is_quarantined(self) -> None:
        mapping = {"mappings": []}
        split, _, details = assign_group_splits(self.rows, set(), mapping, seed="test")
        self.assertEqual(split["D1"], "excluded_unresolved_identifier")
        self.assertEqual(details["summary"]["unresolved_numeric_oids_excluded"], 2)

    def test_split_is_deterministic(self) -> None:
        mapping = {"mappings": []}
        first = assign_group_splits(self.rows, set(), mapping, seed="test")[0]
        second = assign_group_splits(self.rows, set(), mapping, seed="test")[0]
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
