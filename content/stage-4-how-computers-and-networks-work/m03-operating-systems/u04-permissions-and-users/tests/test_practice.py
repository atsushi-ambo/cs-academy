import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ModeToSymbolic(unittest.TestCase):
    def test_common_modes(self):
        self.assertEqual(practice.mode_to_symbolic(0o755), "rwxr-xr-x")
        self.assertEqual(practice.mode_to_symbolic(0o644), "rw-r--r--")
        self.assertEqual(practice.mode_to_symbolic(0o600), "rw-------")
        self.assertEqual(practice.mode_to_symbolic(0o000), "---------")


class CanAccess(unittest.TestCase):
    def test_owner_group_other_precedence(self):
        # Owner has 0, group/other have rwx -> owner is denied!
        self.assertFalse(practice.can_access(1000, {200}, 1000, 200, 0o077, "r"))
        # Group member allowed read, denied write on 0o640
        self.assertTrue(practice.can_access(1001, {200}, 1000, 200, 0o640, "r"))
        self.assertFalse(practice.can_access(1001, {200}, 1000, 200, 0o640, "w"))
        # Other user uses other triplet
        self.assertTrue(practice.can_access(1002, {300}, 1000, 200, 0o644, "r"))
        self.assertFalse(practice.can_access(1002, {300}, 1000, 200, 0o640, "r"))

    def test_root_rules(self):
        self.assertTrue(practice.can_access(0, {0}, 1000, 200, 0o000, "r"))
        self.assertTrue(practice.can_access(0, {0}, 1000, 200, 0o000, "w"))
        self.assertFalse(practice.can_access(0, {0}, 1000, 200, 0o644, "x"))
        self.assertTrue(practice.can_access(0, {0}, 1000, 200, 0o645, "x"))
