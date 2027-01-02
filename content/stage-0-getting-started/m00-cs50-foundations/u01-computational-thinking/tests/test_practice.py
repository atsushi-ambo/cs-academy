import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class HalvingSteps(unittest.TestCase):
    def test_zero_and_negative(self):
        self.assertEqual(practice.halving_steps(0), 0)
        self.assertEqual(practice.halving_steps(-5), 0)

    def test_one_and_two(self):
        self.assertEqual(practice.halving_steps(1), 0)
        self.assertEqual(practice.halving_steps(2), 1)

    def test_powers_of_two(self):
        self.assertEqual(practice.halving_steps(16), 4)
        self.assertEqual(practice.halving_steps(1024), 10)

    def test_non_power_of_two(self):
        self.assertEqual(practice.halving_steps(3), 1)
        self.assertEqual(practice.halving_steps(10), 3)


class TicketPrice(unittest.TestCase):
    def test_child_under_six(self):
        self.assertEqual(practice.ticket_price(0), 0)
        self.assertEqual(practice.ticket_price(5), 0)

    def test_youth(self):
        self.assertEqual(practice.ticket_price(6), 800)
        self.assertEqual(practice.ticket_price(17), 800)

    def test_adult(self):
        self.assertEqual(practice.ticket_price(18), 1500)
        self.assertEqual(practice.ticket_price(64), 1500)

    def test_senior(self):
        self.assertEqual(practice.ticket_price(65), 1000)
        self.assertEqual(practice.ticket_price(90), 1000)


class CountCountdown(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(practice.count_countdown(1), [1])
        self.assertEqual(practice.count_countdown(5), [5, 4, 3, 2, 1])

    def test_zero_and_negative(self):
        self.assertEqual(practice.count_countdown(0), [])
        self.assertEqual(practice.count_countdown(-3), [])


if __name__ == "__main__":
    unittest.main()
