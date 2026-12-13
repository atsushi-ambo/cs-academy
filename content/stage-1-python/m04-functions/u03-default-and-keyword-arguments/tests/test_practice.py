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


class BuildUrl(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(m.build_url("api01"), "https://api01:443/")

    def test_keyword_overrides(self):
        self.assertEqual(
            m.build_url("api01", port=8080, path="health"),
            "https://api01:8080/health",
        )

    def test_custom_scheme_and_leading_slash(self):
        self.assertEqual(
            m.build_url("web01", scheme="http", port=80, path="/status"),
            "http://web01:80/status",
        )


class AddHeader(unittest.TestCase):
    def test_no_shared_default(self):
        first = m.add_header("X-Env", "prod")
        second = m.add_header("X-Region", "tokyo")
        self.assertEqual(first, {"X-Env": "prod"})
        self.assertEqual(second, {"X-Region": "tokyo"})

    def test_does_not_mutate_existing(self):
        existing = {"Accept": "application/json"}
        updated = m.add_header("X-Trace", "abc", headers=existing)
        self.assertEqual(
            updated, {"Accept": "application/json", "X-Trace": "abc"}
        )
        self.assertEqual(existing, {"Accept": "application/json"})


class MergeConfig(unittest.TestCase):
    def test_overrides_and_additions(self):
        base = {"timeout": 5, "retries": 3}
        merged = m.merge_config(base, timeout=10, tls=True)
        self.assertEqual(merged, {"timeout": 10, "retries": 3, "tls": True})
        self.assertEqual(base, {"timeout": 5, "retries": 3})

    def test_no_overrides(self):
        base = {"host": "db01"}
        merged = m.merge_config(base)
        self.assertEqual(merged, {"host": "db01"})
        self.assertIsNot(merged, base)


if __name__ == "__main__":
    unittest.main()
