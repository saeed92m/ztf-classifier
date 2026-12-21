from __future__ import annotations

import unittest

import numpy as np

from scripts.research.train_alerce_weak_label_models import (
    abstention,
    conformal,
    ece,
    shap_additivity_report,
    split_calibration_groups,
    temperature_scale,
)


class AlerceTrainingMetricTests(unittest.TestCase):
    def setUp(self):
        self.p = np.array(
            [[0.8, 0.15, 0.05], [0.1, 0.75, 0.15], [0.2, 0.2, 0.6], [0.55, 0.35, 0.1]]
        )
        self.y = np.array([0, 1, 2, 0])

    def test_temperature_scaling_preserves_probability_simplex(self):
        scaled = temperature_scale(self.p, 1.4)
        self.assertEqual(scaled.shape, self.p.shape)
        np.testing.assert_allclose(scaled.sum(axis=1), 1.0, atol=1e-12)
        self.assertTrue(np.all(scaled >= 0))

    def test_ece_is_finite(self):
        self.assertTrue(np.isfinite(ece(self.p, self.y)))

    def test_abstention_reports_actual_coverage(self):
        result = abstention(self.p, self.p, self.y)
        self.assertGreaterEqual(result["test_coverage"], 0.0)
        self.assertLessEqual(result["test_coverage"], 1.0)

    def test_conformal_reports_marginal_not_class_conditional_coverage(self):
        result = conformal(self.p, self.y, self.p, self.y)
        self.assertFalse(result["class_conditional_coverage_claim"])
        self.assertGreaterEqual(result["test_marginal_coverage"], 0.0)

    def test_conformal_reports_empty_prediction_sets(self):
        calibration = np.tile(np.array([[0.9, 0.1]]), (10, 1))
        calibration_y = np.zeros(10, dtype=int)
        test = np.array([[0.85, 0.15], [0.95, 0.05]])
        test_y = np.array([0, 0])

        result = conformal(calibration, calibration_y, test, test_y)

        self.assertEqual(result["test_empty_set_count"], 1)
        self.assertAlmostEqual(result["test_empty_set_fraction"], 0.5)
        self.assertEqual(result["test_nonempty_set_count"], 1)
        self.assertEqual(result["test_set_size_min"], 0)
        self.assertEqual(result["test_set_size_max"], 1)

    def test_calibration_partitions_are_group_disjoint_and_class_complete(self):
        groups = np.array([f"g{cls}_{i}" for cls in range(3) for i in range(20)])
        labels = np.repeat(np.arange(3), 20)
        fit_idx, cal_idx = split_calibration_groups(groups, labels, 3, seed=7)
        self.assertTrue(set(groups[fit_idx]).isdisjoint(set(groups[cal_idx])))
        self.assertEqual(set(labels[fit_idx]), {0, 1, 2})
        self.assertEqual(set(labels[cal_idx]), {0, 1, 2})

    def test_calibration_split_fails_closed_when_a_class_has_one_group(self):
        groups = np.array(["only_class_0", "g1", "g2", "g3", "g4", "g5"])
        labels = np.array([0, 1, 1, 1, 1, 1])
        with self.assertRaisesRegex(ValueError, "No group-disjoint calibration split"):
            split_calibration_groups(groups, labels, 2, seed=7)

    def test_shap_additivity_rejects_feature_dimension_mismatch(self):
        class Model:
            def predict(self, sample, output_margin=False, raw_score=False):
                return np.array([[2.0, -1.0], [0.5, 1.5]])

        class Explainer:
            expected_value = np.array([0.25, -0.25])

        import pandas as pd

        sample = pd.DataFrame([[1.0, 2.0], [3.0, 4.0]], columns=["a", "b"])
        values = np.zeros((2, 1, 2))
        with self.assertRaisesRegex(ValueError, "SHAP/model output shape mismatch"):
            shap_additivity_report(Model(), sample, Explainer(), values)

    def test_shap_additivity_passes_for_exact_raw_margin_sample(self):
        class Model:
            def predict(self, sample, output_margin=False, raw_score=False):
                return np.array([[2.0, -1.0], [0.5, 1.5]])

        class Explainer:
            expected_value = np.array([0.25, -0.25])

        sample = __import__("pandas").DataFrame(
            [[1.0, 2.0], [3.0, 4.0]], columns=["a", "b"]
        )
        values = np.array(
            [
                [[0.75, -0.25], [1.0, -0.5]],
                [[0.25, 0.75], [0.0, 1.0]],
            ]
        )
        result = shap_additivity_report(Model(), sample, Explainer(), values)
        self.assertEqual(result["status"], "PASSED")
        self.assertLessEqual(
            result["max_absolute_residual"], result["absolute_tolerance"]
        )


if __name__ == "__main__":
    unittest.main()
