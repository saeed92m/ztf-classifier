from __future__ import annotations

import unittest
import numpy as np

from scripts.research.train_alerce_weak_label_models import (
    abstention,
    conformal,
    ece,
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


if __name__ == "__main__":
    unittest.main()
