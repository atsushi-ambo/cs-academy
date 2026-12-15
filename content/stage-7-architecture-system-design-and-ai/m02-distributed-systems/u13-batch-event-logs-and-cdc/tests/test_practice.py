import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MapReduceWordCount(unittest.TestCase):
    def test_counts_lowercased_words_across_chunks(self):
        self.assertEqual(
            practice.map_reduce_word_count(["Log data", "log replay", "DATA"]),
            {"log": 2, "data": 2, "replay": 1},
        )

    def test_empty_and_whitespace_chunks(self):
        self.assertEqual(practice.map_reduce_word_count([]), {})
        self.assertEqual(practice.map_reduce_word_count(["   "]), {})


class AppendPartitionedLog(unittest.TestCase):
    def test_routes_deterministically_and_increments_offset(self):
        parts = [[], [], []]
        pid1, off1, parts1 = practice.append_partitioned_log(parts, "user:1", "a")
        pid2, off2, parts2 = practice.append_partitioned_log(parts1, "user:1", "b")
        self.assertEqual(pid1, pid2)
        self.assertEqual(off1, 0)
        self.assertEqual(off2, 1)
        self.assertEqual(parts, [[], [], []])
        self.assertEqual(parts2[pid1], [(0, "user:1", "a"), (1, "user:1", "b")])


class ApplyCdcEvents(unittest.TestCase):
    def test_applies_create_update_delete_without_mutating_state(self):
        orig = {"u1": "v1"}
        events = [
            {"op": "u", "key": "u1", "after": "v2"},
            {"op": "c", "key": "u2", "after": "new"},
            {"op": "d", "key": "u1", "after": None},
            {"op": "d", "key": "missing", "after": None},
        ]
        result = practice.apply_cdc_events(orig, events)
        self.assertEqual(result, {"u2": "new"})
        self.assertEqual(orig, {"u1": "v1"})
