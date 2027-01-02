import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class HashJoin(unittest.TestCase):
    def test_empty_inputs(self):
        self.assertEqual(practice.hash_join([], [{"k": 1}], "k", "k"), [])
        self.assertEqual(practice.hash_join([{"k": 1}], [], "k", "k"), [])

    def test_preserves_right_order_and_overwrites_overlapping_keys(self):
        left = [
            {"id": 1, "name": "Ada", "shared": "L1"},
            {"id": 2, "name": "Lin", "shared": "L2"},
        ]
        right = [
            {"uid": 2, "score": 80, "shared": "R2"},
            {"uid": 1, "score": 95, "shared": "R1"},
        ]
        self.assertEqual(
            practice.hash_join(left, right, "id", "uid"),
            [
                {"id": 2, "name": "Lin", "uid": 2, "score": 80, "shared": "R2"},
                {"id": 1, "name": "Ada", "uid": 1, "score": 95, "shared": "R1"},
            ],
        )

    def test_duplicate_keys_preserve_bucket_order(self):
        left = [{"k": 5, "v": "first"}, {"k": 5, "v": "second"}, {"k": 6, "v": "skip"}]
        right = [{"rk": 5, "tag": "A"}, {"rk": 5, "tag": "B"}]
        self.assertEqual(
            practice.hash_join(left, right, "k", "rk"),
            [
                {"k": 5, "v": "first", "rk": 5, "tag": "A"},
                {"k": 5, "v": "second", "rk": 5, "tag": "A"},
                {"k": 5, "v": "first", "rk": 5, "tag": "B"},
                {"k": 5, "v": "second", "rk": 5, "tag": "B"},
            ],
        )


class SortMergeJoin(unittest.TestCase):
    def test_empty_or_no_matches(self):
        self.assertEqual(practice.sort_merge_join([], [(1, "a")]), [])
        self.assertEqual(practice.sort_merge_join([(1, "a")], [(2, "b")]), [])

    def test_unsorted_with_duplicates(self):
        left = [(3, "c"), (1, "b"), (1, "a"), (5, "e")]
        right = [(1, 20), (3, 30), (1, 10), (4, 40)]
        self.assertEqual(
            practice.sort_merge_join(left, right),
            [
                (1, "a", 10),
                (1, "a", 20),
                (1, "b", 10),
                (1, "b", 20),
                (3, "c", 30),
            ],
        )

    def test_all_same_key(self):
        self.assertEqual(
            practice.sort_merge_join([(2, "x"), (2, "y")], [(2, 1), (2, 2)]),
            [(2, "x", 1), (2, "x", 2), (2, "y", 1), (2, "y", 2)],
        )


class WalRecover(unittest.TestCase):
    def test_empty_log(self):
        self.assertEqual(practice.wal_recover([]), {})

    def test_committed_updates_and_deletes(self):
        log = [
            {"type": "BEGIN", "tx": 1},
            {"type": "UPDATE", "tx": 1, "key": "a", "before": None, "after": 10},
            {"type": "UPDATE", "tx": 1, "key": "b", "before": None, "after": 20},
            {"type": "UPDATE", "tx": 1, "key": "a", "before": 10, "after": None},
            {"type": "COMMIT", "tx": 1},
        ]
        self.assertEqual(practice.wal_recover(log), {"b": 20})

    def test_undo_uncommitted_in_reverse_order(self):
        log = [
            {"type": "BEGIN", "tx": 1},
            {"type": "UPDATE", "tx": 1, "key": "x", "before": None, "after": 10},
            {"type": "COMMIT", "tx": 1},
            {"type": "BEGIN", "tx": 2},
            {"type": "UPDATE", "tx": 2, "key": "x", "before": 10, "after": 20},
            {"type": "UPDATE", "tx": 2, "key": "x", "before": 20, "after": 30},
            {"type": "UPDATE", "tx": 2, "key": "new", "before": None, "after": 99},
        ]
        self.assertEqual(practice.wal_recover(log), {"x": 10})

    def test_aborted_tx_reverts_and_restores_deleted_key(self):
        log = [
            {"type": "BEGIN", "tx": 1},
            {"type": "UPDATE", "tx": 1, "key": "k", "before": None, "after": "v1"},
            {"type": "COMMIT", "tx": 1},
            {"type": "BEGIN", "tx": 2},
            {"type": "UPDATE", "tx": 2, "key": "k", "before": "v1", "after": None},
            {"type": "ABORT", "tx": 2},
        ]
        self.assertEqual(practice.wal_recover(log), {"k": "v1"})

    def test_interleaved_committed_and_uncommitted_tx(self):
        log = [
            {"type": "BEGIN", "tx": 1},
            {"type": "BEGIN", "tx": 2},
            {"type": "UPDATE", "tx": 1, "key": "a", "before": None, "after": 1},
            {"type": "UPDATE", "tx": 2, "key": "b", "before": None, "after": 2},
            {"type": "COMMIT", "tx": 1},
            {"type": "UPDATE", "tx": 2, "key": "c", "before": None, "after": 3},
        ]
        self.assertEqual(practice.wal_recover(log), {"a": 1})


if __name__ == "__main__":
    unittest.main()
