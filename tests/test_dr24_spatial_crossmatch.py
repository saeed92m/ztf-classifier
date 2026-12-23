import pandas as pd

from scripts.diagnose_dr24_spatial_crossmatch import (
    build_control_cone_query,
    build_control_query,
    build_multi_cone_query,
    control_probe_status,
)


def test_multi_cone_query_covers_each_spatial_sample_position():
    dr24 = pd.DataFrame(
        {
            "oid": ["DR24-A", "DR24-B", "DR24-C"],
            "ra": [10.0, 120.0, 250.0],
            "dec": [-5.0, 15.0, -30.0],
        }
    )
    query = build_multi_cone_query(dr24)

    assert "FROM ztf.object AS o" in query
    assert query.count("CIRCLE('ICRS'") == 3
    assert "TOP 100001" in query
    assert "ORDER BY o.oid" in query


def test_alerce_control_probe_uses_documented_ztf_table():
    query = build_control_query()
    cone = build_control_cone_query(10.0, -5.0)

    assert "FROM ztf.object AS o" in query
    assert "TOP 5" in query
    assert "FROM ztf.object AS o" in cone
    assert "CIRCLE('ICRS', 10.0000000000, -5.0000000000, 0.01)" in cone


def test_control_probe_requires_exact_control_oid_in_cone_result():
    control = pd.DataFrame({"oid": ["CONTROL-A"], "meanra": [10.0], "meandec": [-5.0]})
    matching_cone = pd.DataFrame(
        {"oid": ["CONTROL-A"], "meanra": [10.0], "meandec": [-5.0]}
    )
    unrelated_cone = pd.DataFrame(
        {"oid": ["UNRELATED-B"], "meanra": [10.0], "meandec": [-5.0]}
    )

    assert control_probe_status(control, matching_cone) == "PASS"
    assert (
        control_probe_status(control, unrelated_cone) == "CONTROL_OBJECT_NOT_RETURNED"
    )


def test_control_probe_rejects_empty_or_invalid_results():
    control = pd.DataFrame({"oid": ["CONTROL-A"]})
    empty = pd.DataFrame(columns=["oid"])

    assert control_probe_status(empty, empty) == "NO_CONTROL_ROWS"
    assert control_probe_status(control, empty) == "CONTROL_CONE_EMPTY"
    assert (
        control_probe_status(pd.DataFrame({"id": ["CONTROL-A"]}), empty)
        == "CONTROL_SCHEMA_INVALID"
    )
