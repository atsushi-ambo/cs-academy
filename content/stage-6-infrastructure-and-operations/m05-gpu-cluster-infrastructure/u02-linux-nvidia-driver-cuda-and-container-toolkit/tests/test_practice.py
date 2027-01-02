import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CheckCudaCompatibility(unittest.TestCase):
    def test_standard_compatibility(self):
        self.assertTrue(practice.check_cuda_compatibility((12, 4), (12, 2)))
        self.assertTrue(practice.check_cuda_compatibility((12, 10), (12, 4)))
        self.assertTrue(practice.check_cuda_compatibility((13, 0), (12, 8)))
        self.assertFalse(practice.check_cuda_compatibility((12, 4), (12, 6)))

    def test_forward_compatibility(self):
        self.assertTrue(practice.check_cuda_compatibility((12, 4), (12, 6), forward_compat=True))
        self.assertFalse(practice.check_cuda_compatibility((12, 4), (13, 0), forward_compat=True))
        self.assertFalse(practice.check_cuda_compatibility((11, 8), (12, 0), forward_compat=True))

    def test_exact_match_returns_bool(self):
        res = practice.check_cuda_compatibility((12, 4), (12, 4))
        self.assertIs(res, True)


class TriageMissingGpu(unittest.TestCase):
    def test_healthy(self):
        checks = {
            "pcie_visible": True,
            "kernel_module_loaded": True,
            "secure_boot_ok": True,
            "nvidia_smi_ok": True,
            "container_toolkit_ok": True,
            "cuda_smoke_ok": True,
        }
        self.assertEqual(practice.triage_missing_gpu(checks), "healthy")

    def test_each_layer_in_order(self):
        keys = [
            ("pcie_visible", "hardware_or_bios"),
            ("kernel_module_loaded", "kernel_driver_mismatch"),
            ("secure_boot_ok", "module_signing"),
            ("nvidia_smi_ok", "driver_runtime"),
            ("container_toolkit_ok", "container_runtime"),
            ("cuda_smoke_ok", "cuda_compatibility"),
        ]
        for idx, (_, expected) in enumerate(keys):
            checks = {k: (i < idx) for i, (k, _) in enumerate(keys)}
            self.assertEqual(practice.triage_missing_gpu(checks), expected)

    def test_missing_keys_treated_as_false(self):
        self.assertEqual(practice.triage_missing_gpu({}), "hardware_or_bios")
        self.assertEqual(
            practice.triage_missing_gpu({"pcie_visible": True, "cuda_smoke_ok": True}),
            "kernel_driver_mismatch",
        )


class MatchGpuNicNuma(unittest.TestCase):
    def test_basic_sorted_pairing(self):
        gpus = [
            {"id": "gpu0", "numa": 0},
            {"id": "gpu1", "numa": 1},
            {"id": "gpu2", "numa": 0},
        ]
        nics = [
            {"name": "ib3", "numa": 0},
            {"name": "ib0", "numa": 1},
            {"name": "ib1", "numa": 0},
        ]
        self.assertEqual(
            practice.match_gpu_nic_numa(gpus, nics),
            {"gpu0": "ib1", "gpu1": "ib0", "gpu2": "ib3"},
        )

    def test_exhausted_and_missing_numa(self):
        gpus = [
            {"id": "g0", "numa": 0},
            {"id": "g1", "numa": 0},
            {"id": "g2", "numa": 2},
        ]
        nics = [{"name": "eth0", "numa": 0}]
        self.assertEqual(
            practice.match_gpu_nic_numa(gpus, nics),
            {"g0": "eth0", "g1": None, "g2": None},
        )

    def test_empty_inputs(self):
        self.assertEqual(practice.match_gpu_nic_numa([], []), {})
        self.assertEqual(
            practice.match_gpu_nic_numa([{"id": "g0", "numa": 0}], []),
            {"g0": None},
        )


if __name__ == "__main__":
    unittest.main()
