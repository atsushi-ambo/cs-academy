import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ReconcileReplicas(unittest.TestCase):
    def test_negative_desired_raises(self):
        with self.assertRaises(ValueError):
            practice.reconcile_replicas(-1, [])

    def test_scale_up_ignores_failed_and_terminating(self):
        pods = [
            {"name": "web-1", "status": "Running"},
            {"name": "web-2", "status": "Pending"},
            {"name": "web-3", "status": "Failed"},
            {"name": "web-4", "status": "Terminating"},
        ]
        self.assertEqual(
            practice.reconcile_replicas(4, pods),
            {"create": 2, "delete": []},
        )

    def test_exact_match_and_empty(self):
        self.assertEqual(
            practice.reconcile_replicas(0, []),
            {"create": 0, "delete": []},
        )
        pods = [
            {"name": "web-1", "status": "Running"},
            {"name": "web-2", "status": "Failed"},
        ]
        self.assertEqual(
            practice.reconcile_replicas(1, pods),
            {"create": 0, "delete": []},
        )

    def test_scale_down_prefers_pending_then_largest_name(self):
        pods = [
            {"name": "api-a", "status": "Running"},
            {"name": "api-c", "status": "Running"},
            {"name": "api-b", "status": "Pending"},
            {"name": "api-d", "status": "Pending"},
            {"name": "api-z", "status": "Failed"},
            {"name": "api-y", "status": "Terminating"},
        ]
        self.assertEqual(
            practice.reconcile_replicas(1, pods),
            {"create": 0, "delete": ["api-d", "api-b", "api-c"]},
        )

    def test_scale_down_to_zero_does_not_mutate_input(self):
        pods = [
            {"name": "a", "status": "Running"},
            {"name": "b", "status": "Pending"},
        ]
        snapshot = [dict(p) for p in pods]
        self.assertEqual(
            practice.reconcile_replicas(0, pods),
            {"create": 0, "delete": ["b", "a"]},
        )
        self.assertEqual(pods, snapshot)


class SchedulePod(unittest.TestCase):
    def test_filters_not_ready_and_insufficient_capacity(self):
        nodes = [
            {"name": "n1", "ready": False, "free_cpu": 16, "free_mem_gb": 64},
            {"name": "n2", "ready": True, "free_cpu": 1, "free_mem_gb": 32},
            {"name": "n3", "ready": True, "free_cpu": 8, "free_mem_gb": 3},
            {"name": "n4", "ready": True, "free_cpu": 4, "free_mem_gb": 8},
        ]
        self.assertEqual(practice.schedule_pod(nodes, {"cpu": 2, "mem_gb": 4}), "n4")

    def test_picks_largest_cpu_then_mem_headroom(self):
        nodes = [
            {"name": "n1", "ready": True, "free_cpu": 4, "free_mem_gb": 16},
            {"name": "n2", "ready": True, "free_cpu": 6, "free_mem_gb": 8},
            {"name": "n3", "ready": True, "free_cpu": 6, "free_mem_gb": 12},
        ]
        self.assertEqual(practice.schedule_pod(nodes, {"cpu": 2, "mem_gb": 4}), "n3")

    def test_breaks_exact_ties_by_smallest_name(self):
        nodes = [
            {"name": "worker-b", "ready": True, "free_cpu": 6, "free_mem_gb": 16},
            {"name": "worker-a", "ready": True, "free_cpu": 6, "free_mem_gb": 16},
        ]
        self.assertEqual(
            practice.schedule_pod(nodes, {"cpu": 2, "mem_gb": 4}),
            "worker-a",
        )

    def test_exact_fit_and_unschedulable(self):
        nodes = [
            {"name": "tiny", "ready": True, "free_cpu": 2, "free_mem_gb": 4},
        ]
        self.assertEqual(practice.schedule_pod(nodes, {"cpu": 2, "mem_gb": 4}), "tiny")
        self.assertIsNone(practice.schedule_pod(nodes, {"cpu": 2, "mem_gb": 5}))
        self.assertIsNone(practice.schedule_pod([], {"cpu": 1, "mem_gb": 1}))


class DiagnosePodState(unittest.TestCase):
    def test_unscheduled_is_pending(self):
        status = {
            "scheduled": False,
            "waiting_reason": None,
            "oom_killed": False,
            "exit_code": None,
            "ready": False,
        }
        self.assertEqual(practice.diagnose_pod_state(status), "Pending")

    def test_image_pull_failures(self):
        for reason in ("ImagePullBackOff", "ErrImagePull"):
            status = {
                "scheduled": True,
                "waiting_reason": reason,
                "oom_killed": False,
                "exit_code": None,
                "ready": False,
            }
            self.assertEqual(practice.diagnose_pod_state(status), "ImagePullBackOff")

    def test_oom_killed_takes_precedence_over_crash_loop(self):
        status_flag = {
            "scheduled": True,
            "waiting_reason": "CrashLoopBackOff",
            "oom_killed": True,
            "exit_code": 1,
            "ready": False,
        }
        status_code = {
            "scheduled": True,
            "waiting_reason": "CrashLoopBackOff",
            "oom_killed": False,
            "exit_code": 137,
            "ready": False,
        }
        self.assertEqual(practice.diagnose_pod_state(status_flag), "OOMKilled")
        self.assertEqual(practice.diagnose_pod_state(status_code), "OOMKilled")

    def test_crash_loop_backoff(self):
        status_reason = {
            "scheduled": True,
            "waiting_reason": "CrashLoopBackOff",
            "oom_killed": False,
            "exit_code": None,
            "ready": False,
        }
        status_exit = {
            "scheduled": True,
            "waiting_reason": None,
            "oom_killed": False,
            "exit_code": 1,
            "ready": False,
        }
        self.assertEqual(practice.diagnose_pod_state(status_reason), "CrashLoopBackOff")
        self.assertEqual(practice.diagnose_pod_state(status_exit), "CrashLoopBackOff")

    def test_healthy_and_starting(self):
        healthy = {
            "scheduled": True,
            "waiting_reason": None,
            "oom_killed": False,
            "exit_code": 0,
            "ready": True,
        }
        starting = {
            "scheduled": True,
            "waiting_reason": None,
            "oom_killed": False,
            "exit_code": None,
            "ready": False,
        }
        self.assertEqual(practice.diagnose_pod_state(healthy), "Healthy")
        self.assertEqual(practice.diagnose_pod_state(starting), "Pending")


if __name__ == "__main__":
    unittest.main()
