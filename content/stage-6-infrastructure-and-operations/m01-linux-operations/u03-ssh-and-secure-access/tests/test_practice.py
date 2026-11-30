import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CheckHost(unittest.TestCase):
    def test_unknown(self):
        self.assertEqual(practice.check_host({}, "new", "a"), "unknown")
        self.assertEqual(practice.check_host({"lab": "a"}, "new", "a"), "unknown")

    def test_changed(self):
        self.assertEqual(practice.check_host({"lab": "a", "old": "b"}, "lab", "b"), "changed")

    def test_known_and_unchanged(self):
        known = {"lab": "a"}
        self.assertEqual(practice.check_host(known, "lab", "a"), "known")
        self.assertEqual(known, {"lab": "a"})


class AllowedKey(unittest.TestCase):
    def test_list_includes_key(self):
        accounts = {"logs": ["k1", "k2"]}
        self.assertIs(practice.allowed_key(accounts, "logs", "k2"), True)
        self.assertEqual(accounts, {"logs": ["k1", "k2"]})

    def test_wrong_account(self):
        self.assertIs(practice.allowed_key({"a": ["key"], "b": ["KEY"]}, "b", "key"), False)

    def test_absent_and_empty(self):
        self.assertIs(practice.allowed_key({}, "new", "key"), False)
        self.assertIs(practice.allowed_key({"new": []}, "new", "key"), False)


class LoginOutcome(unittest.TestCase):
    def test_unknown(self):
        self.assertEqual(practice.login_outcome("unknown", True), "verify first")
        self.assertEqual(practice.login_outcome("unknown", False), "verify first")

    def test_changed(self):
        self.assertEqual(practice.login_outcome("changed", True), "stop: changed key")
        self.assertEqual(practice.login_outcome("changed", False), "stop: changed key")

    def test_known(self):
        self.assertEqual(practice.login_outcome("known", True), "session")
        self.assertEqual(practice.login_outcome("known", False), "access denied")
