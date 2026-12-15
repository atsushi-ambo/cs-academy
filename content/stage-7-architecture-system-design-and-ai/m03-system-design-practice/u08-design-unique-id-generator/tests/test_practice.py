import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class PackSnowflake(unittest.TestCase):
    def test_pack_and_bounds(self):
        epoch = 1704067200000
        sf = practice.pack_snowflake(epoch + 10, 3, 19, 42, epoch)
        self.assertEqual(sf, (10 << 22) | (3 << 17) | (19 << 12) | 42)
        self.assertEqual(practice.pack_snowflake(epoch, 0, 0, 0, epoch), 0)

    def test_invalid_fields(self):
        epoch = 1704067200000
        bad_cases = [
            (epoch - 1, 0, 0, 0, epoch),
            (epoch, 32, 0, 0, epoch),
            (epoch, 0, -1, 0, epoch),
            (epoch, 0, 0, 4096, epoch),
        ]
        for args in bad_cases:
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.pack_snowflake(*args)


class UnpackSnowflake(unittest.TestCase):
    def test_roundtrip(self):
        epoch = 1704067200000
        sf = (5000 << 22) | (7 << 17) | (31 << 12) | 4095
        self.assertEqual(
            practice.unpack_snowflake(sf, epoch),
            {
                "timestamp_ms": epoch + 5000,
                "datacenter_id": 7,
                "machine_id": 31,
                "sequence": 4095,
            },
        )

    def test_invalid_id(self):
        for bad in (-1, True, "123", None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.unpack_snowflake(bad)


class NextSnowflake(unittest.TestCase):
    def test_sequence_and_clock_rules(self):
        epoch = 1704067200000
        state = {"last_ms": epoch, "sequence": 0}
        id1 = practice.next_snowflake(state, epoch, 1, 2, epoch)
        self.assertEqual(id1 & 0xFFF, 1)
        id2 = practice.next_snowflake(state, epoch + 1, 1, 2, epoch)
        self.assertEqual(id2 & 0xFFF, 0)
        self.assertLess(id1, id2)

        with self.assertRaises(ValueError):
            practice.next_snowflake(state, epoch, 1, 2, epoch)

        state = {"last_ms": epoch + 5, "sequence": 4095}
        with self.assertRaises(ValueError):
            practice.next_snowflake(state, epoch + 5, 1, 2, epoch)
