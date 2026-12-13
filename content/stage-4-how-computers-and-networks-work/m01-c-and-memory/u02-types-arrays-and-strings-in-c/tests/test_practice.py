import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ReverseCString(unittest.TestCase):
    def test_reverses_before_null(self):
        buf = [97, 98, 99, 0, 120]
        self.assertEqual(practice.reverse_c_string(buf), [99, 98, 97, 0, 120])
        self.assertEqual(buf, [97, 98, 99, 0, 120])

    def test_empty_c_string(self):
        self.assertEqual(practice.reverse_c_string([0, 65]), [0, 65])
        self.assertEqual(practice.reverse_c_string([65, 0]), [65, 0])


class BoundedStrcpy(unittest.TestCase):
    def test_truncates_and_null_terminates(self):
        self.assertEqual(practice.bounded_strcpy("hello", 4), [104, 101, 108, 0])
        self.assertEqual(practice.bounded_strcpy("hello", 1), [0])

    def test_pads_short_string(self):
        self.assertEqual(practice.bounded_strcpy("hi", 5), [104, 105, 0, 0, 0])
        self.assertEqual(practice.bounded_strcpy("", 3), [0, 0, 0])
