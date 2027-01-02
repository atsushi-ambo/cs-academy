import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class DiagnoseGpuPodPending(unittest.TestCase):
    def _base_node(self, **overrides):
        node = {
            "name": "gpu-01",
            "ready": True,
            "allocatable_gpus": 8,
            "allocated_gpus": 2,
            "labels": {"gpu.model": "a100", "zone": "az-a"},
            "taints": [{"key": "nvidia.com/gpu", "value": "present", "effect": "NoSchedule"}],
        }
        node.update(overrides)
        return node

    def _base_pod(self, **overrides):
        pod = {
            "gpu_request": 2,
            "node_selector": {"gpu.model": "a100"},
            "tolerations": [
                {"key": "nvidia.com/gpu", "operator": "Equal", "value": "present", "effect": "NoSchedule"}
            ],
        }
        pod.update(overrides)
        return pod

    def test_no_ready_nodes(self):
        self.assertEqual(practice.diagnose_gpu_pod_pending([], self._base_pod()), "NoReadyNodes")
        not_ready = [self._base_node(ready=False)]
        self.assertEqual(practice.diagnose_gpu_pod_pending(not_ready, self._base_pod()), "NoReadyNodes")

    def test_label_mismatch(self):
        pod = self._base_pod(node_selector={"gpu.model": "h100"})
        self.assertEqual(practice.diagnose_gpu_pod_pending([self._base_node()], pod), "LabelMismatch")

    def test_taint_mismatch_and_cascade_order(self):
        # Even when capacity is insufficient, TaintMismatch must win before InsufficientGPU.
        node = self._base_node(allocatable_gpus=4, allocated_gpus=4)
        pod = self._base_pod(gpu_request=2, tolerations=[])
        self.assertEqual(practice.diagnose_gpu_pod_pending([node], pod), "TaintMismatch")

    def test_tolerations_exists_and_empty_effect(self):
        node = self._base_node()
        pod_exists = self._base_pod(
            tolerations=[{"key": "nvidia.com/gpu", "operator": "Exists", "value": "", "effect": ""}]
        )
        self.assertEqual(practice.diagnose_gpu_pod_pending([node], pod_exists), "Scheduled")

        pod_wildcard = self._base_pod(
            tolerations=[{"key": "", "operator": "Exists", "value": "", "effect": "NoSchedule"}]
        )
        self.assertEqual(practice.diagnose_gpu_pod_pending([node], pod_wildcard), "Scheduled")

    def test_prefer_no_schedule_ignored(self):
        node = self._base_node(
            taints=[{"key": "cost", "value": "high", "effect": "PreferNoSchedule"}]
        )
        pod = self._base_pod(tolerations=[])
        self.assertEqual(practice.diagnose_gpu_pod_pending([node], pod), "Scheduled")

    def test_insufficient_gpu_and_scheduled(self):
        node = self._base_node(allocatable_gpus=8, allocated_gpus=6)
        self.assertEqual(
            practice.diagnose_gpu_pod_pending([node], self._base_pod(gpu_request=3)),
            "InsufficientGPU",
        )
        self.assertEqual(
            practice.diagnose_gpu_pod_pending([node], self._base_pod(gpu_request=2)),
            "Scheduled",
        )

    def test_toleration_wrong_value_or_effect(self):
        node = self._base_node()
        wrong_val = self._base_pod(
            tolerations=[
                {"key": "nvidia.com/gpu", "operator": "Equal", "value": "other", "effect": "NoSchedule"}
            ]
        )
        self.assertEqual(practice.diagnose_gpu_pod_pending([node], wrong_val), "TaintMismatch")
        wrong_eff = self._base_pod(
            tolerations=[
                {"key": "nvidia.com/gpu", "operator": "Exists", "value": "", "effect": "NoExecute"}
            ]
        )
        self.assertEqual(practice.diagnose_gpu_pod_pending([node], wrong_eff), "TaintMismatch")


class PackMigProfiles(unittest.TestCase):
    def test_exact_fit_and_rejection_continues(self):
        result = practice.pack_mig_profiles(7, [("a", 4), ("b", 4), ("c", 3)])
        self.assertEqual(result, {"allocated": ["a", "c"], "rejected": ["b"], "remaining_slices": 0})

    def test_all_valid_slice_sizes(self):
        result = practice.pack_mig_profiles(17, [("s1", 1), ("s2", 2), ("s3", 3), ("s4", 4), ("s7", 7)])
        self.assertEqual(
            result,
            {"allocated": ["s1", "s2", "s3", "s4", "s7"], "rejected": [], "remaining_slices": 0},
        )

    def test_zero_total_slices(self):
        result = practice.pack_mig_profiles(0, [("a", 1)])
        self.assertEqual(result, {"allocated": [], "rejected": ["a"], "remaining_slices": 0})

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            practice.pack_mig_profiles(-1, [])
        with self.assertRaises(ValueError):
            practice.pack_mig_profiles(True, [])
        with self.assertRaises(ValueError):
            practice.pack_mig_profiles(7, [("bad", 5)])
        with self.assertRaises(ValueError):
            practice.pack_mig_profiles(7, [("bad", 0)])
        with self.assertRaises(ValueError):
            practice.pack_mig_profiles(7, [("bad", True)])


class RecommendGpuSharing(unittest.TestCase):
    def test_exclusive_rules(self):
        self.assertEqual(
            practice.recommend_gpu_sharing(
                {"multi_node_training": True, "multi_tenant_isolation": True, "vram_fraction": 0.2}
            ),
            "exclusive",
        )
        self.assertEqual(
            practice.recommend_gpu_sharing(
                {"multi_node_training": False, "multi_tenant_isolation": True, "vram_fraction": 0.51}
            ),
            "exclusive",
        )

    def test_mig_and_boundary(self):
        self.assertEqual(
            practice.recommend_gpu_sharing(
                {"multi_node_training": False, "multi_tenant_isolation": True, "vram_fraction": 0.5}
            ),
            "mig",
        )

    def test_time_slicing(self):
        self.assertEqual(
            practice.recommend_gpu_sharing(
                {"multi_node_training": False, "multi_tenant_isolation": False, "vram_fraction": 0.25}
            ),
            "time-slicing",
        )

    def test_invalid_vram_fraction(self):
        for bad in [0, 0.0, -0.2, 1.01, True, "0.5"]:
            with self.assertRaises(ValueError):
                practice.recommend_gpu_sharing(
                    {"multi_node_training": False, "multi_tenant_isolation": False, "vram_fraction": bad}
                )


if __name__ == "__main__":
    unittest.main()
