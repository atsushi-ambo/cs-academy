import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class StartupOrder(unittest.TestCase):
    def test_valid_order_with_tie_break(self):
        deps = {
            "api": ["db", "cache"],
            "worker": ["db"],
            "db": [],
            "cache": [],
        }
        self.assertEqual(practice.startup_order(deps), ["cache", "db", "api", "worker"])

    def test_cycle_raises(self):
        deps = {"a": ["b"], "b": ["a"]}
        with self.assertRaises(ValueError):
            practice.startup_order(deps)


class ValidateComposeService(unittest.TestCase):
    def test_catches_localhost_url(self):
        cfg = {"environment": {"DATABASE_URL": "postgresql://u:p@localhost:5432/app"}}
        self.assertEqual(practice.validate_compose_service("api", cfg), ["uses_localhost_db"])

    def test_catches_db_issues(self):
        cfg = {"image": "postgres:16-alpine"}
        self.assertEqual(
            practice.validate_compose_service("db", cfg),
            ["missing_healthcheck_for_db", "unpersisted_db_data"],
        )

    def test_clean_db_config(self):
        cfg = {
            "image": "postgres:16-alpine",
            "healthcheck": {"test": ["CMD", "pg_isready"]},
            "volumes": ["pgdata:/var/lib/postgresql/data"],
        }
        self.assertEqual(practice.validate_compose_service("db", cfg), [])


class ParsePortMappings(unittest.TestCase):
    def test_two_and_three_part_mappings(self):
        self.assertEqual(
            practice.parse_port_mappings(["8000:8000", "127.0.0.1:5432:5432"]),
            [
                {"host_ip": "0.0.0.0", "host_port": 8000, "container_port": 8000},
                {"host_ip": "127.0.0.1", "host_port": 5432, "container_port": 5432},
            ],
        )

    def test_invalid_mapping_raises(self):
        with self.assertRaises(ValueError):
            practice.parse_port_mappings(["8000"])
