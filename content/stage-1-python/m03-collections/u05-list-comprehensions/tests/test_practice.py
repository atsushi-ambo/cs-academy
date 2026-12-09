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


class CleanHostnames(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(m.clean_hostnames([" Web01 ", "  ", "", "DB01"]), ["web01", "db01"])

    def test_empty(self):
        self.assertEqual(m.clean_hostnames([]), [])

    def test_all_blank(self):
        self.assertEqual(m.clean_hostnames(["", "   ", "\t"]), [])

    def test_does_not_mutate_input(self):
        raw = [" Web01 ", "DB01"]
        m.clean_hostnames(raw)
        self.assertEqual(raw, [" Web01 ", "DB01"])


class LabelLatencies(unittest.TestCase):
    def test_normal_and_boundary(self):
        self.assertEqual(m.label_latencies([120, 500, 800], 500), ["ok", "ok", "slow"])

    def test_empty(self):
        self.assertEqual(m.label_latencies([], 500), [])

    def test_does_not_mutate_input(self):
        times = [100, 600]
        m.label_latencies(times, 500)
        self.assertEqual(times, [100, 600])


class FlattenEven(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(m.flatten_even([[1, 2, 3], [4, 5], [6]]), [2, 4, 6])

    def test_with_empty_rows_and_negatives(self):
        self.assertEqual(m.flatten_even([[], [-4, -3, 0], [1]]), [-4, 0])

    def test_empty(self):
        self.assertEqual(m.flatten_even([]), [])

    def test_does_not_mutate_input(self):
        matrix = [[1, 2], [3, 4]]
        m.flatten_even(matrix)
        self.assertEqual(matrix, [[1, 2], [3, 4]])


if __name__ == "__main__":
    unittest.main()
