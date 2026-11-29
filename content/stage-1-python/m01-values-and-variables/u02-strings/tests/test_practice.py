import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ServiceSlug(unittest.TestCase):
    def test_outer_whitespace(self):
        self.assertEqual(practice.service_slug(" \tapi west\n"), "api-west")

    def test_duplicate_spaces(self):
        self.assertEqual(practice.service_slug("db  west"), "db--west")

    def test_empty(self):
        self.assertEqual(practice.service_slug(""), "")

    def test_one_character(self):
        self.assertEqual(practice.service_slug(" X "), "X")

    def test_keep_case_and_existing_dash(self):
        self.assertEqual(practice.service_slug(" Edge-A "), "Edge-A")


class TimingLabel(unittest.TestCase):
    def test_zeros(self):
        self.assertEqual(practice.timing_label(0, 0.0), "jobs=0000 seconds=0.00")

    def test_one_job(self):
        self.assertEqual(practice.timing_label(1, 1.375), "jobs=0001 seconds=1.38")

    def test_keep_digits(self):
        self.assertEqual(practice.timing_label(12500, 14.5), "jobs=12500 seconds=14.50")


class ParseEvent(unittest.TestCase):
    def test_more_pipes(self):
        self.assertEqual(
            practice.parse_event(" INFO | api | beat | east | west "),
            ("INFO", "api", "beat | east | west"),
        )

    def test_empty_message(self):
        self.assertEqual(practice.parse_event(" INFO | api |  "), ("INFO", "api", ""))

    def test_one_character_fields(self):
        self.assertEqual(practice.parse_event("I|a|x"), ("I", "a", "x"))

    def test_duplicate_fields(self):
        self.assertEqual(practice.parse_event(" same | same | same "), ("same", "same", "same"))

    def test_empty_fields(self):
        self.assertEqual(practice.parse_event("||"), ("", "", ""))
