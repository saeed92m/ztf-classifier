from __future__ import annotations

import csv
import hashlib
import json
import math
import tempfile
import unittest
from pathlib import Path

from scripts.research.wks02_leaves_dr24_match import (
    angular_separation_arcsec,
    audit_source_csv,
    build_asassn_v_cohort,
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
            self.assertEqual(
                result["ztfj_sample"]["status"], "OUT_OF_SCOPE_NOT_PROCESSED"
            )
            self.assertFalse((output / "wks02_leaves_ztfj_sample.csv").exists())
            self.assertEqual(result["unique_ids_by_namespace"]["GaiaID"], 1)
            self.assertEqual(result["unique_ids_by_namespace"]["AP"], 1)
            sample_path = output / "wks02_leaves_asassn_sample.csv"
            with sample_path.open(encoding="utf-8", newline="") as stream:
                sample = list(csv.DictReader(stream))
            self.assertEqual(len(sample), 1)
            self.assertEqual(sample[0]["label_class"], "EA")
            self.assertEqual(sample[0]["source_id"], "ASASSN-V J123456.78+123456.7")
            self.assertEqual(sample[0]["coordinate_equinox"], "J2000.0")
            self.assertEqual(sample[0]["coordinate_reference_epoch_jyear"], "")
            self.assertEqual(
                sample[0]["coordinate_reference_epoch_status"],
                "UNKNOWN_NOT_PROVIDED",
            )
            self.assertEqual(sample[0]["candidate_cohort_eligible"], "True")
            self.assertEqual(
                result["coordinate_metadata"]["astrometric_reference_epoch_status"],
                "UNKNOWN_NOT_PROVIDED",
            )
            self.assertEqual(
                result["sample_purpose"],
                "DIAGNOSTIC_CANDIDATE_SEARCH_ONLY_NOT_TRAINING_COHORT",
            )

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
            self.assertEqual(first["candidate_cohort_eligible_count"], 4)
            self.assertEqual(first["candidate_cohort_ineligible_count"], 2)
            self.assertEqual(first["diagnostic_only_sample_classes"], ["ROT"])
            self.assertEqual(
                (root / "first" / "wks02_leaves_asassn_sample.csv").read_bytes(),
                (root / "second" / "wks02_leaves_asassn_sample.csv").read_bytes(),
            )


class AsassnVCohortTests(unittest.TestCase):
    def _write_fixture(self, root: Path) -> tuple[Path, str]:
        source = root / "labels.csv"
        rows = [("ID", "Band", "Class")]
        source_classes = ("EA", "EW", "RRAB", "RRC", "CEP", "SR", "M", "DSCT")
        source_index = 0
        for label in source_classes:
            for index in range(4):
                source_id = (
                    f"ASASSN-V J1234{source_index:02d}.00+1234{source_index:02d}.0"
                )
                rows.append((source_id, "g", label))
                if source_index == 0:
                    rows.append((source_id, "v", label))
                source_index += 1
        rows.extend(
            [
                ("ASASSN-V J123455.00+123455.0", "g", "ROT"),
                ("ASASSN-V J123456.00+123456.0", "g", "Non-var"),
                ("ASASSN-V J123457.00+123457.0", "g", "EA"),
                ("ASASSN-V J123457.00+123457.0", "v", "EW"),
                ("ASASSN-V invalid", "g", "SR"),
                ("ZTFJ123456.78+123456.7", "g", "RRAB"),
                ("GaiaID123456789", "g", "EB"),
                ("AP123456", "g", "Nonvar"),
            ]
        )
        with source.open("w", newline="", encoding="utf-8") as stream:
            csv.writer(stream).writerows(rows)
        return source, hashlib.sha256(source.read_bytes()).hexdigest()

    def test_builds_asassn_v_only_source_native_group_split(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, expected_hash = self._write_fixture(root)
            output = root / "out"
            audit = audit_source_csv(
                source,
                output,
                sample_size=100,
                seed=20261220,
                expected_sha256=expected_hash,
            )
            result = build_asassn_v_cohort(
                source,
                output,
                audit,
                seed=20261220,
                train_fraction=0.5,
                validation_fraction=0.25,
            )

            cohort = json.loads(
                (output / result["cohort_manifest"]).read_text(encoding="utf-8")
            )
            split = json.loads(
                (output / result["group_split_manifest"]).read_text(encoding="utf-8")
            )
            with (output / result["group_split_assignments"]).open(
                encoding="utf-8", newline=""
            ) as stream:
                assignments = list(csv.DictReader(stream))

            self.assertEqual(result["cohort_group_count"], 32)
            self.assertEqual(result["rot_candidate_ids"], 1)
            self.assertEqual(result["control_only_ids"], 1)
            self.assertEqual(result["cross_split_group_overlap_count"], 0)
            self.assertEqual(split["cross_split_group_overlap_count"], 0)
            self.assertEqual(
                split["split_counts"], {"train": 16, "validation": 8, "test": 8}
            )
            self.assertEqual(
                result["target_class_counts"],
                {"CEP": 4, "DSCT": 4, "E": 8, "LPV": 8, "RRL": 8},
            )
            self.assertTrue(assignments)
            self.assertNotIn("source_id", assignments[0])
            self.assertIn("source_id_sha256", assignments[0])
            self.assertEqual(
                len({item["source_id_sha256"] for item in assignments}), 32
            )
            self.assertFalse(
                {item["source_class"] for item in assignments}
                & {"ROT", "Non-var", "Nonvar"}
            )
            self.assertEqual(cohort["training_approval"], "NOT_GRANTED")
            self.assertEqual(cohort["independent_evaluation_approval"], "NOT_GRANTED")
            self.assertEqual(cohort["active_wks02_subset"], "ASASSN-V namespace only")
            self.assertEqual(cohort["counts"]["asassn_v_conflict_ids"], 1)
            self.assertEqual(cohort["counts"]["asassn_v_unparseable_ids"], 1)

            first_group = next(
                item
                for item in assignments
                if item["source_class"] == "EA" and item["source_row_count"] == "2"
            )
            self.assertEqual(first_group["bands"], "g;v")

    def test_group_split_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, expected_hash = self._write_fixture(root)
            outputs = [root / "first", root / "second"]
            for output in outputs:
                audit = audit_source_csv(
                    source,
                    output,
                    sample_size=100,
                    seed=20261220,
                    expected_sha256=expected_hash,
                )
                build_asassn_v_cohort(
                    source,
                    output,
                    audit,
                    seed=20261220,
                    train_fraction=0.5,
                    validation_fraction=0.25,
                )
            first = outputs[0] / "wks02_leaves_asassn_v_group_split_assignments.csv"
            second = outputs[1] / "wks02_leaves_asassn_v_group_split_assignments.csv"
            self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_cohort_refuses_source_hash_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, _expected_hash = self._write_fixture(root)
            audit = audit_source_csv(
                source,
                root / "out",
                sample_size=100,
                seed=20261220,
                expected_sha256="0" * 64,
            )
            with self.assertRaises(RuntimeError):
                build_asassn_v_cohort(source, root / "out", audit)


class LeavesCrosswalkTests(unittest.TestCase):
    def test_crosswalk_preserves_frozen_taxonomy_and_active_scope(self) -> None:
        repository_root = Path(__file__).resolve().parents[2]
        crosswalk_path = (
            repository_root
            / "configs"
            / "labels"
            / "wks02_leaves_asassn_v_crosswalk.json"
        )
        crosswalk = json.loads(crosswalk_path.read_text(encoding="utf-8"))

        self.assertEqual(crosswalk["status"], "DRAFT_PENDING_PROJECT_OWNER_APPROVAL")
        self.assertEqual(
            crosswalk["source"]["label_file_sha256"],
            "ee926e1793eeb67e542f58652f35126c2aeb0291f6cc82e123069d5c1df46ea8",
        )
        self.assertEqual(
            crosswalk["target"]["class_order"],
            [
                "SNIa",
                "SNIbc",
                "SNII",
                "SLSN",
                "QSO",
                "AGN",
                "Blazar",
                "CV/Nova",
                "YSO",
                "LPV",
                "E",
                "DSCT",
                "RRL",
                "CEP",
                "Periodic-Other",
            ],
        )
        entries = {item["source_label"]: item for item in crosswalk["entries"]}
        self.assertEqual(len(entries), 13)
        self.assertEqual(
            set(crosswalk["active_subset"]["included_source_classes"]),
            {"EA", "EW", "RRAB", "RRC", "CEP", "SR", "M", "DSCT"},
        )
        self.assertEqual(
            crosswalk["coverage"]["candidate_target_classes"],
            ["E", "DSCT", "RRL", "CEP", "LPV"],
        )
        self.assertEqual(crosswalk["identity"]["coordinate_equinox"], "J2000.0")
        self.assertIsNone(crosswalk["identity"]["coordinate_reference_epoch_jyear"])
        self.assertEqual(
            crosswalk["identity"]["coordinate_reference_epoch_status"],
            "UNKNOWN_NOT_PROVIDED",
        )
        self.assertNotIn("coordinate_epoch", crosswalk["identity"])
        self.assertFalse(entries["ROT"]["use_in_candidate_cohort"])
        self.assertEqual(entries["ROT"]["target_class"], "Periodic-Other")
        self.assertFalse(entries["Non-var"]["use_in_candidate_cohort"])
        for label in ("EB", "LPV", "RR"):
            self.assertEqual(entries[label]["source_namespace"], "GaiaID")
            self.assertFalse(entries[label]["use_in_candidate_cohort"])
        self.assertEqual(
            crosswalk["rights"]["GaiaID_component"].split(";")[0], "Excluded"
        )
        self.assertEqual(crosswalk["gates"]["training_approval"], "NOT_GRANTED")
        self.assertEqual(
            crosswalk["gates"]["independent_evaluation_approval"], "NOT_GRANTED"
        )


if __name__ == "__main__":
    unittest.main()
