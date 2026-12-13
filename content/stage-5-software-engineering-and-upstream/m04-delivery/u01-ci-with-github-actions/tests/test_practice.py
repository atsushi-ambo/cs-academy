import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class ExpandMatrixTests(unittest.TestCase):
    def test_cartesian_product_and_exclude(self):
        fn = load("expand_matrix")
        axes = {"os": ["ubuntu", "macos"], "py": ["3.12", "3.13"]}
        ex = [{"os": "macos", "py": "3.12"}]
        self.assertEqual(
            fn(axes, ex),
            [
                {"os": "ubuntu", "py": "3.12"},
                {"os": "ubuntu", "py": "3.13"},
                {"os": "macos", "py": "3.13"},
            ],
        )


class WorkflowWavesTests(unittest.TestCase):
    def test_waves_and_cycle_detection(self):
        fn = load("workflow_waves")
        jobs = {"lint": [], "test": [], "build": ["lint", "test"], "deploy": ["build"]}
        self.assertEqual(fn(jobs), [["lint", "test"], ["build"], ["deploy"]])
        with self.assertRaises(ValueError):
            fn({"a": ["b"], "b": ["a"]})
        with self.assertRaises(ValueError):
            fn({"a": ["missing"]})


class PrGateReportTests(unittest.TestCase):
    def test_gate_statuses(self):
        fn = load("pr_gate_report")
        self.assertEqual(
            fn(["lint", "test"], {"lint": "pass", "test": "pass", "opt": "fail"}),
            {"can_merge": True, "failing": [], "pending": []},
        )
        self.assertEqual(
            fn(["lint", "test", "build"], {"lint": "pass", "test": "fail"}),
            {"can_merge": False, "failing": ["test"], "pending": ["build"]},
        )


if __name__ == "__main__":
    unittest.main()
