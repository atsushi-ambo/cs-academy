import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class AuditHeap(unittest.TestCase):
    def test_detects_uaf_double_free_and_leak(self):
        events = [
            ("malloc", 100),
            ("malloc", 200),
            ("write", 100),
            ("free", 100),
            ("read", 100),
            ("free", 100),
            ("free", None),
        ]
        self.assertEqual(
            practice.audit_heap(events),
            {"errors": ["use-after-free", "double-free"], "leaked": [200]},
        )

    def test_clean_and_invalid(self):
        self.assertEqual(
            practice.audit_heap([("malloc", 10), ("free", 10)]),
            {"errors": [], "leaked": []},
        )
        self.assertEqual(
            practice.audit_heap([("read", 50), ("free", 50)]),
            {"errors": ["invalid-access", "invalid-free"], "leaked": []},
        )


class FirstFitAlloc(unittest.TestCase):
    def test_splits_and_removes_blocks(self):
        blocks = [(0, 16), (32, 64), (128, 32)]
        ptr, after = practice.first_fit_alloc(blocks, 24)
        self.assertEqual(ptr, 32)
        self.assertEqual(after, [(0, 16), (56, 40), (128, 32)])
        self.assertEqual(blocks, [(0, 16), (32, 64), (128, 32)])

        ptr2, after2 = practice.first_fit_alloc(blocks, 16)
        self.assertEqual(ptr2, 0)
        self.assertEqual(after2, [(32, 64), (128, 32)])

    def test_no_block_fits(self):
        blocks = [(0, 8), (16, 8)]
        self.assertEqual(practice.first_fit_alloc(blocks, 32), (None, [(0, 8), (16, 8)]))
