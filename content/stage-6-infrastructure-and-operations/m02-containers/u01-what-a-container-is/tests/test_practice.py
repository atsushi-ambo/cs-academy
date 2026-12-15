import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ResolveOverlay(unittest.TestCase):
    def test_top_layer_wins(self):
        layers = [{"/etc/app": "v1"}, {"/etc/app": "v2"}]
        self.assertEqual(practice.resolve_overlay(layers, "/etc/app"), "v2")

    def test_whiteout_hides_lower_layer(self):
        layers = [{"/tmp/x": "old"}, {"/tmp/x": None}]
        self.assertIsNone(practice.resolve_overlay(layers, "/tmp/x"))

    def test_missing_file(self):
        self.assertIsNone(practice.resolve_overlay([{"/a": "1"}], "/b"))


class CheckCgroupMemory(unittest.TestCase):
    def test_statuses(self):
        self.assertEqual(practice.check_cgroup_memory(100, 0), "unbounded")
        self.assertEqual(practice.check_cgroup_memory(260, 256), "oom_killed")
        self.assertEqual(practice.check_cgroup_memory(240, 256), "near_limit")
        self.assertEqual(practice.check_cgroup_memory(128, 256), "ok")


class ContainerIsolationSummary(unittest.TestCase):
    def test_isolated_with_volume(self):
        spec = {
            "namespaces": ["pid", "net", "mnt"],
            "memory_limit_mb": 512,
            "mounts": [{"target": "/data", "type": "volume"}],
        }
        self.assertEqual(
            practice.container_isolation_summary(spec),
            {
                "pid_isolated": True,
                "net_isolated": True,
                "memory_bounded": True,
                "has_persistent_volume": True,
            },
        )

    def test_host_network_and_unbounded(self):
        spec = {
            "namespaces": ["pid"],
            "memory_limit_mb": 0,
            "mounts": [{"target": "/tmp", "type": "tmpfs"}],
        }
        self.assertEqual(
            practice.container_isolation_summary(spec),
            {
                "pid_isolated": True,
                "net_isolated": False,
                "memory_bounded": False,
                "has_persistent_volume": False,
            },
        )
