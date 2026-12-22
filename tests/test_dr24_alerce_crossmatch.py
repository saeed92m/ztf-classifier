import pandas as pd

from scripts.diagnose_dr24_alerce_crossmatch import build_query, find_pairs


def test_positional_crossmatch_finds_unique_one_to_one_pairs():
    dr24 = pd.DataFrame(
        {
            "oid": ["DR24-A", "DR24-B"],
            "ra": [10.0, 20.0],
            "dec": [-5.0, 5.0],
        }
    )
    alerce = pd.DataFrame(
        {
            "oid": ["AL-A", "AL-B"],
            "meanra": [10.0 + 0.2 / 3600.0, 20.0 + 0.4 / 3600.0],
            "meandec": [-5.0, 5.0],
        }
    )
    pairs, result = find_pairs(dr24, alerce)
    assert set(zip(pairs.dr24_oid, pairs.alerce_oid)) == {
        ("DR24-A", "AL-A"),
        ("DR24-B", "AL-B"),
    }
    assert result["1.0_arcsec"]["unambiguous_one_to_one_pairs"] == 2


def test_positional_crossmatch_rejects_ambiguous_many_to_one_pair():
    dr24 = pd.DataFrame(
        {
            "oid": ["DR24-A", "DR24-B"],
            "ra": [10.0, 10.0 + 0.2 / 3600.0],
            "dec": [-5.0, -5.0],
        }
    )
    alerce = pd.DataFrame(
        {
            "oid": ["AL-A"],
            "meanra": [10.0 + 0.1 / 3600.0],
            "meandec": [-5.0],
        }
    )
    _, result = find_pairs(dr24, alerce)
    assert result["1.0_arcsec"]["candidate_pairs"] == 2
    assert result["1.0_arcsec"]["unambiguous_one_to_one_pairs"] == 0
    assert result["1.0_arcsec"]["alerce_objects_with_multiple_candidates"] == 1


def test_alerce_query_is_bounded_to_dr24_region_and_ztf_survey():
    dr24 = pd.DataFrame(
        {
            "oid": ["DR24-A"],
            "ra": [10.0],
            "dec": [-5.0],
        }
    )
    query = build_query(dr24)
    assert "FROM alerce_tap.object AS o" in query
    assert "o.sid = 0" in query
    assert "o.meanra BETWEEN" in query
    assert "o.meandec BETWEEN" in query
    assert "TOP 100001" in query
