import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class Tokenize(unittest.TestCase):
    def test_valid_expression(self):
        self.assertEqual(
            practice.tokenize(" 12 + (3 * 45) - 6 / 2 "),
            [
                ("NUM", 12), ("OP", "+"), ("OP", "("), ("NUM", 3),
                ("OP", "*"), ("NUM", 45), ("OP", ")"), ("OP", "-"),
                ("NUM", 6), ("OP", "/"), ("NUM", 2),
            ],
        )
        self.assertEqual(practice.tokenize("   "), [])

    def test_invalid_char(self):
        with self.assertRaises(ValueError):
            practice.tokenize("1 + x")


class ParseExpr(unittest.TestCase):
    def test_precedence_and_associativity(self):
        toks = [("NUM", 1), ("OP", "+"), ("NUM", 2), ("OP", "*"), ("NUM", 3)]
        self.assertEqual(
            practice.parse_expr(toks),
            ("binop", "+", ("num", 1), ("binop", "*", ("num", 2), ("num", 3))),
        )
        sub = [("NUM", 10), ("OP", "-"), ("NUM", 3), ("OP", "-"), ("NUM", 2)]
        self.assertEqual(
            practice.parse_expr(sub),
            ("binop", "-", ("binop", "-", ("num", 10), ("num", 3)), ("num", 2)),
        )

    def test_parentheses_and_errors(self):
        toks = [("OP", "("), ("NUM", 1), ("OP", "+"), ("NUM", 2), ("OP", ")"), ("OP", "*"), ("NUM", 3)]
        self.assertEqual(
            practice.parse_expr(toks),
            ("binop", "*", ("binop", "+", ("num", 1), ("num", 2)), ("num", 3)),
        )
        for bad in [[], [("NUM", 1), ("NUM", 2)], [("OP", "("), ("NUM", 1)]]:
            with self.assertRaises(ValueError):
                practice.parse_expr(bad)


class FormatAst(unittest.TestCase):
    def test_format(self):
        self.assertEqual(practice.format_ast(("num", 42)), "42")
        ast = ("binop", "+", ("num", 1), ("binop", "*", ("num", 2), ("num", 3)))
        self.assertEqual(practice.format_ast(ast), "(+ 1 (* 2 3))")
