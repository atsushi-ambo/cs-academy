import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MvccRead(unittest.TestCase):
    def test_picks_highest_committed_version_within_snapshot(self):
        versions = [(5, "v3"), (1, "v1"), (3, "v2"), (4, "uncommitted")]
        self.assertEqual(practice.mvcc_read(versions, 4, {1, 3, 5}), "v2")
        self.assertEqual(practice.mvcc_read(versions, 5, {1, 3, 5}), "v3")

    def test_returns_none_when_no_visible_version(self):
        self.assertIsNone(practice.mvcc_read([(5, "v1")], 3, {5}))
        self.assertIsNone(practice.mvcc_read([(2, "v1")], 3, set()))
        self.assertIsNone(practice.mvcc_read([], 3, {1}))


class HasWriteConflict(unittest.TestCase):
    def test_detects_overlapping_write_set(self):
        self.assertTrue(practice.has_write_conflict({"a", "b"}, [{"c"}, {"b", "d"}]))

    def test_disjoint_write_sets_have_no_conflict(self):
        self.assertFalse(practice.has_write_conflict({"a"}, [{"b"}, {"c"}]))
        self.assertFalse(practice.has_write_conflict({"a"}, []))


class DetectWriteSkew(unittest.TestCase):
    def test_classic_on_call_write_skew(self):
        self.assertTrue(
            practice.detect_write_skew(
                {"alice", "bob"}, {"alice"}, {"alice", "bob"}, {"bob"}
            )
        )

    def test_same_key_write_is_not_write_skew(self):
        self.assertFalse(
            practice.detect_write_skew({"x"}, {"x"}, {"x"}, {"x"})
        )

    def test_one_way_overlap_is_not_write_skew(self):
        self.assertFalse(
            practice.detect_write_skew({"a", "b"}, {"a"}, {"c"}, {"b"})
        )
