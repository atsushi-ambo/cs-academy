import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RunInterleaving(unittest.TestCase):
    def test_serial_vs_lost_update(self):
        serial = [
            ("A", "load"), ("A", "add1"), ("A", "store"),
            ("B", "load"), ("B", "add1"), ("B", "store"),
        ]
        racy = [
            ("A", "load"), ("B", "load"),
            ("A", "add1"), ("B", "add1"),
            ("A", "store"), ("B", "store"),
        ]
        self.assertEqual(practice.run_interleaving(serial, initial=10), 12)
        self.assertEqual(practice.run_interleaving(racy, initial=10), 11)
        self.assertEqual(practice.run_interleaving([], initial=5), 5)


class LetterFrequency(unittest.TestCase):
    def test_counts_case_insensitively(self):
        self.assertEqual(practice.letter_frequency(["Hi!", "hi 2"]), {"h": 2, "i": 2})
        self.assertEqual(practice.letter_frequency(["Ab", "bC", "123"]), {"a": 1, "b": 2, "c": 1})
        self.assertEqual(practice.letter_frequency([]), {})
