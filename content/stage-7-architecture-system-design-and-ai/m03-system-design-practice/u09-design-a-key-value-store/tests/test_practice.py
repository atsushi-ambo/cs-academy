import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class IsStrongQuorum(unittest.TestCase):
    def test_quorum_conditions(self):
        self.assertTrue(practice.is_strong_quorum(3, 2, 2))
        self.assertTrue(practice.is_strong_quorum(3, 3, 1))
        self.assertFalse(practice.is_strong_quorum(3, 1, 1))
        self.assertFalse(practice.is_strong_quorum(4, 2, 2))

    def test_invalid_inputs(self):
        for args in ((0, 1, 1), (3, 0, 2), (3, 4, 1), (3, True, 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.is_strong_quorum(*args)


class CompareVectorClocks(unittest.TestCase):
    def test_all_relations(self):
        self.assertEqual(practice.compare_vector_clocks({"a": 1}, {"a": 1, "b": 0}), "equal")
        self.assertEqual(practice.compare_vector_clocks({"a": 1}, {"a": 2, "b": 1}), "before")
        self.assertEqual(practice.compare_vector_clocks({"a": 2, "b": 1}, {"a": 1}), "after")
        self.assertEqual(practice.compare_vector_clocks({"a": 2, "b": 0}, {"a": 1, "b": 1}), "concurrent")


class QuorumRead(unittest.TestCase):
    def test_latest_and_repair(self):
        res = practice.quorum_read([(3, "new"), (2, "old"), None, (3, "new")], 2)
        self.assertEqual(res, {"version": 3, "value": "new", "repair_indices": [1]})

    def test_insufficient_replicas_raises(self):
        with self.assertRaises(ValueError):
            practice.quorum_read([None, (1, "a"), None], 2)
        with self.assertRaises(ValueError):
            practice.quorum_read([(1, "a")], 0)
