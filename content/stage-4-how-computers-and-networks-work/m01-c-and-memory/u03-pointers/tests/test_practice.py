import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ReadViaPointer(unittest.TestCase):
    def test_reads_scaled_addresses(self):
        mem = {100: 5, 104: 10, 108: 15, 112: 20}
        self.assertEqual(practice.read_via_pointer(mem, 100, 4, 3), [5, 10, 15])
        self.assertEqual(practice.read_via_pointer(mem, 104, 4, 2), [10, 15])
        self.assertEqual(practice.read_via_pointer(mem, 100, 4, 0), [])

    def test_missing_address_raises(self):
        with self.assertRaises(KeyError):
            practice.read_via_pointer({100: 5}, 100, 4, 2)


class FollowChain(unittest.TestCase):
    def test_follows_hops(self):
        mem = {100: 42, 200: 100, 300: 200}
        self.assertEqual(practice.follow_chain(mem, 300, 0), 300)
        self.assertEqual(practice.follow_chain(mem, 300, 1), 200)
        self.assertEqual(practice.follow_chain(mem, 300, 2), 100)
        self.assertEqual(practice.follow_chain(mem, 300, 3), 42)

    def test_handles_null_and_missing(self):
        mem = {100: None, 200: 100}
        self.assertIsNone(practice.follow_chain(mem, None, 1))
        self.assertIsNone(practice.follow_chain(mem, 200, 2))
        self.assertIsNone(practice.follow_chain(mem, 999, 1))
