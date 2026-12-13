import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RingPosition(unittest.TestCase):
    def test_deterministic_and_in_range(self):
        p1 = practice.ring_position("node-a#0", 360)
        p2 = practice.ring_position("node-a#0", 360)
        self.assertEqual(p1, p2)
        self.assertTrue(0 <= p1 < 360)

    def test_invalid_inputs(self):
        for args in (("", 360), (None, 360), ("a", 0), ("a", -10), ("a", True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.ring_position(*args)


class BuildRing(unittest.TestCase):
    def test_sorted_with_vnodes(self):
        ring = practice.build_ring(["n1", "n2"], vnodes=4, ring_size=1000)
        self.assertEqual(len(ring), 8)
        self.assertEqual(ring, sorted(ring))
        self.assertEqual({node for _, node in ring}, {"n1", "n2"})

    def test_invalid_inputs(self):
        for args in (([], 3, 360), (["n1"], 0, 360), (["n1"], 3, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.build_ring(*args)


class LocateNode(unittest.TestCase):
    def test_lookup_and_wraparound(self):
        ring = [(10, "n1"), (120, "n2"), (250, "n3")]
        owner = practice.locate_node(ring, "user:42", ring_size=360)
        self.assertIn(owner, {"n1", "n2", "n3"})
        self.assertEqual(owner, practice.locate_node(ring, "user:42", ring_size=360))

        manual_ring = [(0, "alpha")]
        self.assertEqual(practice.locate_node(manual_ring, "any-key", ring_size=360), "alpha")

    def test_empty_ring_raises(self):
        with self.assertRaises(ValueError):
            practice.locate_node([], "k", ring_size=360)
