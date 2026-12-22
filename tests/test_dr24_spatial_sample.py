import pandas as pd
import pytest

from scripts.acquire_dr24_spatial_sample import (
    SpatialSampleError,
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
