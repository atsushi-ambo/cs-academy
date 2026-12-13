import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MmuTranslate(unittest.TestCase):
    def test_reads_writes_and_faults(self):
        pt = {0: (5, False), 1: (9, True)}
        self.assertEqual(practice.mmu_translate(pt, 4096, 12, write=False), ("ok", 5 * 4096 + 12))
        self.assertEqual(practice.mmu_translate(pt, 4096, 12, write=True), ("protection_fault", None))
        self.assertEqual(practice.mmu_translate(pt, 4096, 4100, write=True), ("ok", 9 * 4096 + 4))
        self.assertEqual(practice.mmu_translate(pt, 4096, 9000, write=False), ("page_fault", None))


class SimulateTlb(unittest.TestCase):
    def test_fifo_eviction_and_locality(self):
        addrs = [10, 20, 4100, 8200, 15]
        self.assertEqual(practice.simulate_tlb(addrs, 4096, 2), (1, 4))
        self.assertEqual(practice.simulate_tlb(addrs, 4096, 3), (2, 3))
        self.assertEqual(practice.simulate_tlb([], 4096, 2), (0, 0))
