import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class SequenceParticipantsTests(unittest.TestCase):
    def test_preserves_first_appearance(self):
        fn = load("sequence_participants")
        msgs = [
            ("Browser", "API", "POST /login"),
            ("API", "DB", "SELECT user"),
            ("DB", "API", "row"),
            ("API", "Browser", "200 OK"),
        ]
        self.assertEqual(fn(msgs), ["Browser", "API", "DB"])
        self.assertEqual(fn([]), [])


class ErValidationErrorsTests(unittest.TestCase):
    def test_valid_and_invalid_relations(self):
        fn = load("er_validation_errors")
        entities = ["users", "orders"]
        self.assertEqual(fn(entities, [("users", "1:N", "orders")]), [])
        self.assertEqual(
            fn(entities, [("users", "many", "items")]),
            ["invalid_cardinality:many", "unknown_entity:items"],
        )


class HasDependencyCycleTests(unittest.TestCase):
    def test_acyclic_and_cyclic_graphs(self):
        fn = load("has_dependency_cycle")
        acyclic = {"web": ["api"], "api": ["db"], "db": []}
        self.assertFalse(fn(acyclic))
        three_cycle = {"a": ["b"], "b": ["c"], "c": ["a"]}
        self.assertTrue(fn(three_cycle))
        self_loop = {"a": ["a"], "b": []}
        self.assertTrue(fn(self_loop))


if __name__ == "__main__":
    unittest.main()
