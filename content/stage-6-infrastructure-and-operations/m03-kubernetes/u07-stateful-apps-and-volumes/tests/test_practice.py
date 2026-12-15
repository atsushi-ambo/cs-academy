import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SelectPvForPvc(unittest.TestCase):
    def test_picks_smallest_matching_pv(self):
        pvs = [
            {"name": "pv-big", "status": "Available", "storage_class": "ssd", "access_modes": ["ReadWriteOnce"], "capacity_gi": 50},
            {"name": "pv-bound", "status": "Bound", "storage_class": "ssd", "access_modes": ["ReadWriteOnce"], "capacity_gi": 10},
            {"name": "pv-b", "status": "Available", "storage_class": "ssd", "access_modes": ["ReadWriteOnce"], "capacity_gi": 20},
            {"name": "pv-a", "status": "Available", "storage_class": "ssd", "access_modes": ["ReadWriteOnce"], "capacity_gi": 20},
        ]
        pvc = {"storage_class": "ssd", "access_mode": "ReadWriteOnce", "request_gi": 15}
        self.assertEqual(practice.select_pv_for_pvc(pvs, pvc), "pv-a")

    def test_returns_none_when_no_match(self):
        pvs = [
            {"name": "pv-1", "status": "Available", "storage_class": "hdd", "access_modes": ["ReadWriteOnce"], "capacity_gi": 100},
        ]
        pvc = {"storage_class": "ssd", "access_mode": "ReadWriteOnce", "request_gi": 10}
        self.assertIsNone(practice.select_pv_for_pvc(pvs, pvc))


class StatefulPodDns(unittest.TestCase):
    def test_formats_fqdn(self):
        self.assertEqual(
            practice.stateful_pod_dns("db", 0, "db-hs", "prod"),
            "db-0.db-hs.prod.svc.cluster.local",
        )
        self.assertEqual(
            practice.stateful_pod_dns("cache", 2, "redis", "default"),
            "cache-2.redis.default.svc.cluster.local",
        )


class ReclaimOutcome(unittest.TestCase):
    def test_outcomes(self):
        self.assertEqual(practice.reclaim_outcome("Retain", False), "Bound")
        self.assertEqual(practice.reclaim_outcome("Retain", True), "Released")
        self.assertEqual(practice.reclaim_outcome("Delete", True), "Deleted")
        self.assertEqual(practice.reclaim_outcome("Recycle", True), "Available")
