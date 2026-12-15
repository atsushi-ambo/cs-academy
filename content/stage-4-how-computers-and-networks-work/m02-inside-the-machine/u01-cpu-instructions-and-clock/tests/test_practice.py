import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RunCpu(unittest.TestCase):
    def test_arithmetic_and_halt(self):
        prog = [
            ("LOAD", "R0", 10),
            ("LOAD", "R1", 4),
            ("ADD", "R0", "R1"),
            ("SUB", "R0", "R1"),
            ("HALT",),
            ("LOAD", "R0", 999),
        ]
        self.assertEqual(practice.run_cpu(prog), {"R0": 10, "R1": 4, "R2": 0})

    def test_loop_with_jz_and_jmp(self):
        prog = [
            ("LOAD", "R0", 3),
            ("LOAD", "R1", 1),
            ("LOAD", "R2", 0),
            ("ADD", "R2", "R0"),
            ("SUB", "R0", "R1"),
            ("JZ", "R0", 7),
            ("JMP", 3),
            ("HALT",),
        ]
        self.assertEqual(practice.run_cpu(prog), {"R0": 0, "R1": 1, "R2": 6})


class CpuMetrics(unittest.TestCase):
    def test_computes_cycles_and_time(self):
        cpi = {"ADD": 1, "LOAD": 4}
        inst, cyc, ns = practice.cpu_metrics({"ADD": 6, "LOAD": 1}, cpi, 2.0)
        self.assertEqual((inst, cyc), (7, 10))
        self.assertAlmostEqual(ns, 5.0)

    def test_empty(self):
        self.assertEqual(practice.cpu_metrics({}, {"ADD": 1}, 2.0), (0, 0, 0.0))
