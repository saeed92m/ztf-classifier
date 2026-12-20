from __future__ import annotations

import csv
import hashlib
import math
import tempfile
import unittest
from pathlib import Path

from scripts.research.wks02_leaves_dr24_match import (
    angular_separation_arcsec,
    audit_source_csv,
    classify_candidate_counts,
    parse_asassn_v_identifier,
    parse_ztfj_identifier,
    source_namespace,
)


class AsassnIdentifierTests(unittest.TestCase):
    def test_parse_positive_declination(self) -> None:
        ra, dec = parse_asassn_v_identifier("ASASSN-V J123456.78+123456.7")
        self.assertTrue(math.isclose(ra, 188.7365833333, abs_tol=1e-9))
        self.assertTrue(math.isclose(dec, 12.5824166667, abs_tol=1e-9))

    def test_parse_negative_declination_and_underscore_separator(self) -> None:
        ra, dec = parse_asassn_v_identifier("ASASSN-V_J000000.00-900000.0")
        self.assertEqual(ra, 0.0)
        self.assertEqual(dec, -90.0)

    def test_normalize_rounded_sixty_second_components(self) -> None:
        ra, dec = parse_asassn_v_identifier("ASASSN-V J123460.00+123460.0")
        self.assertTrue(math.isclose(ra, 188.75, abs_tol=1e-12))
        self.assertTrue(math.isclose(dec, 12.5833333333, abs_tol=1e-9))

    def test_wrap_ra_and_carry_declination_at_pole(self) -> None:
        ra, dec = parse_asassn_v_identifier("ASASSN-V J235960.00+895960.0")
        self.assertEqual(ra, 0.0)
        self.assertEqual(dec, 90.0)

    def test_reject_declination_beyond_pole_after_carry(self) -> None:
        with self.assertRaises(ValueError):
            parse_asassn_v_identifier("ASASSN-V J123456.00+906000.1")

    def test_reject_invalid_identifier(self) -> None:
        with self.assertRaises(ValueError):
            parse_asassn_v_identifier("ASASSN-V J246099.00+910000.0")


class ZtfjIdentifierTests(unittest.TestCase):
    def test_parse_positive_declination(self) -> None:
        ra, dec = parse_ztfj_identifier("ZTFJ003414.16+650419.1")
        self.assertTrue(math.isclose(ra, 8.559, abs_tol=1e-9))
        self.assertTrue(math.isclose(dec, 65.0719722222, abs_tol=1e-9))

    def test_parse_negative_declination(self) -> None:
        ra, dec = parse_ztfj_identifier("ZTFJ075434.64-183423.7")
        self.assertTrue(math.isclose(ra, 118.6443333333, abs_tol=1e-9))
        self.assertTrue(math.isclose(dec, -18.57325, abs_tol=1e-9))

    def test_normalize_rounded_sixty_second_components(self) -> None:
        ra, dec = parse_ztfj_identifier("ZTFJ123460.00+123460.0")
        self.assertTrue(math.isclose(ra, 188.75, abs_tol=1e-12))
        self.assertTrue(math.isclose(dec, 12.5833333333, abs_tol=1e-9))

    def test_reject_declination_beyond_pole_after_carry(self) -> None:
        with self.assertRaises(ValueError):
            parse_ztfj_identifier("ZTFJ123456.00+906000.1")

    def test_reject_invalid_identifier(self) -> None:
        with self.assertRaises(ValueError):
            parse_ztfj_identifier("ZTFJ246099.00+910000.0")


class MatchClassificationTests(unittest.TestCase):
    def test_angular_separation_handles_ra_wrap(self) -> None:
        separation = angular_separation_arcsec(359.9999, 0.0, 0.0001, 0.0)
        self.assertTrue(math.isclose(separation, 0.72, abs_tol=1e-6))

    def test_candidate_statuses_do_not_claim_confirmed_identity(self) -> None:
        self.assertEqual(
            classify_candidate_counts(0, 0), "NO_CANDIDATE_WITHIN_10_ARCSEC"
        )
        self.assertEqual(
            classify_candidate_counts(1, 1), "SINGLE_CANDIDATE_WITHIN_1_ARCSEC"
        )
        self.assertEqual(
            classify_candidate_counts(1, 3),
            "ONE_WITHIN_1_PLUS_OTHERS_WITHIN_10_ARCSEC",
        )
        self.assertEqual(
            classify_candidate_counts(0, 1), "SINGLE_CANDIDATE_1_TO_10_ARCSEC"
        )
        self.assertEqual(
            classify_candidate_counts(2, 4), "MULTIPLE_CANDIDATES_WITHIN_1_ARCSEC"
        )


class SourceNamespaceTests(unittest.TestCase):
    def test_malformed_asassn_v_identifier_keeps_its_namespace(self) -> None:
        self.assertEqual(source_namespace("ASASSN-V invalid"), "ASASSN-V")


class SourceAuditTests(unittest.TestCase):
    def test_audit_filters_conflicted_and_non_asassn_namespaces(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "labels.csv"
            output = root / "out"
            rows = [
                ("ID", "Band", "Class"),
                ("ASASSN-V J123456.78+123456.7", "g", "EA"),
                ("ASASSN-V J123456.78+123456.7", "v", "EA"),
                ("ASASSN-V J123457.78+123456.7", "g", "EW"),
                ("ASASSN-V J123457.78+123456.7", "v", "EA"),
                ("ZTFJ123456.78+123456.7", "g", "RRAB"),
                ("GaiaID123456789", "g", "EB"),
                ("AP123456", "g", "Nonvar"),
                ("ASASSN-V invalid", "g", "SR"),
            ]
            with source.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream).writerows(rows)
            expected_hash = hashlib.sha256(source.read_bytes()).hexdigest()

            result = audit_source_csv(
                source,
                output,
                sample_size=10,
                seed=20261130,
                expected_sha256=expected_hash,
            )

            self.assertTrue(result["source_hash_match"])
            self.assertEqual(result["source_doi"], "10.12149/100962")
            self.assertEqual(result["source_license"], "CC BY 4.0")
            self.assertEqual(
                result["source_license_url"],
                "https://creativecommons.org/licenses/by/4.0/",
            )
            self.assertEqual(result["row_count"], 8)
            self.assertEqual(result["unique_id_count"], 6)
            self.assertEqual(result["ids_with_multiple_classes"], 1)
            # Namespace counts include malformed ASASSN-V identifiers; eligibility does not.
            self.assertEqual(result["asassn_v_unique_ids"], 3)
            self.assertEqual(result["asassn_v_conflict_ids"], 1)
            self.assertEqual(result["asassn_v_unparseable_ids"], 1)
            self.assertEqual(result["asassn_v_eligible_ids"], 1)
            self.assertEqual(result["asassn_v_exclusion_records"], 2)
            self.assertEqual(
                result["asassn_v_exclusion_counts"],
                {
                    "CONFLICTING_CLASS_LABELS": 1,
                    "UNPARSEABLE_COORDINATE_DESIGNATION": 1,
                },
            )
            self.assertEqual(result["actual_sample_size"], 1)
            self.assertEqual(result["unique_ids_by_namespace"]["ZTFJ"], 1)
            self.assertEqual(result["ztfj_sample"]["actual_sample_size"], 1)
            self.assertEqual(result["ztfj_sample"]["sample_class_counts"], {"RRAB": 1})
            self.assertEqual(result["unique_ids_by_namespace"]["GaiaID"], 1)
            self.assertEqual(result["unique_ids_by_namespace"]["AP"], 1)
            sample_path = output / "wks02_leaves_asassn_sample.csv"
            with sample_path.open(encoding="utf-8", newline="") as stream:
                sample = list(csv.DictReader(stream))
            self.assertEqual(len(sample), 1)
            self.assertEqual(sample[0]["label_class"], "EA")
            self.assertEqual(sample[0]["source_id"], "ASASSN-V J123456.78+123456.7")

            exclusions_path = output / "wks02_leaves_source_exclusions.csv"
            with exclusions_path.open(encoding="utf-8", newline="") as stream:
                exclusions = list(csv.DictReader(stream))
            self.assertEqual(len(exclusions), 2)
            self.assertEqual(
                {item["exclusion_reason"] for item in exclusions},
                {
                    "CONFLICTING_CLASS_LABELS",
                    "UNPARSEABLE_COORDINATE_DESIGNATION",
                },
            )
            self.assertEqual(
                {item["source_id"] for item in exclusions},
                {
                    "ASASSN-V J123457.78+123456.7",
                    "ASASSN-V invalid",
                },
            )

    def test_ztfj_sample_is_stratified_and_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "labels.csv"
            rows = [("ID", "Band", "Class")]
            for class_index, label in enumerate(("EA", "EW", "RRAB")):
                for index in range(4):
                    source_num = class_index * 10 + index
                    rows.append(
                        (
                            (f"ZTFJ1234{source_num:02d}.00+1234{source_num:02d}.0"),
                            "g",
                            label,
                        )
                    )
            with source.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream).writerows(rows)
            expected_hash = hashlib.sha256(source.read_bytes()).hexdigest()

            first = audit_source_csv(
                source,
                root / "first",
                sample_size=10,
                seed=20261203,
                expected_sha256=expected_hash,
                sample_strategy="stratified",
                samples_per_class=2,
            )
            second = audit_source_csv(
                source,
                root / "second",
                sample_size=10,
                seed=20261203,
                expected_sha256=expected_hash,
                sample_strategy="stratified",
                samples_per_class=2,
            )

            self.assertEqual(first["ztfj_sample"]["actual_sample_size"], 6)
            self.assertEqual(
                first["ztfj_sample"]["sample_class_counts"],
                {"EA": 2, "EW": 2, "RRAB": 2},
            )
            self.assertEqual(
                (root / "first" / "wks02_leaves_ztfj_sample.csv").read_bytes(),
                (root / "second" / "wks02_leaves_ztfj_sample.csv").read_bytes(),
            )

    def test_hash_mismatch_is_recorded_without_source_promotion(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "labels.csv"
            source.write_text(
                "ID,Band,Class\nASASSN-V J123456.78+123456.7,g,EA\n",
                encoding="utf-8",
            )
            result = audit_source_csv(
                source,
                root / "out",
                sample_size=10,
                seed=20261130,
                expected_sha256="0" * 64,
            )
            self.assertFalse(result["source_hash_match"])
            self.assertEqual(result["status"], "SOURCE_HASH_MISMATCH")

    def test_stratified_sample_is_deterministic_and_balanced(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "labels.csv"
            rows = [("ID", "Band", "Class")]
            for class_index, label in enumerate(("EA", "EW", "ROT")):
                for index in range(4):
                    source_num = class_index * 10 + index
                    rows.append(
                        (
                            (
                                f"ASASSN-V J1234{source_num:02d}.00"
                                f"+1234{source_num:02d}.0"
                            ),
                            "g",
                            label,
                        )
                    )
            with source.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream).writerows(rows)
            expected_hash = hashlib.sha256(source.read_bytes()).hexdigest()

            first = audit_source_csv(
                source,
                root / "first",
                sample_size=10,
                seed=20261201,
                expected_sha256=expected_hash,
                sample_strategy="stratified",
                samples_per_class=2,
            )
            audit_source_csv(
                source,
                root / "second",
                sample_size=10,
                seed=20261201,
                expected_sha256=expected_hash,
                sample_strategy="stratified",
                samples_per_class=2,
            )

            self.assertEqual(first["sample_strategy"], "stratified")
            self.assertEqual(first["actual_sample_size"], 6)
            self.assertEqual(first["sample_class_counts"], {"EA": 2, "EW": 2, "ROT": 2})
            self.assertEqual(
                (root / "first" / "wks02_leaves_asassn_sample.csv").read_bytes(),
                (root / "second" / "wks02_leaves_asassn_sample.csv").read_bytes(),
            )


if __name__ == "__main__":
    unittest.main()
