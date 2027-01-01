import importlib.util
import os
import pathlib
import unittest

UNIT_DIR = pathlib.Path(__file__).resolve().parent.parent
TARGET = os.environ.get("CS_ACADEMY_TARGET", "exercises")
if TARGET not in {"exercises", "solutions"}:
    raise SystemExit("CS_ACADEMY_TARGET must be 'exercises' or 'solutions'")

_spec = importlib.util.spec_from_file_location(
    "practice", UNIT_DIR / TARGET / "practice.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


class TopNTags(unittest.TestCase):
    def test_counts_and_tie_breaker(self):
        self.assertEqual(m.top_n_tags(["db", "api", "db", "auth", "api"], 2), ["api", "db"])
        self.assertEqual(m.top_n_tags(["c", "a", "b"], 2), ["a", "b"])

    def test_edge_cases(self):
        self.assertEqual(m.top_n_tags(["api", "api"], 0), [])
        self.assertEqual(m.top_n_tags(["api"], -1), [])
        self.assertEqual(m.top_n_tags([], 3), [])
        self.assertEqual(m.top_n_tags(["x", "y"], 5), ["x", "y"])


class GroupPortsByHost(unittest.TestCase):
    def test_grouping_and_order(self):
        entries = [("web01", 80), ("db01", 5432), ("web01", 443)]
        result = m.group_ports_by_host(entries)
        self.assertEqual(type(result), dict)
        self.assertEqual(result, {"web01": [80, 443], "db01": [5432]})

    def test_empty(self):
        self.assertEqual(m.group_ports_by_host([]), {})


class RollingLast(unittest.TestCase):
    def test_bounded_window(self):
        self.assertEqual(m.rolling_last(["a", "b", "c", "d"], 2), ["c", "d"])
        self.assertEqual(m.rolling_last([1, 2], 5), [1, 2])

    def test_zero_and_empty(self):
        self.assertEqual(m.rolling_last([1, 2, 3], 0), [])
        self.assertEqual(m.rolling_last([1, 2, 3], -2), [])
        self.assertEqual(m.rolling_last([], 3), [])


if __name__ == "__main__":
    unittest.main()
