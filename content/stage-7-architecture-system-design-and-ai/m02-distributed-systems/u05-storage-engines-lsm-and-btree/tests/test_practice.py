import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class LookupLsm(unittest.TestCase):
    def test_memtable_shadows_sstables(self):
        memtable = {"k1": "latest"}
        sstables = [{"k1": "mid", "k2": "old"}, {"k1": "oldest"}]
        self.assertEqual(practice.lookup_lsm(memtable, sstables, "k1"), "latest")
        self.assertEqual(practice.lookup_lsm(memtable, sstables, "k2"), "old")

    def test_tombstone_stops_lookup(self):
        memtable = {"k1": None}
        sstables = [{"k1": "v2"}, {"k1": "v1"}]
        self.assertIsNone(practice.lookup_lsm(memtable, sstables, "k1"))

    def test_tombstone_in_newer_sstable_stops_lookup(self):
        sstables = [{"k1": None}, {"k1": "v1"}]
        self.assertIsNone(practice.lookup_lsm({}, sstables, "k1"))
        self.assertIsNone(practice.lookup_lsm({}, sstables, "missing"))


class CompactSstables(unittest.TestCase):
    def test_newer_overwrites_older_and_keeps_tombstones_by_default(self):
        newer = [("a", "2"), ("c", None)]
        older = [("a", "1"), ("b", "1"), ("c", "old")]
        self.assertEqual(
            practice.compact_sstables(newer, older),
            [("a", "2"), ("b", "1"), ("c", None)],
        )

    def test_drop_tombstones_removes_none_entries(self):
        newer = [("a", "2"), ("c", None)]
        older = [("a", "1"), ("b", "1"), ("c", "old")]
        self.assertEqual(
            practice.compact_sstables(newer, older, drop_tombstones=True),
            [("a", "2"), ("b", "1")],
        )

    def test_inputs_unchanged(self):
        newer = [("b", "2")]
        older = [("a", "1")]
        practice.compact_sstables(newer, older)
        self.assertEqual(newer, [("b", "2")])
        self.assertEqual(older, [("a", "1")])


class BtreeSearchLeaf(unittest.TestCase):
    def test_routes_below_between_equal_and_above(self):
        keys = [10, 20, 30]
        children = ["p0", "p1", "p2", "p3"]
        self.assertEqual(practice.btree_search_leaf(keys, children, 5), "p0")
        self.assertEqual(practice.btree_search_leaf(keys, children, 10), "p1")
        self.assertEqual(practice.btree_search_leaf(keys, children, 19), "p1")
        self.assertEqual(practice.btree_search_leaf(keys, children, 20), "p2")
        self.assertEqual(practice.btree_search_leaf(keys, children, 30), "p3")
        self.assertEqual(practice.btree_search_leaf(keys, children, 99), "p3")

    def test_empty_keys(self):
        self.assertEqual(practice.btree_search_leaf([], ["only"], 42), "only")
