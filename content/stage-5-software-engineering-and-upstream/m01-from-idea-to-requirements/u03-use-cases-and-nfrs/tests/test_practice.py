import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class PercentileLatencyTests(unittest.TestCase):
    def test_p95_and_non_mutation(self):
        fn = load("percentile_latency")
        raw = [300, 50, 120, 80, 90, 40, 110, 70, 60, 100]
        copy = raw[:]
        self.assertEqual(fn(raw, 95), 300)
        self.assertEqual(fn(raw, 50), 80)
        self.assertEqual(raw, copy)


class MissingUseCaseFieldsTests(unittest.TestCase):
    def test_complete_and_incomplete(self):
        fn = load("missing_use_case_fields")
        complete = {
            "actor": "customer",
            "goal": "place an order",
            "main_flow": ["add item", "pay"],
            "alt_flows": ["card declined"],
        }
        self.assertEqual(fn(complete), [])
        partial = {"actor": " ", "goal": "pay", "main_flow": ["pay"], "alt_flows": []}
        self.assertEqual(fn(partial), ["actor", "alt_flows"])


class FailedNfrsTests(unittest.TestCase):
    def test_checks_all_directions(self):
        fn = load("failed_nfrs")
        targets = {"p95_ms": 250, "availability": 99.9, "rps": 500}
        self.assertEqual(fn({"p95_ms": 200, "availability": 99.95, "rps": 600}, targets), [])
        self.assertEqual(fn({"p95_ms": 280, "availability": 99.8, "rps": 500}, targets), ["availability", "p95_ms"])
        self.assertEqual(fn({"p95_ms": 250, "availability": 99.9, "rps": 499}, targets), ["rps"])


if __name__ == "__main__":
    unittest.main()
