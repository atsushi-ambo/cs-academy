import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    return runpy.run_path(str(PRACTICE))[name]


class SortVersionsTests(unittest.TestCase):
    def test_numeric_order_and_non_mutation(self):
        fn = load("sort_versions")
        raw = ["v1.10.0", "v1.2.0", "1.9.5", "v2.0.0"]
        copy = raw[:]
        self.assertEqual(fn(raw), ["v1.2.0", "1.9.5", "v1.10.0", "v2.0.0"])
        self.assertEqual(raw, copy)


class NextVersionTests(unittest.TestCase):
    def test_bump_precedence(self):
        fn = load("next_version")
        self.assertEqual(fn("1.2.3", ["fix: bug", "feat: new"]), "1.3.0")
        self.assertEqual(fn("1.2.3", ["feat!: drop v1", "fix: bug"]), "2.0.0")
        self.assertEqual(fn("1.2.3", ["fix: typo"]), "1.2.4")
        self.assertEqual(fn("1.2.3", ["docs: readme"]), "1.2.3")
        self.assertEqual(fn("1.2.3", []), "1.2.3")


class BuildChangelogTests(unittest.TestCase):
    def test_groups_conventional_commits(self):
        fn = load("build_changelog")
        commits = [
            "feat!: rename field",
            "feat: add search",
            "fix: null check",
            "chore: bump linter",
        ]
        self.assertEqual(
            fn(commits),
            {
                "breaking": ["rename field"],
                "features": ["add search"],
                "fixes": ["null check"],
            },
        )


if __name__ == "__main__":
    unittest.main()
