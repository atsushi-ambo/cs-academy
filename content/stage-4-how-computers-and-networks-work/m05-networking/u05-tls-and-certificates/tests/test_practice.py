import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class LeafOk(unittest.TestCase):
    def test_matched_end(self):
        self.assertEqual(practice.leaf_ok(["desk.example"], "desk.example", 10, 20, 20), True)

    def test_matched_start(self):
        self.assertEqual(practice.leaf_ok(["desk.example"], "desk.example", 10, 20, 10), True)

    def test_suffix_mismatch(self):
        self.assertEqual(practice.leaf_ok(["bad-desk.example"], "desk.example", 10, 20, 15), False)

    def test_empty_names(self):
        self.assertEqual(practice.leaf_ok([], "desk.example", 10, 20, 15), False)

    def test_too_early(self):
        self.assertEqual(practice.leaf_ok(["desk.example"], "desk.example", 10, 20, 9), False)

    def test_expired(self):
        self.assertEqual(practice.leaf_ok(["desk.example"], "desk.example", 10, 20, 21), False)


class PathOk(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(
            practice.path_ok(["leaf", "mid", "root"], [("leaf", "mid"), ("mid", "root")], ["root"]),
            True,
        )

    def test_missing_first(self):
        self.assertEqual(
            practice.path_ok(["leaf", "mid", "root"], [("mid", "root")], ["root"]), False
        )

    def test_missing_second(self):
        self.assertIs(
            practice.path_ok(["leaf", "mid", "root"], [("leaf", "mid")], ["root"]), False
        )

    def test_reversed_link(self):
        self.assertEqual(practice.path_ok(["leaf", "root"], [("root", "leaf")], ["root"]), False)

    def test_untrusted(self):
        self.assertEqual(practice.path_ok(["leaf", "other"], [("leaf", "other")], ["root"]), False)

    def test_anchor_only(self):
        self.assertEqual(practice.path_ok(["root"], [], ["root"]), True)

    def test_empty(self):
        self.assertEqual(practice.path_ok([], [], ["root"]), False)


class CertificateResult(unittest.TestCase):
    def test_all_pass(self):
        self.assertEqual(practice.certificate_result(True, True, True), "OK")

    def test_trust_first(self):
        self.assertEqual(practice.certificate_result(False, False, False), "trust")

    def test_time_before_name(self):
        self.assertEqual(practice.certificate_result(True, False, False), "time")

    def test_name_only(self):
        self.assertEqual(practice.certificate_result(True, True, False), "name")


if __name__ == "__main__":
    unittest.main()
