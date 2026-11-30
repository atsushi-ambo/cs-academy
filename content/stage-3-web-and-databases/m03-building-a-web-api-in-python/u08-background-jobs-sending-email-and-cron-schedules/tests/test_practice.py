import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EnqueueOnce(unittest.TestCase):
    def test_new_and_repeat(self):
        queue, seen = [("day", "dev@example.invalid")], {"day", "old"}
        address = "ops@example.invalid"
        self.assertFalse(practice.enqueue_once(queue, seen, "old", address))
        self.assertEqual(queue, [("day", "dev@example.invalid")])
        self.assertEqual(seen, {"day", "old"})
        self.assertTrue(practice.enqueue_once(queue, seen, "night", address))
        self.assertTrue(practice.enqueue_once(queue, seen, "weekly", address))
        self.assertFalse(practice.enqueue_once(queue, seen, "night", "new@example.invalid"))
        self.assertEqual(queue, [("day", "dev@example.invalid"), ("night", address), ("weekly", address)])
        self.assertEqual(seen, {"day", "old", "night", "weekly"})


class CronMatches(unittest.TestCase):
    def test_schedule_branches(self):
        for schedule, hour, minute, expected in [
            ("*/15 9 * * *", 9, 0, True), ("*/15 9 * * *", 9, 45, True),
            ("*/15 9 * * *", 9, 1, False), ("*/15 9 * * *", 10, 45, False),
            ("0  * * * *", 7, 30, False), ("00	* * * *", 7, 0, True),
            ("* 23 * * *", 23, 59, True), ("* 23 * * *", 0, 59, False),
            ("* * * * *", 0, 59, True), ("*/7 * * * *", 1, 56, True),
            ("*/7 * * * *", 2, 3, False), ("59 0 * * *", 0, 59, True),
            ("*/1 * * * *", 3, 17, True), ("*/59 * * * *", 5, 59, True), ("*/59 * * * *", 5, 58, False),
        ]:
            self.assertIs(practice.cron_matches(schedule, hour, minute), expected)


class WorkOnce(unittest.TestCase):
    def test_worker_attempts(self):
        calls = []
        answers = [False, True, True]

        def send(job):
            calls.append(job)
            return answers.pop(0)

        queue = ["daily", "weekly"]
        self.assertEqual(practice.work_once([], send), "idle")
        self.assertEqual(calls, [])
        self.assertEqual(practice.work_once(queue, send), "retry")
        self.assertEqual(queue, ["daily", "weekly"])
        self.assertEqual(practice.work_once(queue, send), "accepted")
        self.assertEqual(queue, ["weekly"])
        self.assertEqual(practice.work_once(queue, send), "accepted")
        self.assertEqual(queue, [])
        self.assertEqual(calls, ["daily", "daily", "weekly"])


if __name__ == "__main__":
    unittest.main()
