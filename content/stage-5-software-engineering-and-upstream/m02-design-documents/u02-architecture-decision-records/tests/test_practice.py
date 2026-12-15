import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class LatestAdrTests(unittest.TestCase):
    def test_chain_and_cycle(self):
        fn = load("latest_adr")
        adrs = {
            1: {"status": "Superseded", "superseded_by": 2},
            2: {"status": "Superseded", "superseded_by": 4},
            4: {"status": "Accepted", "superseded_by": None},
        }
        self.assertEqual(fn(adrs, 1), 4)
        self.assertEqual(fn(adrs, 4), 4)
        cyclic = {
            1: {"status": "Superseded", "superseded_by": 2},
            2: {"status": "Superseded", "superseded_by": 1},
        }
        with self.assertRaises(ValueError):
            fn(cyclic, 1)


class ValidateAdrTests(unittest.TestCase):
    def test_valid_and_invalid_adrs(self):
        fn = load("validate_adr")
        good = {
            "title": "Use PostgreSQL",
            "status": "Accepted",
            "context": "Need ACID",
            "decision": "PostgreSQL 16",
            "consequences": "Manage backups",
            "superseded_by": None,
        }
        self.assertEqual(fn(good), [])
        bad = {
            "title": "Old",
            "status": "Superseded",
            "context": "x",
            "decision": "",
            "consequences": "y",
            "superseded_by": None,
        }
        self.assertEqual(fn(bad), ["missing_fields", "missing_successor"])
        extra = {**good, "superseded_by": 2}
        self.assertEqual(fn(extra), ["unexpected_successor"])


class ActiveAdrIndexTests(unittest.TestCase):
    def test_filters_and_sorts_by_id(self):
        fn = load("active_adr_index")
        adrs = [
            {"id": 10, "title": "Use OAuth", "status": "Accepted"},
            {"id": 2, "title": "Use REST", "status": "Accepted"},
            {"id": 1, "title": "Use XML", "status": "Superseded"},
        ]
        self.assertEqual(fn(adrs), ["ADR-0002: Use REST", "ADR-0010: Use OAuth"])


if __name__ == "__main__":
    unittest.main()
