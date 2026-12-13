from dataclasses import FrozenInstanceError
import importlib.util
import os
import pathlib
import unittest

UNIT_DIR = pathlib.Path(__file__).resolve().parent.parent
TARGET = os.environ.get("CS_ACADEMY_TARGET", "exercises")
if TARGET not in {"exercises", "solutions"}:
    raise SystemExit("CS_ACADEMY_TARGET must be 'exercises' or 'solutions'")

_spec = importlib.util.spec_from_file_location(
    "practice", UNIT_DIR / TARGET / "practice.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


class ServiceStatusTest(unittest.TestCase):
    def test_members_and_values(self):
        self.assertEqual(m.ServiceStatus.UP.value, "up")
        self.assertEqual(m.ServiceStatus.DEGRADED.value, "degraded")
        self.assertEqual(m.ServiceStatus.DOWN.value, "down")
        self.assertIs(m.ServiceStatus("up"), m.ServiceStatus.UP)

    def test_is_healthy(self):
        self.assertTrue(m.ServiceStatus.UP.is_healthy())
        self.assertFalse(m.ServiceStatus.DEGRADED.is_healthy())
        self.assertFalse(m.ServiceStatus.DOWN.is_healthy())


class ServerNodeTest(unittest.TestCase):
    def test_defaults_and_endpoint(self):
        node = m.ServerNode("web01")
        self.assertEqual(node.port, 443)
        self.assertEqual(node.tags, [])
        self.assertEqual(node.endpoint(), "web01:443")

    def test_independent_tags(self):
        a = m.ServerNode("web01")
        b = m.ServerNode("web02", port=8080)
        a.tags.append("prod")
        self.assertEqual(a.tags, ["prod"])
        self.assertEqual(b.tags, [])
        self.assertEqual(b.endpoint(), "web02:8080")


class HealthCheckTest(unittest.TestCase):
    def test_ok_range(self):
        self.assertTrue(m.HealthCheck("api01", 200).ok())
        self.assertTrue(m.HealthCheck("api01", 204).ok())
        self.assertFalse(m.HealthCheck("api01", 301).ok())
        self.assertFalse(m.HealthCheck("api01", 503).ok())

    def test_frozen_and_hashable(self):
        check = m.HealthCheck("api01", 200)
        with self.assertRaises(FrozenInstanceError):
            check.status_code = 500
        self.assertEqual(len({check, m.HealthCheck("api01", 200)}), 1)


if __name__ == "__main__":
    unittest.main()
