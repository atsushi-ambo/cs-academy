import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class NextIntervalRun(unittest.TestCase):
    def test_normal_and_skipped_ticks(self):
        self.assertEqual(practice.next_interval_run(100, 10, 105), 110)
        self.assertEqual(practice.next_interval_run(100, 10, 110), 120)
        self.assertEqual(practice.next_interval_run(100, 10, 125), 130)

    def test_invalid_inputs(self):
        for args in ((-1, 10, 0), (10, 0, 10), (10, 10, -1), (True, 10, 10)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.next_interval_run(*args)


class AcquireTaskLease(unittest.TestCase):
    def test_pending_active_expired_and_completed(self):
        tasks = {
            "t1": {"status": "pending", "owner": None, "lease_until": 0},
            "t2": {"status": "running", "owner": "w1", "lease_until": 100},
            "t3": {"status": "completed", "owner": "w1", "lease_until": 50},
        }
        self.assertTrue(practice.acquire_task_lease(tasks, "t1", "w2", 80, 30))
        self.assertEqual(tasks["t1"], {"status": "running", "owner": "w2", "lease_until": 110})
        # Active lease blocks w2 at ts=99, but expires at ts=100
        self.assertFalse(practice.acquire_task_lease(tasks, "t2", "w2", 99, 30))
        self.assertTrue(practice.acquire_task_lease(tasks, "t2", "w2", 100, 30))
        self.assertEqual(tasks["t2"]["owner"], "w2")
        self.assertFalse(practice.acquire_task_lease(tasks, "t3", "w2", 200, 30))

    def test_invalid_inputs(self):
        tasks = {"t1": {"status": "pending", "owner": None, "lease_until": 0}}
        for args in ((tasks, "missing", "w1", 0, 10), (tasks, "", "w1", 0, 10), (tasks, "t1", "w1", 0, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.acquire_task_lease(*args)


class ScheduleRetryOrDlq(unittest.TestCase):
    def test_backoff_cap_and_dlq(self):
        task = {"id": "j1"}
        r1 = practice.schedule_retry_or_dlq(task, 1, 4, 5, 15, 1000)
        self.assertEqual(r1, {"status": "pending", "delay_sec": 5, "next_run_ts": 1005})
        r3 = practice.schedule_retry_or_dlq(task, 3, 4, 5, 15, 1000)
        self.assertEqual(r3, {"status": "pending", "delay_sec": 15, "next_run_ts": 1015})
        r4 = practice.schedule_retry_or_dlq(task, 4, 4, 5, 15, 1000)
        self.assertEqual(r4, {"status": "dlq", "delay_sec": None, "next_run_ts": None})
        self.assertEqual(task["status"], "dlq")

    def test_invalid_inputs(self):
        for args in (({}, 0, 3, 5, 10, 0), ({}, 1, 0, 5, 10, 0), ({}, 1, 3, 10, 5, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.schedule_retry_or_dlq(*args)
