import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CountCombinations(unittest.TestCase):
    def test_small_values(self):
        self.assertEqual(practice.count_combinations(5, 0), 1)
        self.assertEqual(practice.count_combinations(5, 2), 10)
        self.assertEqual(practice.count_combinations(5, 5), 1)
        self.assertEqual(practice.count_combinations(10, 3), 120)

    def test_out_of_range(self):
        self.assertEqual(practice.count_combinations(5, -1), 0)
        self.assertEqual(practice.count_combinations(5, 6), 0)

    def test_large_exact(self):
        self.assertEqual(practice.count_combinations(50, 25), 126410606437752)


class ProbAtLeastOne(unittest.TestCase):
    def test_basic(self):
        self.assertAlmostEqual(practice.prob_at_least_one(0.5, 2), 0.75, places=6)
        self.assertAlmostEqual(practice.prob_at_least_one(0.1, 3), 0.271, places=6)

    def test_edges(self):
        self.assertAlmostEqual(practice.prob_at_least_one(0.5, 0), 0.0, places=6)
        self.assertAlmostEqual(practice.prob_at_least_one(0.0, 10), 0.0, places=6)
        self.assertAlmostEqual(practice.prob_at_least_one(1.0, 1), 1.0, places=6)


class ExpectedValue(unittest.TestCase):
    def test_die(self):
        fair_die = [(i, 1 / 6) for i in range(1, 7)]
        self.assertAlmostEqual(practice.expected_value(fair_die), 3.5, places=6)

    def test_biased(self):
        self.assertAlmostEqual(practice.expected_value([(1, 0.5), (2, 0.25), (4, 0.25)]), 2.0, places=6)

    def test_empty(self):
        self.assertAlmostEqual(practice.expected_value([]), 0.0, places=6)
