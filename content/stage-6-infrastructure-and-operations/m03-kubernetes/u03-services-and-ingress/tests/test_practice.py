import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BuildEndpoints(unittest.TestCase):
    def test_only_ready_matching_pods(self):
        pods = [
            {"ip": "10.0.0.2", "labels": {"app": "api"}, "ready": True},
            {"ip": "10.0.0.1", "labels": {"app": "api"}, "ready": True},
            {"ip": "10.0.0.3", "labels": {"app": "api"}, "ready": False},
            {"ip": "10.0.0.4", "labels": {"app": "db"}, "ready": True},
        ]
        self.assertEqual(
            practice.build_endpoints(pods, {"app": "api"}, 8000),
            ["10.0.0.1:8000", "10.0.0.2:8000"],
        )


class RouteIngress(unittest.TestCase):
    def setUp(self):
        self.rules = [
            {"host": "app.example", "path_prefix": "/", "service": "web", "port": 80},
            {"host": "app.example", "path_prefix": "/api", "service": "api", "port": 8000},
            {"host": "admin.example", "path_prefix": "/", "service": "admin", "port": 9000},
        ]

    def test_longest_prefix_and_boundary(self):
        self.assertEqual(practice.route_ingress(self.rules, "app.example", "/api/notes"), ("api", 8000))
        self.assertEqual(practice.route_ingress(self.rules, "app.example", "/api"), ("api", 8000))
        self.assertEqual(practice.route_ingress(self.rules, "app.example", "/apiv2"), ("web", 80))

    def test_unknown_host_returns_none(self):
        self.assertIsNone(practice.route_ingress(self.rules, "other.example", "/"))


class ServiceDnsName(unittest.TestCase):
    def test_valid_fqdn(self):
        self.assertEqual(
            practice.service_dns_name("notes-api", "prod"),
            "notes-api.prod.svc.cluster.local",
        )
        self.assertEqual(
            practice.service_dns_name("db"),
            "db.default.svc.cluster.local",
        )

    def test_invalid_labels_raise(self):
        for bad in ("", "BadCase", "-leading", "trailing-", "has_underscore"):
            with self.assertRaises(ValueError):
                practice.service_dns_name(bad)
