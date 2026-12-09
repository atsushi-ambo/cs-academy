import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class QuorumRead(unittest.TestCase):
    def test_picks_highest_version(self):
        responses = [(2, "old"), (5, "new"), (4, "mid")]
        self.assertEqual(practice.quorum_read(responses), "new")

    def test_tie_keeps_first_encountered(self):
        responses = [(3, "first"), (3, "second"), (1, "stale")]
        self.assertEqual(practice.quorum_read(responses), "first")

    def test_empty_raises_value_error(self):
        with self.assertRaisesRegex(ValueError, "^no responses$"):
            practice.quorum_read([])


class LamportReceive(unittest.TestCase):
    def test_advances_past_higher_received_or_local(self):
        self.assertEqual(practice.lamport_receive(3, 7), 8)
        self.assertEqual(practice.lamport_receive(9, 4), 10)
        self.assertEqual(practice.lamport_receive(5, 5), 6)
        self.assertEqual(practice.lamport_receive(0, 0), 1)


class ElectionWinner(unittest.TestCase):
    def test_strict_majority_wins(self):
        self.assertEqual(practice.election_winner(["a", "b", "a"], 3), "a")
        self.assertEqual(practice.election_winner(["x", "x", "x", "y"], 5), "x")

    def test_half_or_split_vote_returns_none(self):
        self.assertIsNone(practice.election_winner(["a", "a", "b", "b"], 4))
        self.assertIsNone(practice.election_winner(["a", "a", "b", "b", "c"], 5))
        self.assertIsNone(practice.election_winner([], 3))

    def test_does_not_mutate_votes(self):
        votes = ["a", "a", "b"]
        self.assertEqual(practice.election_winner(votes, 3), "a")
        self.assertEqual(votes, ["a", "a", "b"])
