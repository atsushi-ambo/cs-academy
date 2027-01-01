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


class AddItem(unittest.TestCase):
    def test_independent_defaults(self):
        first = m.add_item("a")
        second = m.add_item("b")
        self.assertEqual(first, ["a"])
        self.assertEqual(second, ["b"])
        self.assertIsNot(first, second)

    def test_existing_bucket(self):
        bucket = ["x"]
        result = m.add_item("y", bucket)
        self.assertIs(result, bucket)
        self.assertEqual(bucket, ["x", "y"])


class ApplyPipeline(unittest.TestCase):
    def test_transforms_without_mutating(self):
        raw = [" web ", "DB"]
        result = m.apply_pipeline(raw, lambda s: s.strip().lower())
        self.assertEqual(result, ["web", "db"])
        self.assertEqual(raw, [" web ", "DB"])

    def test_empty(self):
        self.assertEqual(m.apply_pipeline([], str.upper), [])


class ParseHealthArgs(unittest.TestCase):
    def test_defaults_and_flag(self):
        self.assertEqual(
            m.parse_health_args(["--host", "api01"]),
            {"host": "api01", "port": 443, "verbose": False},
        )
        self.assertEqual(
            m.parse_health_args(["--host", "db01", "--port", "5432", "--verbose"]),
            {"host": "db01", "port": 5432, "verbose": True},
        )

    def test_missing_required_host(self):
        with self.assertRaises(SystemExit):
            m.parse_health_args(["--port", "80"])


if __name__ == "__main__":
    unittest.main()
