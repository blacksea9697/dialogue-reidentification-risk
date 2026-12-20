"""Regression checks against the published RULE_A and IPP equations."""

from itertools import combinations
import unittest

from demo import replay
from ipp_score import IPP_THETA, QUASI_WEIGHTS, compute_ipp_score


class TestIPP(unittest.TestCase):
    def test_no_evidence(self):
        self.assertEqual(compute_ipp_score([])[:2], (0.0, False))

    def test_aliases_and_repetitions_count_once(self):
        for alias, label in [
            ("LOC", "LOCATION"), ("ROLE", "OCCUPATION"),
            ("ORGANIZATION", "ORG"), ("AGE_BAND", "AGE"),
        ]:
            with self.subTest(alias=alias):
                self.assertEqual(
                    compute_ipp_score([alias, label, alias.lower(), f" {label} "]),
                    compute_ipp_score([label]),
                )

    def test_strict_threshold(self):
        self.assertEqual(IPP_THETA, 4.5)
        for labels in [("ZIP5", "OCCUPATION"), ("AGE", "OCCUPATION", "GENDER")]:
            self.assertEqual(compute_ipp_score(labels)[:2], (4.5, False))
        self.assertEqual(compute_ipp_score(["DOB", "SCHOOL"])[:2], (5.0, True))

    def test_marital_status_and_family_structure(self):
        for label in ("MARITAL_STATUS", "FAMILY_STRUCTURE"):
            result = compute_ipp_score(["LOCATION", "ORG", label])
            self.assertEqual(result[:2], (5.5, True))

    def test_demo_uses_weights_without_rarity_factors(self):
        rows = [(turn, result.score, result.is_danger) for turn, _, _, result in replay()]
        self.assertEqual(rows, [(1, 2.0, False), (2, 4.0, False), (3, 6.0, True)])

    def test_unknown_label_rejected(self):
        with self.assertRaises(ValueError):
            compute_ipp_score(["LOCATION", "OCCUPATON"])

    def test_bare_string_rejected(self):
        with self.assertRaises(TypeError):
            compute_ipp_score("AGE")

    def test_all_1024_type_sets(self):
        # Independent reference in half-points from §4.5.2. Do not derive
        # expected weights, bonuses or the cutoff from the production code.
        units = {
            "DOB": 6, "ZIP5": 5, "LOCATION": 4, "OCCUPATION": 3, "ORG": 3,
            "SCHOOL": 3, "AGE": 2, "GENDER": 1, "MARITAL_STATUS": 1,
            "FAMILY_STRUCTURE": 1,
        }
        self.assertEqual(set(QUASI_WEIGHTS), set(units))
        checked = 0
        for size in range(len(units) + 1):
            bonus_units = (0, 0, 1, 3)[min(size, 3)]
            for labels in combinations(units, size):
                expected = sum(units[k] for k in labels) + bonus_units
                result = compute_ipp_score(labels)
                self.assertEqual(result.score, expected / 2, labels)
                self.assertEqual(result.is_danger, expected > 9, labels)
                checked += 1
        self.assertEqual(checked, 1024)


if __name__ == "__main__":
    unittest.main()
