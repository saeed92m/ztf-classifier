import pandas as pd
import pytest

from scripts.acquire_dr24_spatial_sample import (
    SpatialSampleError,
    normalize_source_oid,
    select_spatial_partitions,
)


def test_spatial_partition_selection_is_deterministic_and_unique():
    partitions = pd.DataFrame(
        {
            "Norder": [3] * 60 + [4] * 60,
            "Npix": list(range(60)) + list(range(60)),
        }
    )
    first = select_spatial_partitions(partitions, 30)
    second = select_spatial_partitions(partitions, 30)

    assert first.equals(second)
    assert len(first) == 30
    assert not first.duplicated(["Norder", "Npix"]).any()


def test_spatial_partition_selection_rejects_small_catalog():
    partitions = pd.DataFrame({"Norder": [3] * 10, "Npix": list(range(10))})
    with pytest.raises(SpatialSampleError, match="at least 20"):
        select_spatial_partitions(partitions, 10)


def test_source_oid_normalization_removes_float_suffix_without_rounding():
    assert normalize_source_oid(1240106400014447.0) == "1240106400014447"
    assert normalize_source_oid(1240106400014447) == "1240106400014447"
    assert normalize_source_oid("00124010640001447") == "00124010640001447"


@pytest.mark.parametrize(
    "value", [float("nan"), float("inf"), 1.5, float(2**53 + 2)]
)
def test_source_oid_normalization_rejects_invalid_or_inexact_values(value):
    with pytest.raises(SpatialSampleError):
        normalize_source_oid(value)
