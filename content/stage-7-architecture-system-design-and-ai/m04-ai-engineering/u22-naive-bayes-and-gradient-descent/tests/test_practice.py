import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class NaiveBayesPredict(unittest.TestCase):
    def test_spam_classification(self):
        docs = [
            ("spam", ["free", "offer", "win"]),
            ("spam", ["free", "cash", "prize"]),
            ("ham", ["meeting", "agenda", "tomorrow"]),
            ("ham", ["project", "notes", "agenda"]),
        ]
        self.assertEqual(practice.naive_bayes_predict(docs, ["free", "prize"]), "spam")
        self.assertEqual(practice.naive_bayes_predict(docs, ["meeting", "notes"]), "ham")

    def test_unseen_token_and_laplace_smoothing(self):
        docs = [
            ("spam", ["win", "cash"]),
            ("spam", ["free", "win"]),
            ("ham", ["hello", "friend"]),
        ]
        # "free" is unseen in ham, must not crash or cause division by zero
        self.assertEqual(practice.naive_bayes_predict(docs, ["free", "win"], alpha=1.0), "spam")
        # Completely out-of-vocabulary token falls back to class priors
        self.assertEqual(practice.naive_bayes_predict(docs, ["unknown_xyz"]), "spam")

    def test_alphabetical_tie_break(self):
        docs = [
            ("beta", ["same"]),
            ("alpha", ["same"]),
        ]
        self.assertEqual(practice.naive_bayes_predict(docs, ["same"]), "alpha")

    def test_empty_train_raises(self):
        with self.assertRaises(ValueError):
            practice.naive_bayes_predict([], ["hello"])


class LinearRegressionGd(unittest.TestCase):
    def test_converges_on_exact_line(self):
        xs = [0.0, 1.0, 2.0, 3.0]
        ys = [1.0, 3.0, 5.0, 7.0]
        w, b = practice.linear_regression_gd(xs, ys, lr=0.05, steps=1000)
        self.assertAlmostEqual(w, 2.0, places=4)
        self.assertAlmostEqual(b, 1.0, places=4)

    def test_zero_steps_returns_origin(self):
        self.assertEqual(practice.linear_regression_gd([1, 2], [3, 5], lr=0.1, steps=0), (0.0, 0.0))

    def test_single_step_matches_formula(self):
        w, b = practice.linear_regression_gd([1.0, 2.0], [2.0, 4.0], lr=0.1, steps=1)
        self.assertEqual((w, b), (1.0, 0.6))

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            practice.linear_regression_gd([], [], lr=0.01, steps=10)
        with self.assertRaises(ValueError):
            practice.linear_regression_gd([1.0, 2.0], [1.0], lr=0.01, steps=10)


class BinaryCrossEntropy(unittest.TestCase):
    def test_standard_predictions(self):
        expected = round((-math.log(0.9) - math.log(0.8)) / 2, 6)
        self.assertEqual(practice.binary_cross_entropy([1, 0], [0.9, 0.2]), expected)

    def test_clamps_exact_zero_and_one(self):
        loss_perfect = practice.binary_cross_entropy([1, 0], [1.0, 0.0])
        self.assertAlmostEqual(loss_perfect, 0.0, places=6)
        loss_worst = practice.binary_cross_entropy([1, 0], [0.0, 1.0])
        self.assertGreater(loss_worst, 27.0)
        self.assertAlmostEqual(loss_worst, round(-math.log(1e-12), 6), places=4)

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            practice.binary_cross_entropy([], [])
        with self.assertRaises(ValueError):
            practice.binary_cross_entropy([1, 0], [0.5])


if __name__ == "__main__":
    unittest.main()
