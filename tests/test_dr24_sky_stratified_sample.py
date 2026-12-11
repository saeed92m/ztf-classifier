from __future__ import annotations

import hashlib
import sys
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.research.build_dr24_sky_stratified_sample import (
    OBJECT_COLUMNS,
    OID_RANKING_KEY_PREFIX,
    SAMPLE_ID_RECIPE,
    SAMPLE_SCHEMA,
    available_strata,
    build_sample,
    deterministic_partition_sample,
    exact_positive_integer,
    parent_cells,
    partition_frames_by_pixel,
)
from ztf_classifier.reproducibility.checksums import sha256_json_payload


def test_sha256_json_payload_excludes_only_declared_volatile_top_level_fields():
    first = {
        "sample_id": "sample-a",
        "oids": [101, 102],
        "created_at_utc": "2026-12-10T10:00:00+00:00",
        "sample_content_sha256": "a" * 64,
    }
    second = {
        **first,
        "created_at_utc": "2026-12-10T11:00:00+00:00",
        "sample_content_sha256": "b" * 64,
    }

    first_digest = sha256_json_payload(
        first,
        exclude_top_level_keys=("created_at_utc", "sample_content_sha256"),
    )
    second_digest = sha256_json_payload(
        second,
        exclude_top_level_keys=("created_at_utc", "sample_content_sha256"),
    )
    changed_science = {**second, "oids": [101, 103]}
    changed_digest = sha256_json_payload(
        changed_science,
        exclude_top_level_keys=("created_at_utc", "sample_content_sha256"),
    )

    assert first_digest == second_digest
    assert changed_digest != first_digest
    assert len(first_digest) == 64


def test_sampler_version_namespaces_are_independent_and_stable():
    # Manifest schema, end-to-end recipe identity, and OID hash domain
    # version different contracts. Keep their current values independent.
    assert SAMPLE_SCHEMA == "dr24-sky-stratified-200-lightcurve-sample-v6"
    assert SAMPLE_ID_RECIPE == "canonical-arrow-ipc-hash-rank-v5"
    assert OID_RANKING_KEY_PREFIX == "ztf-dr24-sample-v4"
    assert len({SAMPLE_SCHEMA, SAMPLE_ID_RECIPE, OID_RANKING_KEY_PREFIX}) == 3


class Pixel:
    def __init__(self, order: int, pixel: int):
        self.order = order
        self.pixel = pixel


class FakeCellCatalog:
    def __init__(self, cell: int):
        self.cell = cell

    def compute(self):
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
        return FakeCellCatalog(pixel)

    def pixel_search(self, pixels, fine=False):
        assert fine is False
        return SimpleNamespace(
            compute=lambda: pd.concat(
                [FakeCellCatalog(pixel).compute() for order, pixel in pixels],
                ignore_index=True,
            )
        )


class FakeSubpartitionCatalog:
    def __init__(self, order: int, pixel: int):
        self.order = order
        self.pixel = pixel
        self.cell = pixel >> (2 * (order - 3))

    def compute(self):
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
        return pd.DataFrame(rows)


class MultiPartitionCatalog:
    all_columns = frozenset(OBJECT_COLUMNS)

    def __init__(self, reverse_pixels: bool):
        self.reverse_pixels = reverse_pixels

    def get_healpix_pixels(self):
        pixels = [Pixel(4, cell * 4 + child) for cell in range(12) for child in (0, 1)]
        return list(reversed(pixels)) if self.reverse_pixels else pixels

    def get_partition(self, order, pixel):
        assert order == 4
        return FakeSubpartitionCatalog(order, pixel)

    def pixel_search(self, pixels, fine=False):
        assert fine is False
        return SimpleNamespace(
            compute=lambda: pd.concat(
                [
                    FakeSubpartitionCatalog(order, pixel).compute()
                    for order, pixel in pixels
                ],
                ignore_index=True,
            )
        )


def test_deterministic_partition_sample_is_invariant_to_row_order_and_fingerprints_content():
    rows = [
        {
            "oid": 10_000_000_000_000_001,
            "ra": 12.5,
            "dec": -3.25,
            "filtercode": "zg",
            "ngoodobsrel": 5,
            "_healpix_29": 1001,
        },
        {
            "oid": 10_000_000_000_000_002,
            "ra": 13.5,
            "dec": -4.25,
            "filtercode": "zr",
            "ngoodobsrel": 9,
            "_healpix_29": 1002,
        },
        {
            "oid": 10_000_000_000_000_003,
            "ra": 14.5,
            "dec": -5.25,
            "filtercode": "zi",
            "ngoodobsrel": 3,
            "_healpix_29": 1003,
        },
    ]
    first, first_count, first_hash = deterministic_partition_sample(
        pd.DataFrame(rows), seed=20261205
    )
    reordered, reordered_count, reordered_hash = deterministic_partition_sample(
        pd.DataFrame(list(reversed(rows))), seed=20261205
    )
    changed_rows = [dict(row) for row in rows]
    changed_rows[0]["ngoodobsrel"] = 6
    _, changed_count, changed_hash = deterministic_partition_sample(
        pd.DataFrame(changed_rows), seed=20261205
    )

    expected_oid = min(
        (row["oid"] for row in rows),
        key=lambda oid: (
            hashlib.sha256(
                f"ztf-dr24-sample-v4|20261205|{oid}".encode("ascii")
            ).digest(),
            oid,
        ),
    )
    assert first["oid"].tolist() == [expected_oid]
    assert first["oid"].tolist() == reordered["oid"].tolist()
    assert first_count == reordered_count == changed_count == 3
    assert first_hash == reordered_hash
    assert changed_hash != first_hash


def test_deterministic_partition_sample_rejects_duplicate_oids():
    rows = [
        {
            "oid": 101,
            "ra": 12.5,
            "dec": -3.25,
            "filtercode": "zg",
            "ngoodobsrel": 5,
            "_healpix_29": 1001,
        },
        {
            "oid": 101,
            "ra": 13.5,
            "dec": -4.25,
            "filtercode": "zg",
            "ngoodobsrel": 5,
            "_healpix_29": 1002,
        },
    ]
    with pytest.raises(ValueError, match="Duplicate OID"):
        deterministic_partition_sample(pd.DataFrame(rows), seed=1)


def test_partition_frames_by_pixel_splits_nested_hats_intervals():
    first_start = 16 << (2 * (29 - 4))
    second_start = 17 << (2 * (29 - 4))
    frame = pd.DataFrame(
        [
            {"oid": 101, "_healpix_29": first_start + 1},
            {"oid": 102, "_healpix_29": second_start + 2},
            {"oid": 103, "_healpix_29": first_start + 3},
        ]
    )

    grouped = partition_frames_by_pixel(frame, [(4, 16), (4, 17)])

    assert grouped[(4, 16)]["oid"].tolist() == [101, 103]
    assert grouped[(4, 17)]["oid"].tolist() == [102]


def test_partition_frames_by_pixel_rejects_rows_outside_requested_partitions():
    frame = pd.DataFrame([{"oid": 101, "_healpix_29": 1}])

    with pytest.raises(ValueError, match="outside requested partitions"):
        partition_frames_by_pixel(frame, [(4, 16)])


def test_partition_frames_by_pixel_rejects_overlapping_partition_intervals():
    frame = pd.DataFrame([{"oid": 101, "_healpix_29": 1}])

    with pytest.raises(ValueError, match="intervals overlap"):
        partition_frames_by_pixel(frame, [(3, 4), (4, 16)])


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
    assert first["sample_id"].endswith(SAMPLE_ID_RECIPE)
    assert first["oids"] == second["oids"]
    assert first["objects"] == second["objects"]
    assert first["sample_content_sha256"] == second["sample_content_sha256"]
    assert len(first["sample_content_sha256"]) == 64
    assert len(first["oids"]) == 5
    assert len(set(first["oids"])) == 5
    assert len(first["sampling_design"]["selected_strata"]) == 5
    assert all(
        item["selected_partition_order"] == 3
        and item["selected_partition_pixel"] == item["stratum_pixel"]
        for item in first["objects"]
    )
    assert first["sampling_design"]["population_prevalence_estimation"] is False
    assert "SHA-256 rank" in first["sampling_design"]["selection_rule"]
    assert all(
        item["selected_partition_row_count"] == 3
        and len(item["selected_partition_content_sha256"]) == 64
        for item in first["objects"]
    )
    assert all("selection_candidate_count" not in item for item in first["objects"])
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
    with pytest.raises(
        ValueError, match="floating-point value exceeds exact integer range"
    ):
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
