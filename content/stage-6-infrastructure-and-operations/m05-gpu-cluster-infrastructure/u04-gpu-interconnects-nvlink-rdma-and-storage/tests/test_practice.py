import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class NcclBusBandwidth(unittest.TestCase):
    def test_multi_rank_values(self):
        self.assertEqual(
            practice.nccl_bus_bandwidth(8_000_000_000, 0.08, 8),
            {"algbw_gbps": 100.0, "busbw_gbps": 175.0},
        )
        self.assertEqual(
            practice.nccl_bus_bandwidth(4_000_000_000, 2.0, 4),
            {"algbw_gbps": 2.0, "busbw_gbps": 3.0},
        )

    def test_single_rank_and_zero_bytes(self):
        self.assertEqual(
            practice.nccl_bus_bandwidth(2_000_000_000, 1.0, 1),
            {"algbw_gbps": 2.0, "busbw_gbps": 0.0},
        )
        self.assertEqual(
            practice.nccl_bus_bandwidth(0, 1.0, 8),
            {"algbw_gbps": 0.0, "busbw_gbps": 0.0},
        )

    def test_rounding(self):
        self.assertEqual(
            practice.nccl_bus_bandwidth(1_000_000_000, 3.0, 4),
            {"algbw_gbps": 0.333, "busbw_gbps": 0.5},
        )

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            practice.nccl_bus_bandwidth(-1, 1.0, 4)
        with self.assertRaises(ValueError):
            practice.nccl_bus_bandwidth(100, 0.0, 4)
        with self.assertRaises(ValueError):
            practice.nccl_bus_bandwidth(100, -2.0, 4)
        with self.assertRaises(ValueError):
            practice.nccl_bus_bandwidth(100, 1.0, 0)
        with self.assertRaises(ValueError):
            practice.nccl_bus_bandwidth(100, 1.0, True)


class ClassifyNetworkBottleneck(unittest.TestCase):
    def _base(self, **overrides):
        metrics = {
            "link_up": True,
            "fec_uncorrectable": 0,
            "ber_high": False,
            "pfc_pause_pct": 0.5,
            "busbw_ratio": 0.92,
        }
        metrics.update(overrides)
        return metrics

    def test_link_down_takes_priority(self):
        m = self._base(link_up=False, fec_uncorrectable=5, pfc_pause_pct=20.0, busbw_ratio=0.1)
        self.assertEqual(practice.classify_network_bottleneck(m), "LinkDown")

    def test_optics_or_cable_degradation(self):
        m_fec = self._base(fec_uncorrectable=1, pfc_pause_pct=10.0, busbw_ratio=0.4)
        self.assertEqual(practice.classify_network_bottleneck(m_fec), "OpticsOrCableDegradation")
        m_ber = self._base(ber_high=True, pfc_pause_pct=10.0)
        self.assertEqual(practice.classify_network_bottleneck(m_ber), "OpticsOrCableDegradation")

    def test_pfc_storm_boundary_and_priority(self):
        self.assertEqual(
            practice.classify_network_bottleneck(self._base(pfc_pause_pct=5.0, busbw_ratio=0.5)),
            "CongestionOrPFCStorm",
        )
        self.assertEqual(
            practice.classify_network_bottleneck(self._base(pfc_pause_pct=4.99, busbw_ratio=0.9)),
            "Healthy",
        )

    def test_topology_and_healthy_boundary(self):
        self.assertEqual(
            practice.classify_network_bottleneck(self._base(busbw_ratio=0.79)),
            "TopologyOrRoutingBottleneck",
        )
        self.assertEqual(
            practice.classify_network_bottleneck(self._base(busbw_ratio=0.8)),
            "Healthy",
        )


class EstimateCheckpointIoTime(unittest.TestCase):
    def test_writer_bound(self):
        self.assertEqual(practice.estimate_checkpoint_io_time(70, 2, 200, 4, 20), 1.75)

    def test_storage_cap_bound(self):
        self.assertEqual(practice.estimate_checkpoint_io_time(70, 2, 200, 16, 20), 0.7)
        self.assertEqual(practice.estimate_checkpoint_io_time(70, 16, 280, 16, 25), 4.0)

    def test_rounding(self):
        self.assertEqual(practice.estimate_checkpoint_io_time(10, 2, 3, 1, 10), 6.67)

    def test_invalid_inputs_raise(self):
        for args in [
            (0, 2, 100, 4, 10),
            (70, -2, 100, 4, 10),
            (70, 2, 0, 4, 10),
            (70, 2, 100, 0, 10),
            (70, 2, 100, 4, -1),
            (True, 2, 100, 4, 10),
        ]:
            with self.assertRaises(ValueError):
                practice.estimate_checkpoint_io_time(*args)


if __name__ == "__main__":
    unittest.main()
