import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ReadSeconds(unittest.TestCase):
    def test_fractional_reading(self):
        value = practice.read_seconds(" 1250.5 ")
        self.assertIs(type(value), float)
        self.assertAlmostEqual(value, 1.2505)

    def test_zero(self):
        self.assertEqual(practice.read_seconds("0"), 0.0)

    def test_empty(self):
        with self.assertRaises(ValueError):
            practice.read_seconds("")

    def test_spaces_only(self):
        with self.assertRaises(ValueError):
            practice.read_seconds("  ")


class FieldLabel(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(practice.field_label(None), "[missing]")

    def test_empty(self):
        self.assertEqual(practice.field_label(""), "[]")

    def test_zero_text(self):
        self.assertEqual(practice.field_label("0"), "[0]")

    def test_keep_spaces(self):
        self.assertEqual(practice.field_label(" x "), "[ x ]")


class ReadQueueCount(unittest.TestCase):
    def test_missing(self):
        self.assertIsNone(practice.read_queue_count(None))

    def test_zero(self):
        result = practice.read_queue_count(" 0 ")
        self.assertIs(type(result), int)
        self.assertEqual(result, 0)

    def test_signed_text(self):
        self.assertEqual(practice.read_queue_count(" +25 "), 25)

    def test_empty(self):
        with self.assertRaises(ValueError):
            practice.read_queue_count("")

    def test_fraction(self):
        with self.assertRaises(ValueError):
            practice.read_queue_count("1.5")
