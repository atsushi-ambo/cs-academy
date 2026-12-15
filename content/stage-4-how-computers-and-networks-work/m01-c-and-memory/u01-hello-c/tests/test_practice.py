import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ExpandDefines(unittest.TestCase):
    def test_replaces_known_macros(self):
        tokens = ["int", "x", "=", "MAX", "+", "1", ";"]
        macros = {"MAX": "100", "MIN": "0"}
        self.assertEqual(
            practice.expand_defines(tokens, macros),
            ["int", "x", "=", "100", "+", "1", ";"],
        )
        self.assertEqual(tokens, ["int", "x", "=", "MAX", "+", "1", ";"])

    def test_empty_and_no_matches(self):
        self.assertEqual(practice.expand_defines([], {"A": "1"}), [])
        self.assertEqual(practice.expand_defines(["a", "b"], {}), ["a", "b"])


class MissingSymbols(unittest.TestCase):
    def test_finds_sorted_missing(self):
        self.assertEqual(
            practice.missing_symbols(["main", "printf"], ["printf", "helper", "init", "helper"]),
            ["helper", "init"],
        )

    def test_all_resolved(self):
        self.assertEqual(practice.missing_symbols({"main", "puts"}, ["puts"]), [])
        self.assertEqual(practice.missing_symbols([], []), [])
