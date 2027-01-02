import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class PlanCanaryRollout(unittest.TestCase):
    def test_invalid_batch_sizes(self):
        with self.assertRaises(ValueError):
            practice.plan_canary_rollout(["n1"], [], set())
        with self.assertRaises(ValueError):
            practice.plan_canary_rollout(["n1"], [1, 0], set())
        with self.assertRaises(ValueError):
            practice.plan_canary_rollout(["n1"], [-2], set())

    def test_all_succeed_repeating_last_batch(self):
        hosts = ["g01", "g02", "g03", "g04", "g05", "g06"]
        result = practice.plan_canary_rollout(hosts, [1, 2], [])
        self.assertEqual(
            result,
            {
                "succeeded": hosts,
                "failed": [],
                "skipped": [],
                "halted": False,
            },
        )

    def test_halt_on_canary_failure(self):
        hosts = ["g01", "g02", "g03", "g04", "g05"]
        result = practice.plan_canary_rollout(hosts, [1, 2], ["g01"])
        self.assertEqual(
            result,
            {
                "succeeded": [],
                "failed": ["g01"],
                "skipped": ["g02", "g03", "g04", "g05"],
                "halted": True,
            },
        )

    def test_halt_mid_wave_keeps_wave_results_and_skips_rest(self):
        hosts = ["g01", "g02", "g03", "g04", "g05", "g06"]
        result = practice.plan_canary_rollout(hosts, [1, 2], {"g03"})
        self.assertEqual(
            result,
            {
                "succeeded": ["g01", "g02"],
                "failed": ["g03"],
                "skipped": ["g04", "g05", "g06"],
                "halted": True,
            },
        )

    def test_empty_hosts(self):
        result = practice.plan_canary_rollout([], [1, 4], ["g01"])
        self.assertEqual(
            result,
            {"succeeded": [], "failed": [], "skipped": [], "halted": False},
        )


class CheckIdempotentConvergence(unittest.TestCase):
    def test_already_converged(self):
        current = {"driver": "550.90", "persistence": "enabled", "mig": False}
        desired = {"driver": "550.90", "persistence": "enabled"}
        result = practice.check_idempotent_convergence(current, desired)
        self.assertEqual(result["changed"], False)
        self.assertEqual(result["changes"], [])
        self.assertEqual(result["next_state"], current)
        self.assertIsNot(result["next_state"], current)

    def test_detects_drift_and_missing_keys_sorted(self):
        current = {"driver": "535.129", "dcgm": "running", "extra": "keep"}
        desired = {"persistence": "enabled", "driver": "550.90", "dcgm": "running"}
        snapshot_current = dict(current)
        snapshot_desired = dict(desired)
        result = practice.check_idempotent_convergence(current, desired)
        self.assertEqual(current, snapshot_current)
        self.assertEqual(desired, snapshot_desired)
        self.assertEqual(result["changed"], True)
        self.assertEqual(
            result["changes"],
            [
                {"key": "driver", "from": "535.129", "to": "550.90"},
                {"key": "persistence", "from": None, "to": "enabled"},
            ],
        )
        self.assertEqual(
            result["next_state"],
            {
                "driver": "550.90",
                "dcgm": "running",
                "extra": "keep",
                "persistence": "enabled",
            },
        )

    def test_empty_desired_state(self):
        current = {"kernel": "6.8"}
        result = practice.check_idempotent_convergence(current, {})
        self.assertEqual(result["changed"], False)
        self.assertEqual(result["changes"], [])
        self.assertEqual(result["next_state"], {"kernel": "6.8"})


class GangScheduleJobs(unittest.TestCase):
    def test_priority_and_id_tie_break(self):
        jobs = [
            {"id": "job-b", "priority": 5, "gpus": 4},
            {"id": "job-a", "priority": 5, "gpus": 4},
            {"id": "job-c", "priority": 10, "gpus": 4},
        ]
        result = practice.gang_schedule_jobs(8, jobs)
        self.assertEqual(
            result,
            {
                "scheduled": ["job-c", "job-a"],
                "queued": ["job-b"],
                "free_gpus": 0,
            },
        )

    def test_skip_to_fit_avoids_head_of_line_blocking(self):
        jobs = [
            {"id": "train-xl", "priority": 20, "gpus": 16},
            {"id": "eval-s", "priority": 10, "gpus": 4},
            {"id": "train-m", "priority": 15, "gpus": 8},
            {"id": "debug-xs", "priority": 1, "gpus": 2},
        ]
        result = practice.gang_schedule_jobs(10, jobs)
        self.assertEqual(
            result,
            {
                "scheduled": ["train-m", "debug-xs"],
                "queued": ["train-xl", "eval-s"],
                "free_gpus": 0,
            },
        )

    def test_zero_available_gpus(self):
        jobs = [{"id": "j1", "priority": 1, "gpus": 1}]
        result = practice.gang_schedule_jobs(0, jobs)
        self.assertEqual(
            result,
            {"scheduled": [], "queued": ["j1"], "free_gpus": 0},
        )

    def test_does_not_mutate_input_jobs(self):
        jobs = [
            {"id": "z", "priority": 1, "gpus": 2},
            {"id": "a", "priority": 9, "gpus": 2},
        ]
        original = [dict(job) for job in jobs]
        practice.gang_schedule_jobs(4, jobs)
        self.assertEqual(jobs, original)


if __name__ == "__main__":
    unittest.main()
