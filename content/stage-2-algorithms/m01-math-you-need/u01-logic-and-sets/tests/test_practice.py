import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ImpliesAll(unittest.TestCase):
    def test_empty(self):
        self.assertTrue(practice.implies_all([]))

    def test_valid_implications(self):
        self.assertTrue(practice.implies_all([(False, False), (False, True), (True, True)]))

    def test_counterexample(self):
        self.assertFalse(practice.implies_all([(True, True), (True, False), (False, False)]))


class PermissionDiff(unittest.TestCase):
    def test_basic(self):
        missing, extra = practice.permission_diff(
            ["read", "write", "deploy"],
            ["read", "audit", "deploy"],
        )
        self.assertEqual(missing, ["write"])
        self.assertEqual(extra, ["audit"])

    def test_duplicates_and_empty(self):
        self.assertEqual(practice.permission_diff(["a", "a"], ["a"]), ([], []))
        self.assertEqual(practice.permission_diff([], ["x", "y"]), ([], ["x", "y"]))


class ClassifyUsers(unittest.TestCase):
    def test_basic(self):
        result = practice.classify_users(["alice", "bob", "cara"], ["bob", "dan"])
        self.assertEqual(
            result,
            {
                "both": ["bob"],
                "only_active": ["alice", "cara"],
                "only_admins": ["dan"],
                "either": ["alice", "bob", "cara", "dan"],
            },
        )

    def test_empty(self):
        result = practice.classify_users([], [])
        self.assertEqual(
            result,
            {"both": [], "only_active": [], "only_admins": [], "either": []},
        )
