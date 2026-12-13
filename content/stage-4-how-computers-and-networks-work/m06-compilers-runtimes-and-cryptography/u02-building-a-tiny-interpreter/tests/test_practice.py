import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EvalAst(unittest.TestCase):
    def test_arithmetic_and_let(self):
        env = {"x": 10}
        ast = ("binop", "+", ("let", "x", ("num", 4), ("binop", "*", ("var", "x"), ("num", 2))), ("var", "x"))
        self.assertEqual(practice.eval_ast(ast, env), 18)
        self.assertEqual(env, {"x": 10})

    def test_short_circuit_if_and_name_error(self):
        ast = ("if", ("var", "x"), ("binop", "//", ("num", 10), ("var", "x")), ("num", 99))
        self.assertEqual(practice.eval_ast(ast, {"x": 0}), 99)
        self.assertEqual(practice.eval_ast(ast, {"x": 2}), 5)
        with self.assertRaises(NameError):
            practice.eval_ast(("var", "missing"), {})


class RunProgram(unittest.TestCase):
    def test_empty_and_sequence(self):
        self.assertEqual(practice.run_program([]), (None, {}))
        stmts = [
            ("assign", "a", ("num", 6)),
            ("assign", "b", ("binop", "+", ("var", "a"), ("num", 4))),
            ("expr", ("binop", "*", ("var", "b"), ("num", 2))),
        ]
        self.assertEqual(practice.run_program(stmts), (20, {"a": 6, "b": 10}))


class EvalWithClosures(unittest.TestCase):
    def test_lexical_scoping_and_currying(self):
        ast = (
            "let", "x", ("num", 10),
            ("let", "f", ("fn", "y", ("binop", "+", ("var", "x"), ("var", "y"))),
                ("let", "x", ("num", 99), ("call", ("var", "f"), ("num", 5))))
        )
        self.assertEqual(practice.eval_with_closures(ast, {}), 15)

        make_adder = ("fn", "a", ("fn", "b", ("binop", "+", ("var", "a"), ("var", "b"))))
        curried = ("call", ("call", make_adder, ("num", 7)), ("num", 8))
        self.assertEqual(practice.eval_with_closures(curried, {}), 15)

    def test_call_non_closure(self):
        with self.assertRaises(TypeError):
            practice.eval_with_closures(("call", ("num", 3), ("num", 1)), {})
