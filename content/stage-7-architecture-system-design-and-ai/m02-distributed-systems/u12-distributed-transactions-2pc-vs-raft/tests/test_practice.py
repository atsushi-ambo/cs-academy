import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class TwoPcDecide(unittest.TestCase):
    def test_unanimous_yes_commits(self):
        self.assertEqual(practice.two_pc_decide({"p1": "YES", "p2": "YES"}), "COMMIT")

    def test_any_no_timeout_or_empty_aborts(self):
        self.assertEqual(practice.two_pc_decide({"p1": "YES", "p2": "NO"}), "ABORT")
        self.assertEqual(practice.two_pc_decide({"p1": "YES", "p2": "TIMEOUT"}), "ABORT")
        self.assertEqual(practice.two_pc_decide({}), "ABORT")


class RaftHandleVoteRequest(unittest.TestCase):
    def test_rejects_stale_term(self):
        self.assertEqual(
            practice.raft_handle_vote_request(5, "a", 4, 10, 4, "b", 4, 12),
            (False, 5, "a"),
        )

    def test_higher_term_resets_vote_and_checks_log_freshness(self):
        self.assertEqual(
            practice.raft_handle_vote_request(5, "a", 4, 10, 6, "b", 5, 2),
            (True, 6, "b"),
        )
        self.assertEqual(
            practice.raft_handle_vote_request(5, "a", 4, 10, 6, "b", 3, 99),
            (False, 6, None),
        )

    def test_same_term_allows_idempotent_revote_only(self):
        self.assertEqual(
            practice.raft_handle_vote_request(5, "a", 4, 10, 5, "a", 4, 10),
            (True, 5, "a"),
        )
        self.assertEqual(
            practice.raft_handle_vote_request(5, "a", 4, 10, 5, "b", 4, 12),
            (False, 5, "a"),
        )


class RaftCommitIndex(unittest.TestCase):
    def test_commits_highest_current_term_quorum_entry(self):
        self.assertEqual(
            practice.raft_commit_index([4, 3, 3, 1, 4], 1, [0, 1, 2, 3, 3], 3),
            3,
        )

    def test_refuses_to_commit_previous_term_entry_directly(self):
        self.assertEqual(
            practice.raft_commit_index([3, 3, 3], 1, [0, 1, 2, 2], 3),
            1,
        )
