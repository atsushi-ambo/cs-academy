import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SumFirstN(unittest.TestCase):
    def test_small(self):
        self.assertEqual(practice.sum_first_n(0), 0)
        self.assertEqual(practice.sum_first_n(1), 1)
        self.assertEqual(practice.sum_first_n(10), 55)
        self.assertEqual(practice.sum_first_n(100), 5050)

    def test_large_fast(self):
        self.assertEqual(practice.sum_first_n(10 ** 9), 10 ** 9 * (10 ** 9 + 1) // 2)


class SumFirstOdds(unittest.TestCase):
    def test_small(self):
        self.assertEqual(practice.sum_first_odds(0), 0)
        self.assertEqual(practice.sum_first_odds(1), 1)
        self.assertEqual(practice.sum_first_odds(4), 16)
        self.assertEqual(practice.sum_first_odds(10), 100)

    def test_large_fast(self):
        self.assertEqual(practice.sum_first_odds(10 ** 9), 10 ** 18)


class FirstCounterexample(unittest.TestCase):
    def test_below_40(self):
        self.assertIsNone(practice.first_counterexample(10))
        self.assertIsNone(practice.first_counterexample(39))

    def test_at_and_above_40(self):
        self.assertEqual(practice.first_counterexample(40), 40)
        self.assertEqual(practice.first_counterexample(100), 40)
