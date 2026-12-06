from __future__ import annotations

import sys
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.research.build_dr24_sky_stratified_sample import (
    OBJECT_COLUMNS,
    SAMPLE_SCHEMA,
    available_strata,
    build_sample,
    exact_positive_integer,
    parent_cells,
)


class Pixel:
    def __init__(self, order: int, pixel: int):
        self.order = order
        self.pixel = pixel


class FakeCellCatalog:
    def __init__(self, cell: int, reverse_rows: bool):
        self.cell = cell
        self.reverse_rows = reverse_rows

    def compute(self, progress_bar: bool = False):
        assert progress_bar is False
        rows = [
            {
                "oid": oid_base + self.cell,
                "ra": float(self.cell) % 360,
                "dec": 0.0,
                "filtercode": "zg",
                "ngoodobsrel": 5,
                "_healpix_29": (self.cell << 52) + 1,
            }
            for oid_base in (100000, 200000, 300000)
        ]
        if self.reverse_rows:
            rows.reverse()
        return pd.DataFrame(rows)


class FakeCatalog:
    all_columns = frozenset(OBJECT_COLUMNS)

    def __init__(self, cells):
        self.cells = cells
        self.npartitions = len(cells)
        self.partition_calls = 0

    def get_healpix_pixels(self):
        return [Pixel(3, cell) for cell in self.cells]

    def get_partition(self, order, pixel):
        assert order == 3
        self.partition_calls += 1
        return FakeCellCatalog(pixel, reverse_rows=self.partition_calls % 2 == 0)


class FakeSubpartitionCatalog:
    def __init__(self, order: int, pixel: int, reverse_rows: bool):
        self.order = order
        self.pixel = pixel
        self.reverse_rows = reverse_rows
        self.cell = pixel >> (2 * (order - 3))

    def compute(self, progress_bar: bool = False):
        assert progress_bar is False
        healpix29 = (self.pixel << (2 * (29 - self.order))) + 1
        rows = [
            {
                "oid": oid_base + self.pixel,
                "ra": float(self.cell * 10 + self.pixel % 4),
                "dec": 0.0,
                "filtercode": "zg",
                "ngoodobsrel": 5,
                "_healpix_29": healpix29,
            }
            for oid_base in (10_000_000_000_000_000, 20_000_000_000_000_000)
        ]
        if self.reverse_rows:
            rows.reverse()
        return pd.DataFrame(rows)


class MultiPartitionCatalog:
    all_columns = frozenset(OBJECT_COLUMNS)

    def __init__(self, reverse_pixels: bool):
        self.reverse_pixels = reverse_pixels

    def get_healpix_pixels(self):
        pixels = [
            Pixel(4, cell * 4 + child)
            for cell in range(12)
            for child in (0, 1)
        ]
        return list(reversed(pixels)) if self.reverse_pixels else pixels

    def get_partition(self, order, pixel):
        assert order == 4
        return FakeSubpartitionCatalog(order, pixel, reverse_rows=pixel % 2 == 1)


def test_parent_cells_maps_nested_healpix_to_equal_area_parent():
    assert parent_cells(5, 1234, 3) == {1234 >> 4}


def test_parent_cells_expands_coarse_healpix_to_children():
    assert parent_cells(2, 7, 3) == {28, 29, 30, 31}


def test_available_strata_deduplicates_overlapping_hats_partitions():
    pixels = [Pixel(4, 10), Pixel(4, 11), Pixel(3, 3)]
    assert available_strata(pixels) == sorted({10 >> 2, 11 >> 2, 3})


def test_build_sample_is_deterministic_and_has_one_oid_per_stratum(monkeypatch):
    fake_catalog = FakeCatalog(range(12))
    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: fake_catalog),
    )

    first = build_sample(sample_size=5, seed=20261205)
    second = build_sample(sample_size=5, seed=20261205)

    assert first["schema_version"] == SAMPLE_SCHEMA
    assert first["oids"] == second["oids"]
    assert first["objects"] == second["objects"]
    assert len(first["oids"]) == 5
    assert len(set(first["oids"])) == 5
    assert len(first["sampling_design"]["selected_strata"]) == 5
    assert all(
        item["selected_partition_order"] == 3
        and item["selected_partition_pixel"] == item["stratum_pixel"]
        for item in first["objects"]
    )
    assert first["sampling_design"]["population_prevalence_estimation"] is False
    assert all(item["selection_candidate_count"] == 3 for item in first["objects"])
    assert all(
        len(item["selection_candidate_oids_sha256"]) == 64 for item in first["objects"]
    )
    assert len(first["sampling_design"]["catalog_schema_sha256"]) == 64
    assert len(first["sampling_design"]["partition_pixels_sha256"]) == 64
    assert len(first["sampling_design"]["available_strata_sha256"]) == 64
    assert first["classification_status"] == "NOT_EVALUATED"
    assert first["physical_identity_confirmed"] is False


def test_build_sample_is_invariant_to_hats_partition_order(monkeypatch):
    first_catalog = MultiPartitionCatalog(reverse_pixels=False)
    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: first_catalog),
    )
    first = build_sample(sample_size=5, seed=20261205)

    reversed_catalog = MultiPartitionCatalog(reverse_pixels=True)
    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: reversed_catalog),
    )
    second = build_sample(sample_size=5, seed=20261205)

    assert first["oids"] == second["oids"]
    assert first["objects"] == second["objects"]
    assert (
        first["sampling_design"]["partition_pixels_sha256"]
        == second["sampling_design"]["partition_pixels_sha256"]
    )


def test_exact_positive_integer_preserves_int64_values_without_float_round_trip():
    exact_value = 10_000_000_000_000_001

    assert exact_positive_integer(exact_value, "OID") == exact_value
    assert (
        exact_positive_integer("1.0011889729897435e+18", "OID")
        == 1_001_188_972_989_743_500
    )
    with pytest.raises(ValueError, match="floating-point value exceeds exact integer range"):
        exact_positive_integer(float(10_000_000_000_000_001), "OID")


def test_build_sample_fails_when_not_enough_strata(monkeypatch):
    fake_catalog = FakeCatalog([1])
    monkeypatch.setitem(
        sys.modules,
        "lsdb",
        SimpleNamespace(open_catalog=lambda *args, **kwargs: fake_catalog),
    )
    with pytest.raises(RuntimeError, match="populated order-3 cells"):
        build_sample(sample_size=2, seed=1)


def test_filtercode_is_checked_against_lightcurve_filterid():
    from scripts.probe_ztf_dr24_stratified90_qc import enrich_payload_summaries

    summaries = [
        {"objectid": 101, "filterid": 1},
        {"objectid": 102, "filterid": 3},
        {"objectid": 103, "filterid": 2},
    ]
    sample = {
        "objects": [
            {"oid": 101, "filtercode": "zg", "ngoodobsrel": 7},
            {"oid": 102, "filtercode": "zr", "ngoodobsrel": 9},
        ]
    }

    enriched = enrich_payload_summaries(summaries, sample)

    assert enriched[0]["filtercode_filterid_match"] is True
    assert enriched[0]["objects_table_ngoodobsrel"] == 7
    assert enriched[1]["filtercode_filterid_match"] is False
    assert enriched[2]["filtercode_filterid_match"] is None


def test_object_metadata_by_oid_preserves_objects_table_fields():
    from scripts.probe_ztf_dr24_stratified90_qc import object_metadata_by_oid

    sample = {
        "objects": [
            {
                "oid": 101,
                "filtercode": "zg",
                "ngoodobsrel": 7,
                "stratum_order": 3,
                "stratum_pixel": 12,
            }
        ]
    }

    metadata = object_metadata_by_oid(sample)

    assert metadata == {
        101: {
            "oid": 101,
            "filtercode": "zg",
            "ngoodobsrel": 7,
            "stratum_order": 3,
            "stratum_pixel": 12,
        }
    }
