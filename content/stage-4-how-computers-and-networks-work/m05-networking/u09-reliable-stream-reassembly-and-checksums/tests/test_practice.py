import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class InternetChecksum(unittest.TestCase):
    def test_rfc1071_vector_and_verify(self):
        vec = bytes([0x00, 0x01, 0xF2, 0x03, 0xF4, 0xF5, 0xF6, 0xF7])
        tag = practice.internet_checksum(vec)
        self.assertEqual(tag, 0x220D)
        self.assertEqual(practice.internet_checksum(vec + tag.to_bytes(2, "big")), 0x0000)

    def test_odd_length_and_list_input(self):
        self.assertEqual(practice.internet_checksum(bytes([0x01, 0x02, 0x03])), 0xFBFD)
        self.assertEqual(practice.internet_checksum([0x01, 0x02, 0x03]), 0xFBFD)

    def test_empty_and_carry_folding(self):
        self.assertEqual(practice.internet_checksum(b""), 0xFFFF)
        self.assertEqual(practice.internet_checksum([0xFF, 0xFF, 0x00, 0x02]), 0xFFFD)

    def test_invalid_byte_raises(self):
        with self.assertRaises(ValueError):
            practice.internet_checksum([0, 256])
        with self.assertRaises(ValueError):
            practice.internet_checksum([-1, 10])


class ReassembleStream(unittest.TestCase):
    def test_out_of_order_and_gap_closing(self):
        self.assertEqual(practice.reassemble_stream([(2, "cde"), (6, "ghi")], 8), ("", 5))
        self.assertEqual(
            practice.reassemble_stream([(2, "cde"), (6, "ghi"), (0, "abc")], 8),
            ("abcde", 2),
        )

    def test_overlap_later_wins(self):
        self.assertEqual(
            practice.reassemble_stream([(0, "aaaa"), (2, "bb"), (4, "c")], 6),
            ("aabbc", 0),
        )

    def test_clamping_negative_and_beyond_capacity(self):
        self.assertEqual(
            practice.reassemble_stream([(-2, "xyhello"), (5, "world")], 4),
            ("hell", 0),
        )
        self.assertEqual(practice.reassemble_stream([(10, "zz")], 5), ("", 0))

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            practice.reassemble_stream([], -1)


class SimulateArqWindow(unittest.TestCase):
    def test_no_drops(self):
        self.assertEqual(practice.simulate_arq_window(6, 3, []), 6)

    def test_single_drop(self):
        self.assertEqual(practice.simulate_arq_window(5, 3, {1}), 7)

    def test_multiple_drops_in_same_window(self):
        self.assertEqual(practice.simulate_arq_window(6, 4, {1, 2}), 12)

    def test_empty_and_validation(self):
        self.assertEqual(practice.simulate_arq_window(0, 3, {0}), 0)
        self.assertEqual(practice.simulate_arq_window(3, 2, [99, -1]), 3)
        with self.assertRaises(ValueError):
            practice.simulate_arq_window(4, 0, [])


if __name__ == "__main__":
    unittest.main()
