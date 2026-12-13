import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AuditContainerSpec(unittest.TestCase):
    def test_compliant_container(self):
        spec = {
            "image": "ghcr.io/team/triage-api:sha-9f2c1a",
            "readinessProbe": {"httpGet": {"path": "/readyz", "port": 8080}},
            "livenessProbe": {"httpGet": {"path": "/healthz", "port": 8080}},
            "resources": {
                "requests": {"cpu": "250m", "memory": "256Mi"},
                "limits": {"cpu": "500m", "memory": "512Mi"},
            },
            "securityContext": {"runAsNonRoot": True},
        }
        self.assertEqual(practice.audit_container_spec(spec), [])

    def test_reports_all_violations_sorted(self):
        spec = {
            "image": "ghcr.io/team/triage-api:latest",
            "resources": {"requests": {"cpu": "250m"}},
            "securityContext": {"runAsNonRoot": False},
        }
        self.assertEqual(
            practice.audit_container_spec(spec),
            [
                "missing_liveness",
                "missing_readiness",
                "missing_resources",
                "mutable_tag",
                "root_user",
            ],
        )


class EvaluateRollout(unittest.TestCase):
    def test_complete_progressing_and_degraded(self):
        self.assertEqual(practice.evaluate_rollout(3, 3, 3, 0, 1), "complete")
        self.assertEqual(practice.evaluate_rollout(3, 2, 2, 1, 1), "progressing")
        self.assertEqual(practice.evaluate_rollout(3, 3, 2, 0, 1), "progressing")
        self.assertEqual(practice.evaluate_rollout(3, 1, 1, 2, 1), "degraded")


class PlanCiStages(unittest.TestCase):
    def test_docs_only(self):
        self.assertEqual(practice.plan_ci_stages(["README.md", "docs/adr.md"]), ["lint"])

    def test_python_and_k8s_changes(self):
        self.assertEqual(
            practice.plan_ci_stages(["app/server.py", "k8s/deployment.yaml"]),
            ["lint", "unit_tests", "docker_build", "manifest_check", "deploy_staging"],
        )

    def test_dockerfile_only(self):
        self.assertEqual(
            practice.plan_ci_stages(["Dockerfile"]),
            ["lint", "docker_build", "deploy_staging"],
        )
