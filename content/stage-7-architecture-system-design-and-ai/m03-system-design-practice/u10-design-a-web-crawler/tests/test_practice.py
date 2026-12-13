import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BloomPositions(unittest.TestCase):
    def test_deterministic_positions(self):
        pos = practice.bloom_positions("https://example.com", 1024, 3)
        self.assertEqual(len(pos), 3)
        self.assertEqual(pos, practice.bloom_positions("https://example.com", 1024, 3))
        self.assertTrue(all(0 <= p < 1024 for p in pos))

    def test_invalid_inputs(self):
        for args in (("", 64, 2), ("a", 0, 2), ("a", 64, 0), ("a", True, 2)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.bloom_positions(*args)


class BloomAddAndCheck(unittest.TestCase):
    def test_insert_then_seen(self):
        bits = [0] * 128
        self.assertFalse(practice.bloom_add_and_check(bits, "https://a.com", 3))
        self.assertTrue(practice.bloom_add_and_check(bits, "https://a.com", 3))
        self.assertIn(1, bits)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            practice.bloom_add_and_check([], "a", 2)


class PickPoliteUrl(unittest.TestCase):
    def test_respects_delay(self):
        queues = {"a.com": ["https://a.com/1", "https://a.com/2"], "b.com": ["https://b.com/1"]}
        last_fetch = {}
        self.assertEqual(practice.pick_polite_url(queues, last_fetch, 10, 5), ("a.com", "https://a.com/1"))
        self.assertEqual(practice.pick_polite_url(queues, last_fetch, 12, 5), ("b.com", "https://b.com/1"))
        self.assertIsNone(practice.pick_polite_url(queues, last_fetch, 14, 5))
        self.assertEqual(practice.pick_polite_url(queues, last_fetch, 15, 5), ("a.com", "https://a.com/2"))
