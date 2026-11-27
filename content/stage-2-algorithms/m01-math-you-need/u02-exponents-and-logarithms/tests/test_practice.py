import ast
import inspect
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice

SHORTCUTS = {"log", "log2", "log10", "bit_length", "bin", "hex", "oct", "format", "ceil", "floor"}


def reject_shortcuts(test, function):
    for node in ast.walk(ast.parse(inspect.getsource(function))):
        if isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            test.assertNotIn(name, SHORTCUTS, "Use a loop instead of a ready-made shortcut.")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            test.fail("Do not import modules here.")


class Halvings(unittest.TestCase):
    def test_small_values(self):
        for n, count in ((1, 0), (2, 1), (3, 1), (4, 2), (7, 2), (8, 3), (9, 3), (20, 4),
                         (100, 6), (1000, 9), (1024, 10), (1025, 10)):
            self.assertEqual(practice.halvings(n), count, n)

    def test_large_values_are_fast(self):
        self.assertEqual(practice.halvings(10 ** 6), 19)
        self.assertEqual(practice.halvings(2 ** 40), 40)
        self.assertEqual(practice.halvings(2 ** 40 - 1), 39)
        self.assertEqual(practice.halvings(10 ** 18), 59)

    def test_doubling_adds_one(self):
        for n in (5, 77, 1234):
            self.assertEqual(practice.halvings(2 * n), practice.halvings(n) + 1)

    def test_loop_not_shortcut(self):
        reject_shortcuts(self, practice.halvings)


class IntLog2(unittest.TestCase):
    def test_values(self):
        for n, k in ((1, 0), (2, 1), (3, 1), (4, 2), (5, 2), (8, 3), (15, 3), (16, 4),
                     (1000, 9), (1023, 9), (1024, 10), (10 ** 6, 19), (10 ** 9, 29)):
            self.assertEqual(practice.int_log2(n), k, n)

    def test_boundaries_of_every_power(self):
        for k in range(0, 60):
            self.assertEqual(practice.int_log2(2 ** k), k)
            if k > 1:
                self.assertEqual(practice.int_log2(2 ** k - 1), k - 1)
                self.assertEqual(practice.int_log2(2 ** k + 1), k)

    def test_loop_not_shortcut(self):
        reject_shortcuts(self, practice.int_log2)


class LevelsNeeded(unittest.TestCase):
    def test_values(self):
        for count, levels in ((0, 0), (1, 1), (2, 2), (3, 2), (4, 3), (7, 3), (8, 4),
                              (15, 4), (16, 5), (1000, 10), (10 ** 6, 20)):
            self.assertEqual(practice.levels_needed(count), levels, count)

    def test_capacity_rule(self):
        for count in (0, 1, 5, 31, 32, 500, 65535, 65536, 10 ** 12):
            h = practice.levels_needed(count)
            self.assertGreaterEqual(2 ** h - 1, count)
            if h > 0:
                self.assertLess(2 ** (h - 1) - 1, count)

    def test_loop_not_shortcut(self):
        reject_shortcuts(self, practice.levels_needed)
