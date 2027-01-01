import importlib.util
import inspect
import itertools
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


class EvenValues(unittest.TestCase):
    def test_is_generator_and_filters(self):
        gen = m.even_values([1, 2, 3, 4, 6])
        self.assertTrue(inspect.isgenerator(gen))
        self.assertEqual(list(gen), [2, 4, 6])
        self.assertEqual(list(gen), [])

    def test_works_on_iterator_and_empty(self):
        self.assertEqual(list(m.even_values(iter([-4, -3, 0, 5]))), [-4, 0])
        self.assertEqual(list(m.even_values([])), [])


class StreamErrors(unittest.TestCase):
    def test_is_generator_and_strips(self):
        logs = [" INFO boot\n", " ERROR disk full \n", " error lower\n", " ERROR timeout\n"]
        gen = m.stream_errors(logs, "ERROR")
        self.assertTrue(inspect.isgenerator(gen))
        self.assertEqual(next(gen), "ERROR disk full")
        self.assertEqual(next(gen), "ERROR timeout")
        self.assertEqual(list(gen), [])

    def test_default_keyword(self):
        self.assertEqual(list(m.stream_errors(["ok", "ERROR boom"])), ["ERROR boom"])


class TakeWindow(unittest.TestCase):
    def test_slices_finite_and_infinite_iterators(self):
        self.assertEqual(m.take_window(iter([10, 20, 30, 40, 50]), 1, 3), [20, 30, 40])
        self.assertEqual(m.take_window(itertools.count(100), 2, 3), [102, 103, 104])

    def test_zero_and_short(self):
        self.assertEqual(m.take_window([1, 2], 1, 5), [2])
        self.assertEqual(m.take_window([1, 2, 3], 0, 0), [])
        self.assertEqual(m.take_window([1, 2, 3], 0, -2), [])


if __name__ == "__main__":
    unittest.main()
