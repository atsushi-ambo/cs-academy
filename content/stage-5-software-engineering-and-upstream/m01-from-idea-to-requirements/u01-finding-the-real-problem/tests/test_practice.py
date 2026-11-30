import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    setup = PRACTICE.with_name(name + "_setup.py")
    namespace = runpy.run_path(str(setup)) if setup.is_file() else {}
    return runpy.run_path(str(PRACTICE), init_globals=namespace)[name]


class CountIncidentsTests(unittest.TestCase):
    def test_filters_before_deduplication(self):
        count = load("count_incidents")
        notes = [("p", "renew", False), ("p", "return", True),
                 ("q", "renew", True), ("q", "renew", True),
                 ("p", "renew", True)]
        original = notes[:]
        self.assertEqual(count(notes, "renew"), 2)
        self.assertEqual(count(notes, "return"), 1)
        self.assertEqual(count(notes, "pay"), 0)
        self.assertEqual(notes, original)

    def test_empty_and_success_only(self):
        count = load("count_incidents")
        self.assertEqual(count([], "renew"), 0)
        self.assertEqual(count([("z", "renew", False)], "renew"), 0)


class TrialStatusTests(unittest.TestCase):
    def test_sample_check_has_priority(self):
        status = load("trial_status")
        self.assertEqual(status([True], 2, 1), "too little data")
        self.assertEqual(status([], 1, 0), "too little data")

    def test_threshold_and_input_order(self):
        status = load("trial_status")
        outcomes = [False, True, True]
        self.assertEqual(status(outcomes, 3, 2), "met")
        self.assertEqual(status(outcomes, 2, 3), "missed")
        self.assertEqual(outcomes, [False, True, True])
        self.assertEqual(status([], 0, 0), "met")


class NeedsMoreEvidenceTests(unittest.TestCase):
    def test_reports_small_samples_in_input_order(self):
        find = load("needs_more_evidence")
        groups = [("renew", [False]), ("hold", [True, False]), ("pay", []), ("ask", [True])]
        self.assertEqual(find(groups, 2), ["renew", "pay", "ask"])
        self.assertEqual(groups, [("renew", [False]), ("hold", [True, False]), ("pay", []), ("ask", [True])])

    def test_empty_and_zero_minimum(self):
        find = load("needs_more_evidence")
        self.assertEqual(find([], 3), [])
        self.assertEqual(find([("return", [])], 0), [])


if __name__ == "__main__":
    unittest.main()
