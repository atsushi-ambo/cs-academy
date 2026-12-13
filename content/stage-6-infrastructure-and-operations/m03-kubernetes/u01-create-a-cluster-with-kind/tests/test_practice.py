import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ResolveContext(unittest.TestCase):
    def setUp(self):
        self.cfg = {
            "current-context": "kind-lab",
            "contexts": {
                "kind-lab": {"cluster": "kind-lab", "user": "kind-lab"},
                "staging": {"cluster": "eks-stg", "user": "dev", "namespace": "notes"},
            },
            "clusters": {
                "kind-lab": {"server": "https://127.0.0.1:6443"},
                "eks-stg": {"server": "https://stg.k8s.example"},
            },
        }

    def test_defaults_to_current_context_and_default_namespace(self):
        self.assertEqual(
            practice.resolve_context(self.cfg),
            {
                "context": "kind-lab",
                "cluster": "kind-lab",
                "server": "https://127.0.0.1:6443",
                "user": "kind-lab",
                "namespace": "default",
            },
        )

    def test_explicit_context_with_namespace(self):
        self.assertEqual(
            practice.resolve_context(self.cfg, "staging")["namespace"],
            "notes",
        )

    def test_missing_context_raises(self):
        with self.assertRaises(KeyError):
            practice.resolve_context(self.cfg, "unknown")


class SummarizeNodes(unittest.TestCase):
    def test_counts(self):
        nodes = [
            {"name": "cp-1", "role": "control-plane", "ready": True},
            {"name": "w-1", "role": "worker", "ready": True},
            {"name": "w-2", "role": "worker", "ready": False},
        ]
        self.assertEqual(
            practice.summarize_nodes(nodes),
            {"total": 3, "ready": 2, "control_plane": 1, "worker": 2},
        )


class ReconcileCount(unittest.TestCase):
    def test_actions(self):
        self.assertEqual(practice.reconcile_count(3, 1), ("scale_up", 2))
        self.assertEqual(practice.reconcile_count(1, 4), ("scale_down", 3))
        self.assertEqual(practice.reconcile_count(2, 2), ("noop", 0))

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            practice.reconcile_count(-1, 0)
