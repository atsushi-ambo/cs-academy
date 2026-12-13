import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DiskAlerts(unittest.TestCase):
    def test_flags_blocks_and_inodes(self):
        mounts = [
            {"mount": "/var", "used_pct": 40, "inode_pct": 95},
            {"mount": "/", "used_pct": 88, "inode_pct": 20},
            {"mount": "/home", "used_pct": 50, "inode_pct": 50},
        ]
        self.assertEqual(practice.disk_alerts(mounts), ["/", "/var"])

    def test_custom_threshold(self):
        mounts = [{"mount": "/data", "used_pct": 75, "inode_pct": 10}]
        self.assertEqual(practice.disk_alerts(mounts, warn_pct=70), ["/data"])
        self.assertEqual(practice.disk_alerts(mounts, warn_pct=80), [])


class MemoryPressure(unittest.TestCase):
    def test_available_field(self):
        self.assertEqual(practice.memory_pressure({"total": 1000, "available": 50}), "critical")
        self.assertEqual(practice.memory_pressure({"total": 1000, "available": 150}), "warning")
        self.assertEqual(practice.memory_pressure({"total": 1000, "available": 300}), "ok")

    def test_reclaimable_fallback(self):
        mem = {"total": 4000, "free": 100, "buffers": 200, "cached": 1700}
        self.assertEqual(practice.memory_pressure(mem), "ok")


class TriageHost(unittest.TestCase):
    def test_multiple_alerts_in_order(self):
        metrics = {
            "mounts": [{"mount": "/", "used_pct": 91, "inode_pct": 10}],
            "memory": {"total": 2000, "available": 120},
            "load_1m": 5.2,
            "cores": 4,
        }
        self.assertEqual(practice.triage_host(metrics), ["disk", "memory", "cpu"])

    def test_healthy_host(self):
        metrics = {
            "mounts": [{"mount": "/", "used_pct": 45, "inode_pct": 12}],
            "memory": {"total": 2000, "available": 1200},
            "load_1m": 1.2,
            "cores": 4,
        }
        self.assertEqual(practice.triage_host(metrics), [])
