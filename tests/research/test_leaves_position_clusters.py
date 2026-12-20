from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from scripts.research.cluster_wks02_leaves_dr24_candidates import (
    analyze_sample,
    angular_separation_arcsec,
    connected_components,
)


class LeavesPositionClusterTests(unittest.TestCase):
    def test_sub_arcsecond_duplicate_oids_cluster(self) -> None:
        rows = [
            {"dr24_ra_deg": "10.0", "dr24_dec_deg": "20.0"},
            {"dr24_ra_deg": str(10.0 + 0.05 / 3600), "dr24_dec_deg": "20.0"},
        ]
        self.assertLess(
            angular_separation_arcsec(10.0, 20.0, 10.0 + 0.05 / 3600, 20.0), 0.2
        )
        self.assertEqual(len(connected_components(rows, 0.2)), 1)

    def test_distinct_position_clusters_remain_ambiguous(self) -> None:
        rows = [
            {"dr24_ra_deg": "10.0", "dr24_dec_deg": "20.0"},
            {"dr24_ra_deg": str(10.0 + 0.8 / 3600), "dr24_dec_deg": "20.0"},
        ]
        self.assertEqual(len(connected_components(rows, 0.2)), 2)

    def test_candidate_sample_classifies_single_cluster(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = root / "sample.csv"
            candidates = root / "candidates.csv"
            with sample.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["source_id", "label_class"])
                w.writeheader()
                w.writerow({"source_id": "S1", "label_class": "E"})
                w.writerow({"source_id": "S2", "label_class": "LPV"})
            fields = [
                "source_id",
                "dr24_oid",
                "dr24_ra_deg",
                "dr24_dec_deg",
                "filtercode",
                "separation_arcsec",
                "within_1_arcsec",
                "shared_oid_candidate",
            ]
            with candidates.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=fields)
                w.writeheader()
                w.writerow(
                    {
                        "source_id": "S1",
                        "dr24_oid": "1",
                        "dr24_ra_deg": "10",
                        "dr24_dec_deg": "20",
                        "filtercode": "zg",
                        "separation_arcsec": "0.1",
                        "within_1_arcsec": "True",
                        "shared_oid_candidate": "False",
                    }
                )
                w.writerow(
                    {
                        "source_id": "S1",
                        "dr24_oid": "2",
                        "dr24_ra_deg": str(10 + 0.05 / 3600),
                        "dr24_dec_deg": "20",
                        "filtercode": "zg",
                        "separation_arcsec": "0.15",
                        "within_1_arcsec": "True",
                        "shared_oid_candidate": "False",
                    }
                )
                w.writerow(
                    {
                        "source_id": "S2",
                        "dr24_oid": "3",
                        "dr24_ra_deg": "30",
                        "dr24_dec_deg": "40",
                        "filtercode": "zr",
                        "separation_arcsec": "2.0",
                        "within_1_arcsec": "False",
                        "shared_oid_candidate": "False",
                    }
                )
            summary, oid_map, metrics = analyze_sample(sample, candidates, "unit", 0.2)
            by_id = {row["source_id"]: row for row in summary}
            self.assertEqual(
                by_id["S1"]["identity_candidate_status"],
                "MULTIPLE_OIDS_ONE_POSITION_CLUSTER",
            )
            self.assertEqual(by_id["S1"]["selected_cluster_oid_count"], 2)
            self.assertEqual(
                by_id["S2"]["identity_candidate_status"], "ONLY_1_TO_10_ARCSEC"
            )
            self.assertEqual(metrics["sample_size"], 2)
            self.assertEqual(len(oid_map), 3)

    def test_shared_oid_across_sources_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = root / "sample.csv"
            candidates = root / "candidates.csv"
            with sample.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["source_id", "label_class"])
                w.writeheader()
                w.writerow({"source_id": "S1", "label_class": "E"})
                w.writerow({"source_id": "S2", "label_class": "E"})
            fields = [
                "source_id",
                "dr24_oid",
                "dr24_ra_deg",
                "dr24_dec_deg",
                "filtercode",
                "separation_arcsec",
                "within_1_arcsec",
                "shared_oid_candidate",
            ]
            with candidates.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=fields)
                w.writeheader()
                for sid, ra in [("S1", "10"), ("S2", "10")]:
                    w.writerow(
                        {
                            "source_id": sid,
                            "dr24_oid": "shared",
                            "dr24_ra_deg": ra,
                            "dr24_dec_deg": "20",
                            "filtercode": "zg",
                            "separation_arcsec": "0.1",
                            "within_1_arcsec": "True",
                            "shared_oid_candidate": "False",
                        }
                    )
            summary, _, _ = analyze_sample(sample, candidates, "unit", 0.2)
            self.assertTrue(
                all(
                    row["identity_candidate_status"]
                    == "SHARED_OID_CROSS_SOURCE_CONFLICT"
                    for row in summary
                )
            )


if __name__ == "__main__":
    unittest.main()
