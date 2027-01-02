import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EncodeTwosComplement(unittest.TestCase):
    def test_one_bit_boundary(self):
        self.assertEqual(practice.encode_twos_complement(-1, 1), "1")
        self.assertEqual(practice.encode_twos_complement(0, 1), "0")
        with self.assertRaises(ValueError):
            practice.encode_twos_complement(1, 1)

    def test_eight_bit_values(self):
        self.assertEqual(practice.encode_twos_complement(-128, 8), "10000000")
        self.assertEqual(practice.encode_twos_complement(-1, 8), "11111111")
        self.assertEqual(practice.encode_twos_complement(0, 8), "00000000")
        self.assertEqual(practice.encode_twos_complement(127, 8), "01111111")

    def test_four_bit_negative(self):
        self.assertEqual(practice.encode_twos_complement(-5, 4), "1011")

    def test_out_of_range_and_invalid_bits(self):
        with self.assertRaises(ValueError):
            practice.encode_twos_complement(128, 8)
        with self.assertRaises(ValueError):
            practice.encode_twos_complement(-129, 8)
        with self.assertRaises(ValueError):
            practice.encode_twos_complement(0, 0)


class DecodeEndianUint(unittest.TestCase):
    def test_empty_list(self):
        self.assertEqual(practice.decode_endian_uint([], "big"), 0)
        self.assertEqual(practice.decode_endian_uint([], "little"), 0)

    def test_big_and_little_endian(self):
        self.assertEqual(practice.decode_endian_uint([0x00, 0x50], "big"), 80)
        self.assertEqual(practice.decode_endian_uint([0x00, 0x50], "little"), 20480)
        self.assertEqual(practice.decode_endian_uint([0x01, 0x02, 0x03, 0x04], "big"), 0x01020304)
        self.assertEqual(practice.decode_endian_uint([0x01, 0x02, 0x03, 0x04], "little"), 0x04030201)

    def test_invalid_order_or_bytes(self):
        with self.assertRaises(ValueError):
            practice.decode_endian_uint([1, 2], "middle")
        with self.assertRaises(ValueError):
            practice.decode_endian_uint([256], "big")
        with self.assertRaises(ValueError):
            practice.decode_endian_uint([-1], "little")
        with self.assertRaises(ValueError):
            practice.decode_endian_uint([True], "big")


class RunStackVm(unittest.TestCase):
    def test_arithmetic_and_operand_order(self):
        prog = ["PUSH 10", "PUSH 3", "SUB", "PUSH 2", "PUSH 4", "ADD", "MUL"]
        self.assertEqual(practice.run_stack_vm(prog), [42])

    def test_dup_swap_pop(self):
        prog = ["PUSH 2", "PUSH 9", "SWAP", "SUB", "DUP", "POP", "PUSH -3", "ADD"]
        self.assertEqual(practice.run_stack_vm(prog), [4])

    def test_empty_program(self):
        self.assertEqual(practice.run_stack_vm([]), [])

    def test_underflow_and_unknown_instruction(self):
        with self.assertRaises(ValueError):
            practice.run_stack_vm(["PUSH 1", "ADD"])
        with self.assertRaises(ValueError):
            practice.run_stack_vm(["POP"])
        with self.assertRaises(ValueError):
            practice.run_stack_vm(["DUP"])
        with self.assertRaises(ValueError):
            practice.run_stack_vm(["SWAP"])
        with self.assertRaises(ValueError):
            practice.run_stack_vm(["DIV"])
        with self.assertRaises(ValueError):
            practice.run_stack_vm(["PUSH"])


if __name__ == "__main__":
    unittest.main()
