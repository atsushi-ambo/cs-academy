import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RunMapreduce(unittest.TestCase):
    def test_word_count_sorted_output(self):
        docs = ["raft log quorum", "mapreduce shuffle raft", "quorum raft"]
        result = practice.run_mapreduce(
            docs,
            lambda d: [(w, 1) for w in d.split()],
            lambda k, vals: sum(vals),
            3,
        )
        self.assertEqual(
            list(result.items()),
            [("log", 1), ("mapreduce", 1), ("quorum", 2), ("raft", 3), ("shuffle", 1)],
        )

    def test_empty_docs_and_reducer_count_invariance(self):
        self.assertEqual(practice.run_mapreduce([], lambda d: [], lambda k, v: v, 2), {})
        docs = ["a b a", "c a b"]
        r1 = practice.run_mapreduce(docs, lambda d: [(w, 1) for w in d.split()], lambda k, v: sum(v), 1)
        r4 = practice.run_mapreduce(docs, lambda d: [(w, 1) for w in d.split()], lambda k, v: sum(v), 4)
        self.assertEqual(r1, r4)

    def test_invalid_num_reducers(self):
        with self.assertRaises(ValueError):
            practice.run_mapreduce(["a"], lambda d: [(d, 1)], lambda k, v: sum(v), 0)


class RaftHandleRequestVote(unittest.TestCase):
    def test_stale_term_rejected_without_mutation(self):
        state = {"term": 3, "voted_for": "A", "last_log_term": 2, "last_log_index": 5}
        req = {"term": 2, "candidate_id": "B", "last_log_term": 5, "last_log_index": 99}
        ns, ok = practice.raft_handle_request_vote(state, req)
        self.assertFalse(ok)
        self.assertEqual(ns, state)
        self.assertIsNot(ns, state)

    def test_higher_term_with_stale_log_updates_term_but_denies(self):
        state = {"term": 2, "voted_for": "A", "last_log_term": 2, "last_log_index": 5}
        req = {"term": 4, "candidate_id": "C", "last_log_term": 1, "last_log_index": 9}
        ns, ok = practice.raft_handle_request_vote(state, req)
        self.assertFalse(ok)
        self.assertEqual(ns["term"], 4)
        self.assertIsNone(ns["voted_for"])
        self.assertEqual(state["term"], 2)
        self.assertEqual(state["voted_for"], "A")

    def test_term_beats_index_and_idempotent_retry(self):
        state = {"term": 2, "voted_for": "A", "last_log_term": 2, "last_log_index": 10}
        req_win = {"term": 3, "candidate_id": "B", "last_log_term": 3, "last_log_index": 1}
        ns, ok = practice.raft_handle_request_vote(state, req_win)
        self.assertTrue(ok)
        self.assertEqual(ns["voted_for"], "B")
        ns2, ok2 = practice.raft_handle_request_vote(ns, req_win)
        self.assertTrue(ok2)
        self.assertEqual(ns2["voted_for"], "B")

    def test_already_voted_other_candidate_denied(self):
        state = {"term": 3, "voted_for": "B", "last_log_term": 3, "last_log_index": 1}
        req = {"term": 3, "candidate_id": "C", "last_log_term": 3, "last_log_index": 5}
        ns, ok = practice.raft_handle_request_vote(state, req)
        self.assertFalse(ok)
        self.assertEqual(ns["voted_for"], "B")


class RaftCommitIndex(unittest.TestCase):
    def test_figure_8_blocks_old_term_majority(self):
        self.assertEqual(practice.raft_commit_index([3, 3, 2, 0, 0], 0, [1, 1, 2, 3], 3), 0)

    def test_current_term_majority_commits_indirectly(self):
        self.assertEqual(practice.raft_commit_index([3, 3, 3, 0, 0], -1, [1, 1, 2, 3], 3), 3)

    def test_even_cluster_strict_majority(self):
        self.assertEqual(practice.raft_commit_index([2, 2, 0, 0], 0, [1, 2, 2], 2), 0)
        self.assertEqual(practice.raft_commit_index([2, 2, 2, 0], 0, [1, 2, 2], 2), 2)

    def test_empty_match_indices_and_no_advance(self):
        self.assertEqual(practice.raft_commit_index([], 1, [1, 2], 2), 1)
        self.assertEqual(practice.raft_commit_index([-1, -1, -1], -1, [1], 1), -1)


if __name__ == "__main__":
    unittest.main()
