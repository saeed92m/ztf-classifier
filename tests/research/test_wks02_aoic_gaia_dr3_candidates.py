from __future__ import annotations

import unittest
from email.message import Message
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

from scripts.research.wks02_aoic_gaia_dr3_candidates import (
    assign_candidates,
    build_adql_query,
    fetch_gaia_votable,
    parse_gaia_votable,
)


class GaiaQueryTests(unittest.TestCase):
    def test_retries_transient_gaia_tap_503(self) -> None:
        headers = Message()
        headers["Retry-After"] = "0"
        transient = HTTPError(
            "https://gea.esac.esa.int/archive/",
            503,
            "Service Unavailable",
            headers,
            None,
        )
        response = BytesIO(b"<VOTABLE/>")
        with (
            patch(
                "scripts.research.wks02_aoic_gaia_dr3_candidates.urlopen",
                side_effect=[transient, response],
            ) as mocked_urlopen,
            patch(
                "scripts.research.wks02_aoic_gaia_dr3_candidates.time.sleep"
            ) as sleep,
        ):
            payload = fetch_gaia_votable("SELECT 1", max_attempts=2)
        self.assertEqual(payload, b"<VOTABLE/>")
        self.assertEqual(mocked_urlopen.call_count, 2)
        sleep.assert_called_once_with(0.0)

    def test_does_not_retry_nontransient_gaia_tap_http_error(self) -> None:
        headers = Message()
        failure = HTTPError(
            "https://gea.esac.esa.int/archive/",
            400,
            "Bad Request",
            headers,
            None,
        )
        with (
            patch(
                "scripts.research.wks02_aoic_gaia_dr3_candidates.urlopen",
                side_effect=failure,
            ) as mocked_urlopen,
            patch(
                "scripts.research.wks02_aoic_gaia_dr3_candidates.time.sleep"
            ) as sleep,
        ):
            with self.assertRaises(HTTPError):
                fetch_gaia_votable("SELECT 1", max_attempts=3)
        self.assertEqual(mocked_urlopen.call_count, 1)
        sleep.assert_not_called()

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

    def test_parses_gaia_votable_and_status(self) -> None:
        payload = b"""<?xml version="1.0"?>
        <VOTABLE xmlns="http://www.ivoa.net/xml/VOTable/v1.3">
          <RESOURCE type="results">
            <INFO name="QUERY_STATUS" value="OK">OK</INFO>
            <TABLE>
              <FIELD name="source_id" datatype="long"/>
              <FIELD name="ra" datatype="double"/>
              <FIELD name="dec" datatype="double"/>
              <FIELD name="pmra" datatype="double"/>
              <DATA><TABLEDATA>
                <TR><TD>123</TD><TD>12.5</TD><TD>-4.25</TD><TD>10.0</TD></TR>
              </TABLEDATA></DATA>
            </TABLE>
          </RESOURCE>
        </VOTABLE>"""
        rows = parse_gaia_votable(payload)
        self.assertEqual(rows[0]["source_id"], "123")
        self.assertEqual(rows[0]["pmra"], "10.0")

    def test_rejects_gaia_votable_overflow(self) -> None:
        payload = b"""<VOTABLE><RESOURCE type="results">
          <INFO name="QUERY_STATUS" value="OK"/>
          <TABLE><FIELD name="source_id" datatype="long"/>
            <DATA><TABLEDATA><TR><TD>123</TD></TR></TABLEDATA></DATA>
          </TABLE>
          <INFO name="QUERY_STATUS" value="OVERFLOW"/>
        </RESOURCE></VOTABLE>"""
        with self.assertRaisesRegex(ValueError, "OVERFLOW"):
            parse_gaia_votable(payload)

    def test_rejects_missing_gaia_query_status(self) -> None:
        payload = b"""<VOTABLE><RESOURCE type="results">
          <TABLE><FIELD name="source_id" datatype="long"/>
            <DATA><TABLEDATA><TR><TD>123</TD></TR></TABLEDATA></DATA>
          </TABLE>
        </RESOURCE></VOTABLE>"""
        with self.assertRaisesRegex(ValueError, "QUERY_STATUS"):
            parse_gaia_votable(payload)

    def test_rejects_unexpected_gaia_votable(self) -> None:
        with self.assertRaises(ValueError):
            parse_gaia_votable(b"error\\nno results\\n")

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
