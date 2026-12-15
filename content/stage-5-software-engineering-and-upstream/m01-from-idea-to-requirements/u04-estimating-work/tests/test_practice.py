import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class ProjectPertTests(unittest.TestCase):
    def test_expected_and_combined_sd(self):
        fn = load("project_pert")
        tasks = [(2, 5, 14), (1, 2, 3)]
        self.assertEqual(fn(tasks), (8.0, 2.03))
        self.assertEqual(fn([]), (0.0, 0.0))


class PlanSprintTests(unittest.TestCase):
    def test_greedy_priority_packing(self):
        fn = load("plan_sprint")
        backlog = [("T1", 5), ("T2", 8), ("T3", 3), ("T4", 2)]
        self.assertEqual(fn(backlog, 10), ["T1", "T3", "T4"])
        self.assertEqual(fn(backlog, 0), [])


class NeedsBreakdownTests(unittest.TestCase):
    def test_flags_only_strictly_above_threshold(self):
        fn = load("needs_breakdown")
        tasks = [
            ("auth", 1, 2, 3),
            ("billing", 2, 5, 14),
            ("search", 2, 4, 8),
        ]
        self.assertEqual(fn(tasks, 1.0), ["billing"])
        self.assertEqual(fn(tasks, 0.5), ["billing", "search"])


if __name__ == "__main__":
    unittest.main()
