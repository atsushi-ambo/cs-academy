import runpy
import unittest
from pathlib import Path

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name):
    setup = PRACTICE.with_name(name + "_setup.py")
    namespace = runpy.run_path(str(setup)) if setup.is_file() else {}
    return runpy.run_path(str(PRACTICE), init_globals=namespace)[name]


class NextPhaseTests(unittest.TestCase):
    def test_earliest_gap(self):
        next_phase = load("next_phase")
        phases = ["design", "build", "test", "release"]
        done = {"design", "release", "support"}
        self.assertEqual(next_phase(phases, done), "build")
        self.assertEqual(phases, ["design", "build", "test", "release"])
        self.assertEqual(done, {"design", "release", "support"})

    def test_all_done_and_empty(self):
        next_phase = load("next_phase")
        self.assertIsNone(next_phase(["build", "test"], {"test", "build"}))
        self.assertIsNone(next_phase([], set()))


class PlanIterationTests(unittest.TestCase):
    def test_order_gap_and_input(self):
        plan = load("plan_iteration")
        backlog = [("a", 2), ("b", 3), ("c", 1)]
        self.assertEqual(plan(backlog, 3), ["a"])
        self.assertEqual(plan(backlog, 5), ["a", "b"])
        self.assertEqual(plan(backlog, 6), ["a", "b", "c"])
        self.assertEqual(backlog, [("a", 2), ("b", 3), ("c", 1)])

    def test_zero_points_and_empty_plan(self):
        plan = load("plan_iteration")
        self.assertEqual(plan([("a", 0), ("b", 1), ("c", 0)], 0), ["a"])
        self.assertEqual(plan([("a", 2), ("b", 1)], 1), [])
        self.assertEqual(plan([], 9), [])


class PromoteTaskTests(unittest.TestCase):
    def test_moves_one_item_without_mutation(self):
        promote = load("promote_task")
        backlog = ["print", "group", "search"]
        self.assertEqual(promote(backlog, "group"), ["group", "print", "search"])
        self.assertEqual(backlog, ["print", "group", "search"])

    def test_already_first_still_returns_a_new_list(self):
        promote = load("promote_task")
        backlog = ["print", "group", "search"]
        result = promote(backlog, "print")
        self.assertEqual(result, ["print", "group", "search"])
        self.assertIsNot(result, backlog)
        self.assertEqual(backlog, ["print", "group", "search"])

    def test_missing_still_returns_a_new_list(self):
        promote = load("promote_task")
        for backlog in ([], ["print", "group"]):
            result = promote(backlog, "closed")
            self.assertEqual(result, backlog)
            self.assertIsNot(result, backlog)


if __name__ == "__main__":
    unittest.main()
