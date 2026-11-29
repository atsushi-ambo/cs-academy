import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class IsWorker(unittest.TestCase):
    def test_empty(self):
        self.assertIs(practice.is_worker(""), False)

    def test_one_character(self):
        self.assertIs(practice.is_worker("w"), True)

    def test_lowercase(self):
        self.assertIs(practice.is_worker("web"), True)

    def test_case_sensitive(self):
        self.assertIs(practice.is_worker("Web"), False)

    def test_later_w(self):
        self.assertIs(practice.is_worker("new"), False)


class WithinBudget(unittest.TestCase):
    def test_missing(self):
        self.assertIs(practice.within_budget(None, 100), False)

    def test_zero(self):
        self.assertIs(practice.within_budget(0, 100), True)

    def test_negative(self):
        self.assertEqual(practice.within_budget(-1, 100), False)

    def test_just_inside(self):
        self.assertIs(practice.within_budget(49, 50), True)
        self.assertIs(practice.within_budget(99, 100), True)

    def test_at_limit(self):
        self.assertIs(practice.within_budget(50, 50), False)
        self.assertIs(practice.within_budget(100, 100), False)


class ShouldPage(unittest.TestCase):
    def test_quiet(self):
        self.assertIs(practice.should_page(249, 4, False), False)

    def test_latency_boundary(self):
        self.assertIs(practice.should_page(250, 0, False), True)

    def test_error_boundary(self):
        self.assertIs(practice.should_page(0, 5, False), True)

    def test_maintenance_blocks_latency(self):
        self.assertEqual(practice.should_page(300, 0, True), False)

    def test_maintenance_blocks_errors(self):
        self.assertEqual(practice.should_page(0, 6, True), False)

    def test_both_reasons(self):
        self.assertEqual(practice.should_page(250, 5, False), True)
