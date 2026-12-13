import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MaxPodsDuringRollout(unittest.TestCase):
    def test_percent_rounds_up(self):
        self.assertEqual(practice.max_pods_during_rollout(4, "25%"), 5)
        self.assertEqual(practice.max_pods_during_rollout(5, "25%"), 7)

    def test_integer_surge(self):
        self.assertEqual(practice.max_pods_during_rollout(3, 1), 4)
        self.assertEqual(practice.max_pods_during_rollout(3, 0), 3)


class MinAvailablePods(unittest.TestCase):
    def test_percent_rounds_down(self):
        self.assertEqual(practice.min_available_pods(4, "25%"), 3)
        self.assertEqual(practice.min_available_pods(5, "25%"), 4)

    def test_integer_and_clamp(self):
        self.assertEqual(practice.min_available_pods(3, 1), 2)
        self.assertEqual(practice.min_available_pods(2, 5), 0)


class NextRolloutAction(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(practice.next_rollout_action(4, 0, 4, 4, "25%", "25%"), "complete")

    def test_scale_up_new(self):
        self.assertEqual(practice.next_rollout_action(4, 4, 0, 0, "25%", "25%"), "scale_up_new")

    def test_scale_down_old(self):
        self.assertEqual(practice.next_rollout_action(4, 4, 1, 0, "25%", "25%"), "scale_down_old")

    def test_wait_when_new_not_ready(self):
        self.assertEqual(practice.next_rollout_action(4, 3, 2, 0, "25%", "25%"), "wait")
