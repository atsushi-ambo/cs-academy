import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EncodeVarint(unittest.TestCase):
    def test_single_and_multi_byte_values(self):
        self.assertEqual(practice.encode_varint(0), [0])
        self.assertEqual(practice.encode_varint(127), [127])
        self.assertEqual(practice.encode_varint(128), [128, 1])
        self.assertEqual(practice.encode_varint(150), [150, 1])
        self.assertEqual(practice.encode_varint(300), [172, 2])
        self.assertEqual(practice.encode_varint(16384), [128, 128, 1])


class DecodeTaggedRecord(unittest.TestCase):
    def test_fills_defaults_and_ignores_unknown_tags(self):
        schema = {1: ("id", 0), 2: ("name", ""), 3: ("tier", "free")}
        wire = [(1, 9), (2, "ada"), (99, "future")]
        self.assertEqual(
            practice.decode_tagged_record(wire, schema),
            {"id": 9, "name": "ada", "tier": "free"},
        )

    def test_last_value_wins_on_duplicate_tag(self):
        schema = {1: ("count", 0)}
        self.assertEqual(practice.decode_tagged_record([(1, 2), (1, 5)], schema), {"count": 5})


class ResolveAvroRecord(unittest.TestCase):
    def test_projects_and_fills_defaults(self):
        writer = ["id", "old_col", "name"]
        reader = {"id": 0, "name": "anon", "region": "global"}
        raw = [7, "drop-me", "grace"]
        self.assertEqual(
            practice.resolve_avro_record(writer, reader, raw),
            {"id": 7, "name": "grace", "region": "global"},
        )

    def test_all_defaults_when_no_overlap(self):
        self.assertEqual(
            practice.resolve_avro_record(["a"], {"b": 10}, [1]),
            {"b": 10},
        )
