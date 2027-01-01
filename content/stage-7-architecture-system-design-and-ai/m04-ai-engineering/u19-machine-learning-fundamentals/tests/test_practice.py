import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exercises import practice as m


class SplitAndCheckLeakage(unittest.TestCase):
    def test_chronological_split_and_leakage_detection(self):
        records = [
            {"id": "u3", "timestamp": 5},
            {"id": "u1", "timestamp": 1},
            {"id": "u2", "timestamp": 2},
            {"id": "u1", "timestamp": 6},
            {"id": "u4", "timestamp": 3},
            {"id": "u5", "timestamp": 4},
        ]
        snapshot = list(records)
        out = m.split_and_check_leakage(records, train_frac=0.5, val_frac=0.25)
        self.assertEqual(records, snapshot)
        self.assertEqual([r["id"] for r in out["train"]], ["u1", "u2", "u4"])
        self.assertEqual([r["id"] for r in out["val"]], ["u5"])
        self.assertEqual([r["id"] for r in out["test"]], ["u3", "u1"])
        self.assertEqual(out["leaked_ids"], ["u1"])

    def test_no_leakage_and_tie_break(self):
        records = [
            {"id": "b", "timestamp": 1},
            {"id": "a", "timestamp": 1},
            {"id": "c", "timestamp": 2},
            {"id": "d", "timestamp": 3},
        ]
        out = m.split_and_check_leakage(records, train_frac=0.5, val_frac=0.25)
        self.assertEqual([r["id"] for r in out["train"]], ["a", "b"])
        self.assertEqual(out["leaked_ids"], [])

    def test_rejects_invalid_split_ratios(self):
        for tf, vf in [(0.0, 0.2), (0.8, 0.2), (0.5, -0.1), (1.0, 0.0)]:
            with self.assertRaisesRegex(ValueError, "^invalid split ratios$"):
                m.split_and_check_leakage([], train_frac=tf, val_frac=vf)


class GdStepMse(unittest.TestCase):
    def test_single_gradient_step(self):
        out = m.gd_step_mse([1.0, 2.0], [3.0, 5.0], w=1.0, b=0.0, lr=0.1)
        self.assertAlmostEqual(out["loss"], 6.5)
        self.assertAlmostEqual(out["dw"], -8.0)
        self.assertAlmostEqual(out["db"], -5.0)
        self.assertAlmostEqual(out["w"], 1.8)
        self.assertAlmostEqual(out["b"], 0.5)
        self.assertLess(out["new_loss"], out["loss"])
        self.assertAlmostEqual(out["new_loss"], 0.65)

    def test_rejects_invalid_input(self):
        with self.assertRaisesRegex(ValueError, "^invalid gradient descent input$"):
            m.gd_step_mse([1.0], [1.0, 2.0], 0.0, 0.0, 0.1)
        with self.assertRaisesRegex(ValueError, "^invalid gradient descent input$"):
            m.gd_step_mse([], [], 0.0, 0.0, 0.1)
        with self.assertRaisesRegex(ValueError, "^invalid gradient descent input$"):
            m.gd_step_mse([1.0], [2.0], 0.0, 0.0, 0.0)


class ClassificationMetrics(unittest.TestCase):
    def test_imbalanced_binary_metrics(self):
        y_true = [1, 1, 1, 1, 0, 0, 0, 0]
        y_pred = [1, 1, 0, 0, 1, 0, 0, 0]
        out = m.classification_metrics(y_true, y_pred)
        self.assertEqual((out["tp"], out["fp"], out["fn"], out["tn"]), (2, 1, 2, 3))
        self.assertAlmostEqual(out["accuracy"], 5 / 8)
        self.assertAlmostEqual(out["precision"], 2 / 3)
        self.assertAlmostEqual(out["recall"], 0.5)
        self.assertAlmostEqual(out["f1"], 4 / 7)

    def test_zero_division_returns_zero(self):
        out = m.classification_metrics([0, 0, 0], [0, 0, 0])
        self.assertEqual(out["precision"], 0.0)
        self.assertEqual(out["recall"], 0.0)
        self.assertEqual(out["f1"], 0.0)
        self.assertEqual(out["accuracy"], 1.0)

    def test_rejects_invalid_labels(self):
        with self.assertRaisesRegex(ValueError, "^invalid classification labels$"):
            m.classification_metrics([], [])
        with self.assertRaisesRegex(ValueError, "^invalid classification labels$"):
            m.classification_metrics([0, 1], [0])
        with self.assertRaisesRegex(ValueError, "^invalid classification labels$"):
            m.classification_metrics([True, False], [1, 0])
        with self.assertRaisesRegex(ValueError, "^invalid classification labels$"):
            m.classification_metrics([0, 2], [0, 1])


if __name__ == "__main__":
    unittest.main()
