import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ReadRecord(unittest.TestCase):
    def test_sequential_reads(self):
        file = {"text": "ping", "offset": 1, "name": "service.log"}
        self.assertEqual(practice.read_record(file, 2), "in")
        self.assertEqual(file["offset"], 3)
        self.assertEqual(practice.read_record(file, 12), "g")
        self.assertEqual(file, {"text": "ping", "offset": 4, "name": "service.log"})

    def test_empty_and_zero_size(self):
        file = {"text": "pong", "offset": 1}
        self.assertEqual(practice.read_record(file, 0), "")
        self.assertEqual(file["offset"], 1)
        file = {"text": "", "offset": 0}
        self.assertEqual(practice.read_record(file, 2), "")
        self.assertEqual(file["offset"], 0)


class LowestFree(unittest.TestCase):
    def test_first_gap(self):
        table = {8: {}, 0: {}, 2: {}}
        self.assertEqual(practice.lowest_free(table), 1)
        self.assertEqual(table, {8: {}, 0: {}, 2: {}})
        self.assertEqual(practice.lowest_free({0: {}, 1: {}, 2: {}}), 3)

    def test_empty_and_sparse(self):
        self.assertEqual(practice.lowest_free({}), 0)
        self.assertEqual(practice.lowest_free({9: {}}), 0)
        self.assertEqual(practice.lowest_free({0: None, 1: None, 99: None}), 2)


class Filetable(unittest.TestCase):
    def test_duplicate_and_reuse(self):
        files = practice.FileTable()
        self.assertEqual(files.open("abc"), 0)
        self.assertEqual(files.dup(0), 1)
        self.assertEqual(files.read(0, 1), "a")
        self.assertIsNone(files.close(0))
        self.assertIsNone(files.read(0, 2))
        self.assertEqual(files.open("XY"), 0)
        self.assertEqual(files.read(1, 5), "bc")
        self.assertEqual(files.read(1, 2), "")
        self.assertEqual(files.read(0, 1), "X")

    def test_independent_opens_and_tables(self):
        files = practice.FileTable()
        other = practice.FileTable()
        self.assertIsNone(files.dup(0))
        self.assertIsNone(files.close(0))
        self.assertEqual(files.open("api"), 0)
        self.assertEqual(files.open("api"), 1)
        self.assertEqual(other.open("db"), 0)
        self.assertEqual(files.read(0, 0), "")
        self.assertEqual(files.read(0, 3), "api")
        self.assertEqual(files.read(1, 1), "a")
        self.assertEqual(other.read(0, 9), "db")
