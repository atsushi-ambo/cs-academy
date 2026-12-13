import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ProbeAction(unittest.TestCase):
    def test_below_threshold(self):
        self.assertEqual(practice.probe_action("liveness", 2, 3), "healthy")
        self.assertEqual(practice.probe_action("readiness", 0, 1), "healthy")

    def test_readiness_vs_liveness(self):
        self.assertEqual(practice.probe_action("readiness", 3, 3), "remove_from_service")
        self.assertEqual(practice.probe_action("liveness", 3, 3), "restart_container")
        self.assertEqual(practice.probe_action("startup", 5, 5), "restart_container")


class CanSchedulePod(unittest.TestCase):
    def test_fits(self):
        node = {"cpu_m": 1000, "mem_mi": 1024}
        pod = {"cpu_m": 500, "mem_mi": 1024}
        self.assertIs(practice.can_schedule_pod(node, pod), True)
        self.assertEqual(node, {"cpu_m": 1000, "mem_mi": 1024})

    def test_insufficient_cpu_or_memory(self):
        self.assertIs(practice.can_schedule_pod({"cpu_m": 200, "mem_mi": 1024}, {"cpu_m": 500, "mem_mi": 512}), False)
        self.assertIs(practice.can_schedule_pod({"cpu_m": 1000, "mem_mi": 256}, {"cpu_m": 500, "mem_mi": 512}), False)


class ClassifyContainerStatus(unittest.TestCase):
    def test_running_and_completed(self):
        self.assertEqual(practice.classify_container_status(None, 0, False), "running")
        self.assertEqual(practice.classify_container_status(0, 0, False), "completed")

    def test_oom_killed(self):
        self.assertEqual(practice.classify_container_status(137, 4, False), "oom_killed")
        self.assertEqual(practice.classify_container_status(1, 1, True), "oom_killed")

    def test_crash_loop_and_error(self):
        self.assertEqual(practice.classify_container_status(1, 3, False), "crash_loop")
        self.assertEqual(practice.classify_container_status(1, 2, False), "error")
