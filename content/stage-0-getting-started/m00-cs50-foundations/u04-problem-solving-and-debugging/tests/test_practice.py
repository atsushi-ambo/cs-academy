import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SumInclusive(unittest.TestCase):
    def test_normal_range(self):
        self.assertEqual(practice.sum_inclusive(1, 4), 10)

    def test_single_value(self):
        self.assertEqual(practice.sum_inclusive(5, 5), 5)

    def test_start_greater_than_stop(self):
        self.assertEqual(practice.sum_inclusive(5, 3), 0)

    def test_negative_to_positive(self):
        self.assertEqual(practice.sum_inclusive(-2, 3), 3)


class CleanPositiveScores(unittest.TestCase):
    def test_filters_and_preserves_original(self):
        raw = [-5, 0, 82, 101, 100, 45]
        result = practice.clean_positive_scores(raw)
        self.assertEqual(result, [0, 82, 100, 45])
        self.assertEqual(raw, [-5, 0, 82, 101, 100, 45])
        self.assertIsNot(result, raw)

    def test_empty(self):
        self.assertEqual(practice.clean_positive_scores([]), [])

    def test_all_out_of_range(self):
        self.assertEqual(practice.clean_positive_scores([-1, 101, 200]), [])


class PasswordStrength(unittest.TestCase):
    def test_weak(self):
        self.assertEqual(practice.password_strength("abc123"), "weak")
        self.assertEqual(practice.password_strength(""), "weak")

    def test_strong(self):
        self.assertEqual(practice.password_strength("abc12345"), "strong")
        self.assertEqual(practice.password_strength("Passw0rd!"), "strong")

    def test_medium(self):
        self.assertEqual(practice.password_strength("abcdefgh"), "medium")
        self.assertEqual(practice.password_strength("12345678"), "medium")
        self.assertEqual(practice.password_strength("!!!!!!!!"), "medium")


if __name__ == "__main__":
    unittest.main()
