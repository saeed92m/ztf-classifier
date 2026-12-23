from __future__ import annotations

import unittest

from ztf_classifier.domain.aoic import (
    AssociationDecision,
    AstrometricPosition,
    CandidatePosition,
    propagate_position,
    score_candidates,
)


class AstrometricPropagationTests(unittest.TestCase):
    def test_propagates_proper_motion_and_wraps_ra(self) -> None:
        source = AstrometricPosition(
            ra_deg=359.999,
            dec_deg=10.0,
            epoch_jyear=2016.0,
            position_sigma_mas=10.0,
            pm_ra_cosdec_mas_yr=1000.0,
            pm_dec_mas_yr=0.0,
            pm_ra_sigma_mas_yr=2.0,
            pm_dec_sigma_mas_yr=2.0,
            proper_motion_available=True,
        )
        moved = propagate_position(source, 2020.0)
        self.assertLess(moved.ra_deg, 0.01)
        self.assertGreater(moved.position_sigma_mas, source.position_sigma_mas)

    def test_refuses_propagation_when_reference_epoch_is_unknown(self) -> None:
        source = AstrometricPosition(1, 2, None, 10)
        with self.assertRaisesRegex(ValueError, "reference epoch is unknown"):
            propagate_position(source, 2016.0)

    def test_refuses_candidate_scoring_when_source_epoch_is_unknown(self) -> None:
        source = AstrometricPosition(1, 2, None, 10)
        candidate = CandidatePosition(
            "candidate-1",
            AstrometricPosition(1, 2, 2016.0, 10),
            local_density_per_arcsec2=1e-5,
        )
        with self.assertRaisesRegex(ValueError, "reference epoch is unknown"):
            score_candidates(source, [candidate], target_epoch_jyear=2016.0)

    def test_rejects_nonfinite_reference_epoch(self) -> None:
        with self.assertRaisesRegex(ValueError, "reference epoch must be finite"):
            AstrometricPosition(1, 2, float("nan"), 10)

    def test_refuses_epoch_propagation_without_proper_motion(self) -> None:
        source = AstrometricPosition(1, 2, 2016, 10)
        with self.assertRaisesRegex(ValueError, "proper motion is unavailable"):
            propagate_position(source, 2021.0)

    def test_rejects_nonfinite_epoch(self) -> None:
        source = AstrometricPosition(1, 2, 2016, 10)
        with self.assertRaises(ValueError):
            propagate_position(source, float("nan"))

    def test_rejects_negative_uncertainty(self) -> None:
        with self.assertRaises(ValueError):
            AstrometricPosition(1, 2, 2016, -1)


class CandidateScoringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.source = AstrometricPosition(
            ra_deg=10.0,
            dec_deg=20.0,
            epoch_jyear=2021.0,
            position_sigma_mas=50.0,
        )

    def test_empty_candidates_are_unmatched(self) -> None:
        result = score_candidates(self.source, [], target_epoch_jyear=2021.0)
        self.assertEqual(result.decision, AssociationDecision.UNMATCHED)
        self.assertFalse(result.physical_identity_confirmed)

    def test_unique_candidate_is_only_probable_not_confirmed(self) -> None:
        candidate = CandidatePosition(
            "ztf-oid-1",
            AstrometricPosition(10.0, 20.0, 2021.0, 50.0),
            local_density_per_arcsec2=1e-5,
        )
        result = score_candidates(self.source, [candidate], target_epoch_jyear=2021.0)
        self.assertEqual(result.decision, AssociationDecision.PROBABLE)
        self.assertGreater(result.candidates[0].posterior_probability, 0.99)
        self.assertFalse(result.physical_identity_confirmed)

    def test_close_competitors_remain_ambiguous(self) -> None:
        candidates = [
            CandidatePosition(
                "a", AstrometricPosition(10.0, 20.0, 2021.0, 100.0), 1e-3
            ),
            CandidatePosition(
                "b", AstrometricPosition(10.00001, 20.0, 2021.0, 100.0), 1e-3
            ),
        ]
        result = score_candidates(self.source, candidates, target_epoch_jyear=2021.0)
        self.assertEqual(result.decision, AssociationDecision.AMBIGUOUS)
        self.assertEqual(len(result.candidates), 2)

    def test_candidate_ids_must_be_unique(self) -> None:
        candidate = CandidatePosition(
            "same", AstrometricPosition(10.0, 20.0, 2021.0, 50.0), 1e-5
        )
        with self.assertRaises(ValueError):
            score_candidates(
                self.source, [candidate, candidate], target_epoch_jyear=2021.0
            )

    def test_invalid_prior_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            score_candidates(
                self.source,
                [],
                target_epoch_jyear=2021.0,
                counterpart_prior=1.0,
            )


if __name__ == "__main__":
    unittest.main()
