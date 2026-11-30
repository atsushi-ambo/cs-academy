import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DiskState(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(practice.disk_state(None), "missing")

    def test_zero(self):
        self.assertEqual(practice.disk_state(0), "ok")

    def test_below_warning(self):
        self.assertEqual(practice.disk_state(79), "ok")

    def test_first_warning(self):
        self.assertEqual(practice.disk_state(80), "warning")

    def test_last_warning(self):
        self.assertEqual(practice.disk_state(94), "warning")

    def test_first_critical(self):
        self.assertEqual(practice.disk_state(95), "critical")

    def test_full_disk(self):
        self.assertEqual(practice.disk_state(100), "critical")

    def test_outside_range(self):
        self.assertEqual(practice.disk_state(-1), "invalid")
        self.assertEqual(practice.disk_state(101), "invalid")


class StatusGroup(unittest.TestCase):
    def test_outside_range(self):
        self.assertEqual(practice.status_group(99), "invalid")
        self.assertEqual(practice.status_group(600), "invalid")

    def test_informational(self):
        self.assertEqual(practice.status_group(100), "info")
        self.assertEqual(practice.status_group(199), "info")

    def test_successful(self):
        self.assertEqual(practice.status_group(200), "success")
        self.assertEqual(practice.status_group(299), "success")

    def test_redirect(self):
        self.assertEqual(practice.status_group(300), "redirect")
        self.assertEqual(practice.status_group(399), "redirect")

    def test_client_error(self):
        self.assertEqual(practice.status_group(400), "client error")
        self.assertEqual(practice.status_group(499), "client error")

    def test_server_error(self):
        self.assertEqual(practice.status_group(500), "server error")
        self.assertEqual(practice.status_group(599), "server error")


class RetryAction(unittest.TestCase):
    def test_exhausted_special(self):
        self.assertEqual(practice.retry_action(503, 0), "stop")
        self.assertEqual(practice.retry_action(429, 0), "stop")

    def test_exhausted_broad(self):
        self.assertEqual(practice.retry_action(500, 0), "stop")

    def test_rate_limited(self):
        self.assertEqual(practice.retry_action(429, 1), "wait")

    def test_unavailable(self):
        self.assertEqual(practice.retry_action(503, 1), "wait")

    def test_internal_error(self):
        self.assertEqual(practice.retry_action(500, 1), "retry")

    def test_other_server_error(self):
        self.assertEqual(practice.retry_action(599, 1), "retry")

    def test_client_error(self):
        self.assertEqual(practice.retry_action(499, 2), "stop")

    def test_success(self):
        self.assertEqual(practice.retry_action(200, 2), "stop")
