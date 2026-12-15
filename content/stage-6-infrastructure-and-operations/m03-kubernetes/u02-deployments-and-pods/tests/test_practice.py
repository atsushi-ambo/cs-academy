import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SelectPods(unittest.TestCase):
    def test_selects_and_sorts(self):
        pods = [
            {"name": "api-b", "labels": {"app": "api", "env": "prod"}},
            {"name": "api-a", "labels": {"app": "api", "env": "prod", "v": "2"}},
            {"name": "api-c", "labels": {"app": "api", "env": "dev"}},
        ]
        self.assertEqual(practice.select_pods(pods, {"app": "api", "env": "prod"}), ["api-a", "api-b"])


class DeploymentStatus(unittest.TestCase):
    def test_partial_availability(self):
        pods = [
            {"name": "p1", "labels": {"app": "web"}, "phase": "Running"},
            {"name": "p2", "labels": {"app": "web"}, "phase": "Pending"},
            {"name": "db1", "labels": {"app": "db"}, "phase": "Running"},
        ]
        self.assertEqual(
            practice.deployment_status(2, pods, {"app": "web"}),
            {"desired": 2, "ready": 1, "missing": 1, "available": False},
        )

    def test_fully_available(self):
        pods = [
            {"name": "p1", "labels": {"app": "web"}, "phase": "Running"},
            {"name": "p2", "labels": {"app": "web"}, "phase": "Running"},
        ]
        self.assertEqual(
            practice.deployment_status(2, pods, {"app": "web"}),
            {"desired": 2, "ready": 2, "missing": 0, "available": True},
        )


class ValidateDeploymentManifest(unittest.TestCase):
    def test_valid_manifest(self):
        manifest = {
            "kind": "Deployment",
            "spec": {
                "replicas": 2,
                "selector": {"app": "notes"},
                "template": {
                    "labels": {"app": "notes", "tier": "api"},
                    "containers": [{"name": "api", "image": "notes:1.0"}],
                },
            },
        }
        self.assertEqual(practice.validate_deployment_manifest(manifest), [])

    def test_invalid_manifest_reports_all_errors(self):
        manifest = {
            "kind": "Pod",
            "spec": {
                "replicas": -1,
                "selector": {"app": "notes"},
                "template": {"labels": {"app": "other"}, "containers": []},
            },
        }
        self.assertEqual(
            practice.validate_deployment_manifest(manifest),
            ["wrong_kind", "invalid_replicas", "selector_mismatch", "no_containers"],
        )
