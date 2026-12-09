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


class CountWords(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(m.count_words(["ok", "err", "ok", "warn", "ok"]), {"ok": 3, "err": 1, "warn": 1})

    def test_empty(self):
        self.assertEqual(m.count_words([]), {})

    def test_does_not_mutate_input(self):
        words = ["a", "b", "a"]
        m.count_words(words)
        self.assertEqual(words, ["a", "b", "a"])


class InvertUnique(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(m.invert_unique({"http": 80, "https": 443}), {80: "http", 443: "https"})

    def test_empty(self):
        self.assertEqual(m.invert_unique({}), {})

    def test_duplicate_values_raise(self):
        with self.assertRaises(ValueError):
            m.invert_unique({"a": 1, "b": 1})

    def test_does_not_mutate_input(self):
        original = {"x": 10}
        result = m.invert_unique(original)
        self.assertEqual(original, {"x": 10})
        self.assertIsNot(result, original)


class GroupByRole(unittest.TestCase):
    def test_normal(self):
        servers = [("web01", "web"), ("db01", "db"), ("web02", "web"), ("cache01", "cache")]
        self.assertEqual(
            m.group_by_role(servers),
            {"web": ["web01", "web02"], "db": ["db01"], "cache": ["cache01"]},
        )

    def test_empty(self):
        self.assertEqual(m.group_by_role([]), {})

    def test_does_not_mutate_input(self):
        servers = [("web01", "web"), ("web02", "web")]
        m.group_by_role(servers)
        self.assertEqual(servers, [("web01", "web"), ("web02", "web")])


if __name__ == "__main__":
    unittest.main()
