import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FormatGreeting(unittest.TestCase):
    def test_student(self):
        self.assertEqual(
            practice.format_greeting("Aoi", "Student"),
            "Hello, Aoi! Welcome to CS Academy (Student).",
        )

    def test_mentor(self):
        self.assertEqual(
            practice.format_greeting("Ken", "Mentor"),
            "Hello, Ken! Welcome to CS Academy (Mentor).",
        )

    def test_unicode_name(self):
        self.assertEqual(
            practice.format_greeting("さくら", "Learner"),
            "Hello, さくら! Welcome to CS Academy (Learner).",
        )


class AddTextNumbers(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(practice.add_text_numbers("12", "8"), 20)

    def test_whitespace(self):
        self.assertEqual(practice.add_text_numbers("  45 ", "\t5\n"), 50)

    def test_negative_and_zero(self):
        self.assertEqual(practice.add_text_numbers("-7", "7"), 0)
        self.assertEqual(practice.add_text_numbers(" -10 ", "-3"), -13)


class ReceiptLine(unittest.TestCase):
    def test_coffee(self):
        self.assertEqual(practice.receipt_line("Coffee", 300, 3), "Coffee x3 = 900 JPY")

    def test_zero_qty(self):
        self.assertEqual(practice.receipt_line("Bagel", 250, 0), "Bagel x0 = 0 JPY")

    def test_single_item(self):
        self.assertEqual(practice.receipt_line("Matcha Latte", 520, 1), "Matcha Latte x1 = 520 JPY")


if __name__ == "__main__":
    unittest.main()
