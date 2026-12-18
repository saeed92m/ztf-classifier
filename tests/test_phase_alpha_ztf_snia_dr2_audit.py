from __future__ import annotations

import unittest

from scripts.research.phase_alpha_ztf_snia_dr2_audit import parse_header


class ParseHeaderTests(unittest.TestCase):
    def test_extracts_numeric_peak_time_with_annotation(self) -> None:
        raw = (
            b"# phot_source: fclump\n"
            b"# mjd_max_init: 59447.224132 (phot: fclump)\n"
            b"# sn_range: 100\n"
            b"# n_detect: 20\n"
        )
        result = parse_header(raw)
        self.assertEqual(result["mjd_max_init"], "59447.224132 (phot: fclump)")
        self.assertAlmostEqual(result["mjd_max_init_numeric"], 59447.224132)

    def test_preserves_non_numeric_peak_time_as_unparsed(self) -> None:
        result = parse_header(b"# mjd_max_init: unavailable (phot: fclump)\n")
        self.assertIsNone(result["mjd_max_init_numeric"])

    def test_handles_scientific_notation(self) -> None:
        result = parse_header(b"# mjd_max_init: 5.9447224132e4\n")
        self.assertAlmostEqual(result["mjd_max_init_numeric"], 59447.224132)


if __name__ == "__main__":
    unittest.main()
