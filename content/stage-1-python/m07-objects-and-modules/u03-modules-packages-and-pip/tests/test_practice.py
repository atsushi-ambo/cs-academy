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


class ParseRequirement(unittest.TestCase):
    def test_pinned_with_comment(self):
        self.assertEqual(
            m.parse_requirement("requests==2.32.3 # http client"),
            ("requests", "==2.32.3"),
        )

    def test_range_and_unpinned(self):
        self.assertEqual(m.parse_requirement("pytest>=8.0"), ("pytest", ">=8.0"))
        self.assertEqual(m.parse_requirement("  ruff  "), ("ruff", ""))

    def test_blank_and_comment(self):
        self.assertIsNone(m.parse_requirement(""))
        self.assertIsNone(m.parse_requirement("   # comment only"))


class ModuleToPath(unittest.TestCase):
    def test_module_and_package(self):
        self.assertEqual(m.module_to_path("netops.checks.http"), "netops/checks/http.py")
        self.assertEqual(
            m.module_to_path("netops.checks", is_package=True),
            "netops/checks/__init__.py",
        )

    def test_invalid_names_raise(self):
        for bad in ("", "netops..http", "123.mod", "my-pkg.core"):
            with self.assertRaises(ValueError):
                m.module_to_path(bad)


class FindUnpinned(unittest.TestCase):
    def test_mixed_requirements(self):
        text = """
        # core deps
        requests==2.32.3
        pytest>=8.0
        ruff  # linter
        httpx==0.28.1
        pydantic~=2.9
        """
        self.assertEqual(m.find_unpinned(text), ["pytest", "ruff", "pydantic"])

    def test_all_pinned(self):
        self.assertEqual(m.find_unpinned("httpx==0.28.1\npytest==8.3.4\n"), [])


if __name__ == "__main__":
    unittest.main()
