import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class BytesToMib(unittest.TestCase):
    def test_half_mib(self):
        self.assertEqual(practice.bytes_to_mib(524288), 0.5)

    def test_one_byte(self):
        self.assertEqual(practice.bytes_to_mib(1), 1 / (2 ** 20))

    def test_empty_buffer(self):
        result = practice.bytes_to_mib(0)
        self.assertIs(type(result), float)
        self.assertEqual(result, 0.0)

    def test_largest_input(self):
        self.assertEqual(practice.bytes_to_mib(2 ** 40), 1048576.0)


class BlockPosition(unittest.TestCase):
    def test_before_origin(self):
        self.assertEqual(practice.block_position(-1, 8), (-1, 7))

    def test_negative_boundary(self):
        self.assertEqual(practice.block_position(-16, 8), (-2, 0))

    def test_origin(self):
        self.assertEqual(practice.block_position(0, 8), (0, 0))

    def test_positive_offset(self):
        self.assertEqual(practice.block_position(18, 8), (2, 2))

    def test_one_byte_block(self):
        self.assertEqual(practice.block_position(-9, 1), (-9, 0))


class CombinedMib(unittest.TestCase):
    def test_equal_buffers(self):
        self.assertEqual(practice.combined_mib(393216, 393216), 0.75)

    def test_one_empty_buffer(self):
        self.assertEqual(practice.combined_mib(1179648, 0), 1.12)

    def test_both_empty(self):
        self.assertEqual(practice.combined_mib(0, 0), 0.0)

    def test_carry_over(self):
        self.assertEqual(practice.combined_mib(1048575, 1), 1.0)

    def test_no_intermediate_rounding(self):
        result = practice.combined_mib(5242, 0)
        self.assertIs(type(result), float)
        self.assertEqual(result, 0.0)
