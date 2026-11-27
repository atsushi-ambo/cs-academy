import ast
import inspect
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice

INF = float("inf")
NAN = float("nan")


def tree(function):
    return ast.parse(inspect.getsource(function))


def reject(test, function, names, division=True):
    for node in ast.walk(tree(function)):
        if isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            test.assertNotIn(name, names, f"Do not call {name} here.")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            test.fail("Do not import modules here.")
        elif division and isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            test.fail("Use whole-number operators, not /.")
        elif isinstance(node, ast.Constant) and isinstance(node.value, float):
            test.fail("Do not use float numbers here.")


class ToCents(unittest.TestCase):
    def test_values(self):
        for text, cents in (("19.99", 1999), ("5", 500), ("0.07", 7), ("0.00", 0), ("0", 0),
                            ("100.10", 10010), ("1234567.89", 123456789), ("0.29", 29),
                            ("4.35", 435), ("1.15", 115), ("20.00", 2000)):
            result = practice.to_cents(text)
            self.assertEqual(result, cents, text)
            self.assertIs(type(result), int)

    def test_no_float(self):
        reject(self, practice.to_cents, {"float", "round", "Decimal"})


class SplitBill(unittest.TestCase):
    def test_examples(self):
        for total, people, shares in ((100, 3, [34, 33, 33]), (0, 3, [0, 0, 0]), (5, 1, [5]),
                                      (10, 5, [2, 2, 2, 2, 2]), (7, 3, [3, 2, 2]),
                                      (1, 4, [1, 0, 0, 0]), (2, 2, [1, 1])):
            self.assertEqual(practice.split_bill(total, people), shares, (total, people))

    def test_exact_sum_and_balance(self):
        for total in (0, 1, 99, 100, 101, 12345, 10 ** 9):
            for people in (1, 2, 3, 7, 10):
                shares = practice.split_bill(total, people)
                self.assertEqual(len(shares), people)
                self.assertEqual(sum(shares), total)
                self.assertLessEqual(max(shares) - min(shares), 1)
                self.assertEqual(shares, sorted(shares, reverse=True))
                self.assertTrue(all(type(share) is int for share in shares))

    def test_no_float(self):
        reject(self, practice.split_bill, {"float", "round", "Decimal"})


class FormatCents(unittest.TestCase):
    def test_values(self):
        for cents, text in ((1999, "19.99"), (5, "0.05"), (100, "1.00"), (0, "0.00"),
                            (123456, "1234.56"), (10, "0.10"), (99, "0.99"), (7000, "70.00"),
                            (10 ** 9, "10000000.00"), (101, "1.01")):
            self.assertEqual(practice.format_cents(cents), text, cents)

    def test_round_trip(self):
        for cents in range(0, 500):
            text = practice.format_cents(cents)
            dollars, rest = text.split(".")
            self.assertEqual(len(rest), 2)
            self.assertEqual(int(dollars) * 100 + int(rest), cents)

    def test_no_float(self):
        reject(self, practice.format_cents, {"float", "round", "format", "Decimal"})
        self.assertFalse(any(isinstance(node, ast.FormattedValue) and node.format_spec is not None
                             for node in ast.walk(tree(practice.format_cents))))


class NearlyEqual(unittest.TestCase):
    def test_close_values(self):
        self.assertIs(practice.nearly_equal(0.1 + 0.2, 0.3, 1e-9), True)
        self.assertIs(practice.nearly_equal(1.0, 1.5, 0.5), True)
        self.assertIs(practice.nearly_equal(5.0, 5.0, 0.0), True)
        self.assertIs(practice.nearly_equal(-0.1, -0.1000000001, 1e-6), True)

    def test_far_values(self):
        self.assertIs(practice.nearly_equal(1.0, 1.1, 0.01), False)
        self.assertIs(practice.nearly_equal(1.0, 1.0000001, 1e-9), False)
        self.assertIs(practice.nearly_equal(0.0, 1e-3, 1e-9), False)

    def test_symmetric(self):
        for a, b in ((1.0, 1.05), (3.0, 2.0), (0.1 + 0.2, 0.3)):
            self.assertEqual(practice.nearly_equal(a, b, 0.1), practice.nearly_equal(b, a, 0.1))

    def test_special_values(self):
        self.assertIs(practice.nearly_equal(INF, INF, 1e-9), True)
        self.assertIs(practice.nearly_equal(-INF, -INF, 1e-9), True)
        self.assertIs(practice.nearly_equal(INF, -INF, 1e-9), False)
        self.assertIs(practice.nearly_equal(INF, 1e308, 1e-9), False)
        self.assertIs(practice.nearly_equal(NAN, NAN, 1e-9), False)
        self.assertIs(practice.nearly_equal(NAN, 1.0, 1e9), False)
        self.assertIs(practice.nearly_equal(1.0, NAN, 1e9), False)

    def test_own_check(self):
        reject(self, practice.nearly_equal, {"isclose", "isnan", "isinf"}, division=False)
