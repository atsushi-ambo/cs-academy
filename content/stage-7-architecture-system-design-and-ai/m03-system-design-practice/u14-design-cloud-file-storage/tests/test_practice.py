import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ChunkBytes(unittest.TestCase):
    def test_splits_and_hashes(self):
        chunks = practice.chunk_bytes(b"abcdefghij", 4)
        self.assertEqual(len(chunks), 3)
        self.assertEqual([c for _, c in chunks], [b"abcd", b"efgh", b"ij"])
        self.assertTrue(all(len(h) == 64 for h, _ in chunks))
        self.assertEqual(practice.chunk_bytes(b"", 4), [])

    def test_invalid_inputs(self):
        for args in (("not-bytes", 4), (b"abc", 0), (b"abc", -2), (b"abc", True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.chunk_bytes(*args)


class ComputeDeltaBlocks(unittest.TestCase):
    def test_preserves_order_and_dedupes(self):
        self.assertEqual(
            practice.compute_delta_blocks(["h1", "h2", "h3", "h2", "h4"], ["h1", "h4"]),
            ["h2", "h3"],
        )
        self.assertEqual(practice.compute_delta_blocks(["h1"], ["h1"]), [])


class DetectSyncConflict(unittest.TestCase):
    def test_all_four_states(self):
        self.assertEqual(practice.detect_sync_conflict(2, 2, 2), "up_to_date")
        self.assertEqual(practice.detect_sync_conflict(2, 2, 5), "fast_forward")
        self.assertEqual(practice.detect_sync_conflict(2, 3, 2), "upload")
        self.assertEqual(practice.detect_sync_conflict(2, 3, 4), "conflict")

    def test_invalid_versions(self):
        for args in ((-1, 0, 0), (2, 1, 2), (2, 2, 1), (True, 1, 1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.detect_sync_conflict(*args)
