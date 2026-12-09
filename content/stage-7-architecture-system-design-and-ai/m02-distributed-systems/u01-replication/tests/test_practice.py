import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ApplyLog(unittest.TestCase):
    def test_applies_only_newer_entries_and_copies_state(self):
        state = {"a": 1}
        log = [(1, "a", 1), (2, "a", 2), (3, "b", 9)]
        new_state, new_offset = practice.apply_log(state, log, 1)
        self.assertEqual(new_state, {"a": 2, "b": 9})
        self.assertEqual(new_offset, 3)
        self.assertEqual(state, {"a": 1})

    def test_no_newer_entries_returns_unchanged_offset(self):
        state = {"x": "ok"}
        new_state, new_offset = practice.apply_log(state, [(1, "x", "old")], 5)
        self.assertEqual(new_state, {"x": "ok"})
        self.assertEqual(new_offset, 5)
        self.assertIsNot(new_state, state)

    def test_empty_log(self):
        new_state, new_offset = practice.apply_log({}, [], 0)
        self.assertEqual(new_state, {})
        self.assertEqual(new_offset, 0)


class MonotonicRead(unittest.TestCase):
    def test_selects_first_qualifying_replica(self):
        replicas = [
            {"offset": 4, "data": {"k": "stale"}},
            {"offset": 8, "data": {"k": "fresh-1"}},
            {"offset": 10, "data": {"k": "fresh-2"}},
        ]
        leader = {"offset": 12, "data": {"k": "leader"}}
        self.assertEqual(practice.monotonic_read("k", 8, replicas, leader), ("fresh-1", 8))

    def test_falls_back_to_leader_when_all_replicas_lag(self):
        replicas = [{"offset": 3, "data": {"k": "v1"}}, {"offset": 5, "data": {"k": "v2"}}]
        leader = {"offset": 9, "data": {"k": "v3"}}
        self.assertEqual(practice.monotonic_read("k", 7, replicas, leader), ("v3", 9))

    def test_missing_key_returns_none(self):
        leader = {"offset": 5, "data": {}}
        self.assertEqual(practice.monotonic_read("missing", 1, [], leader), (None, 5))


class ElectNewLeader(unittest.TestCase):
    def test_picks_highest_offset_healthy_follower(self):
        followers = [
            {"id": "f1", "offset": 10, "healthy": True},
            {"id": "f2", "offset": 25, "healthy": True},
            {"id": "f3", "offset": 99, "healthy": False},
        ]
        self.assertEqual(practice.elect_new_leader(followers), "f2")

    def test_breaks_ties_lexicographically(self):
        followers = [
            {"id": "node-b", "offset": 15, "healthy": True},
            {"id": "node-a", "offset": 15, "healthy": True},
            {"id": "node-c", "offset": 15, "healthy": True},
        ]
        self.assertEqual(practice.elect_new_leader(followers), "node-a")

    def test_no_healthy_followers_returns_none(self):
        self.assertIsNone(practice.elect_new_leader([]))
        self.assertIsNone(practice.elect_new_leader([{"id": "f1", "offset": 5, "healthy": False}]))
