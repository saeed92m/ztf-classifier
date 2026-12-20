from __future__ import annotations

import unittest

from scripts.research.wks02_aoic_gaia_dr3_candidates import (
    assign_candidates,
    build_adql_query,
    parse_gaia_csv,
)


class GaiaQueryTests(unittest.TestCase):
    def test_builds_bounded_adql_query(self) -> None:
        query = build_adql_query([(12.5, -4.25), (359.9, 88.0)], 30.0)
        self.assertIn("FROM gaiadr3.gaia_source", query)
        self.assertIn("0.0083333333", query)
        self.assertEqual(query.count("CIRCLE("), 2)

    def test_rejects_empty_or_out_of_range_query(self) -> None:
        with self.assertRaises(ValueError):
            build_adql_query([], 30.0)
        with self.assertRaises(ValueError):
            build_adql_query([(361.0, 0.0)], 30.0)
        with self.assertRaises(ValueError):
            build_adql_query([(0.0, 0.0)], 61.0)

    def test_parses_gaia_csv(self) -> None:
        rows = parse_gaia_csv(b"source_id,ra,dec,pmra\n123,12.5,-4.25,10.0\n")
        self.assertEqual(rows[0]["source_id"], "123")
        self.assertEqual(rows[0]["pmra"], "10.0")

    def test_rejects_unexpected_csv(self) -> None:
        with self.assertRaises(ValueError):
            parse_gaia_csv(b"error\nno results\n")

    def test_preserves_all_candidates_and_source_mapping(self) -> None:
        sample = [
            {
                "source_id": "ASASSN-V J000000.00+000000.0",
                "label_class": "EA",
                "ra_deg": "0.0",
                "dec_deg": "0.0",
            }
        ]
        gaia = [
            {"source_id": "1", "ra": "0.0", "dec": "0.0", "pmra": "1"},
            {"source_id": "2", "ra": "0.01", "dec": "0.0", "pmra": "2"},
        ]
        rows = assign_candidates(sample, gaia, 10.0)
        self.assertEqual([row["gaia_dr3_source_id"] for row in rows], ["1"])
        self.assertEqual(rows[0]["asassn_v_id"], sample[0]["source_id"])


if __name__ == "__main__":
    unittest.main()
