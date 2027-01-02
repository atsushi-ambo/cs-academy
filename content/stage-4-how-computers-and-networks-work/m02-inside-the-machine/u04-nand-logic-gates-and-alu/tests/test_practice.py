import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class NandGateSuite(unittest.TestCase):
    def test_full_truth_table(self):
        expected = {
            (0, 0): {"NOT": 1, "AND": 0, "OR": 0, "XOR": 0},
            (0, 1): {"NOT": 1, "AND": 0, "OR": 1, "XOR": 1},
            (1, 0): {"NOT": 0, "AND": 0, "OR": 1, "XOR": 1},
            (1, 1): {"NOT": 0, "AND": 1, "OR": 1, "XOR": 0},
        }
        for (a, b), row in expected.items():
            self.assertEqual(practice.nand_gate_suite(a, b), row)


class RippleCarryAdd(unittest.TestCase):
    def test_unequal_lengths_raise(self):
        with self.assertRaises(ValueError):
            practice.ripple_carry_add([1, 0], [1])

    def test_empty_lists(self):
        self.assertEqual(practice.ripple_carry_add([], []), ([], 0))

    def test_four_bit_addition_no_carry(self):
        self.assertEqual(
            practice.ripple_carry_add([0, 1, 0, 1], [0, 0, 1, 1]),
            ([1, 0, 0, 0], 0),
        )

    def test_four_bit_addition_with_carry_out(self):
        self.assertEqual(
            practice.ripple_carry_add([1, 1, 1, 1], [0, 0, 0, 1]),
            ([0, 0, 0, 0], 1),
        )
        self.assertEqual(
            practice.ripple_carry_add([1, 0, 1, 1], [1, 1, 0, 1]),
            ([1, 0, 0, 0], 1),
        )


class AluCompute(unittest.TestCase):
    def test_add_and_wraparound(self):
        self.assertEqual(
            practice.alu_compute(10, 5, "ADD"),
            {"result": 15, "zero": False, "negative": False},
        )
        self.assertEqual(
            practice.alu_compute(200, 56, "ADD"),
            {"result": 0, "zero": True, "negative": False},
        )
        self.assertEqual(
            practice.alu_compute(100, 30, "ADD"),
            {"result": 130, "zero": False, "negative": True},
        )

    def test_sub_underflow_wraps(self):
        self.assertEqual(
            practice.alu_compute(0, 1, "SUB"),
            {"result": 255, "zero": False, "negative": True},
        )
        self.assertEqual(
            practice.alu_compute(42, 42, "SUB"),
            {"result": 0, "zero": True, "negative": False},
        )

    def test_bitwise_ops(self):
        self.assertEqual(
            practice.alu_compute(0b1100, 0b1010, "AND"),
            {"result": 0b1000, "zero": False, "negative": False},
        )
        self.assertEqual(
            practice.alu_compute(0b1100, 0b1010, "OR"),
            {"result": 0b1110, "zero": False, "negative": False},
        )
        self.assertEqual(
            practice.alu_compute(0b1100, 0b1010, "XOR"),
            {"result": 0b0110, "zero": False, "negative": False},
        )
        self.assertEqual(
            practice.alu_compute(0b00001111, 0, "NOT_X"),
            {"result": 0b11110000, "zero": False, "negative": True},
        )

    def test_masks_wide_inputs_and_rejects_unknown_op(self):
        self.assertEqual(
            practice.alu_compute(0x101, 0x202, "ADD"),
            {"result": 3, "zero": False, "negative": False},
        )
        with self.assertRaises(ValueError):
            practice.alu_compute(1, 2, "MUL")


if __name__ == "__main__":
    unittest.main()
