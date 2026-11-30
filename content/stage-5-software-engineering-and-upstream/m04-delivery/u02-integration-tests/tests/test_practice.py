import json
import os
import runpy
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pathlib import Path
from types import SimpleNamespace

source = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"
practice = SimpleNamespace(**runpy.run_path(str(source)))


class Payload(unittest.TestCase):
    def test_keeps_order_and_duplicates(self):
        hosts = ("db", "web", "db")
        self.assertEqual(practice.make_payload(hosts), {"hosts": ["db", "web", "db"], "total": 3})
        self.assertEqual(hosts, ("db", "web", "db"))

    def test_empty_round_trips_with_same_shape(self):
        value = practice.make_payload(())
        self.assertEqual(value, {"hosts": [], "total": 0})
        self.assertEqual(json.loads(json.dumps(value)), value)


class RoundTrip(unittest.TestCase):
    def test_real_writer_and_reader(self):
        def save(path, payload):
            with open(path, "w", encoding="utf-8") as stream:
                json.dump(payload, stream)

        def load(path):
            with open(path, encoding="utf-8") as stream:
                return json.load(stream)

        with TemporaryDirectory() as folder:
            path = os.path.join(folder, "report.json")
            self.assertIsNone(practice.check_round_trip(save, load, path))
            self.assertEqual(load(path), {"hosts": ["db", "edge"], "failed": 1})

    def test_catches_same_count_with_wrong_hosts(self):
        events = []

        def save(path, payload):
            events.append(("save", path, payload))

        def load(path):
            events.append(("load", path))
            return {"hosts": ["db"], "failed": 1}

        with self.assertRaises(AssertionError):
            practice.check_round_trip(save, load, "scratch")
        self.assertEqual(events, [
            ("save", "scratch", {"hosts": ["db", "edge"], "failed": 1}),
            ("load", "scratch"),
        ])

    def test_catches_bool_in_an_integer_field(self):
        with self.assertRaises(AssertionError):
            practice.check_round_trip(
                lambda path, payload: None,
                lambda path: {"hosts": ["db", "edge"], "failed": True},
                "scratch",
            )


class Snapshot(unittest.TestCase):
    def test_returns_loader_result_after_saving(self):
        events = []
        stored = {"total": 10, "failed": 4}

        def save(path, payload):
            events.append(("save", path, payload))

        def load(path):
            events.append(("load", path))
            return stored

        publish = practice.publish_snapshot
        with patch.dict(publish.__globals__, save_json=save, load_json=load):
            result = publish([("db", False)], "nightly.json")
        self.assertEqual(events, [
            ("save", "nightly.json", {"total": 1, "failed": 1}),
            ("load", "nightly.json"),
        ])
        self.assertEqual(result, stored)

    def test_actual_file_and_return_value(self):
        checks = [("db", False), ("web", True), ("edge", False)]
        expected = {"total": 3, "failed": 2}
        with TemporaryDirectory() as folder:
            path = os.path.join(folder, "result.json")
            self.assertEqual(practice.publish_snapshot(checks, path), expected)
            with open(path, encoding="utf-8") as stream:
                self.assertEqual(json.load(stream), expected)
        self.assertEqual(checks, [("db", False), ("web", True), ("edge", False)])

    def test_empty_replaces_previous_snapshot(self):
        with TemporaryDirectory() as folder:
            path = os.path.join(folder, "result.json")
            practice.publish_snapshot([("edge", False)], path)
            expected = {"total": 0, "failed": 0}
            self.assertEqual(practice.publish_snapshot([], path), expected)
            with open(path, encoding="utf-8") as stream:
                self.assertEqual(json.load(stream), expected)

    def test_missing_parent_error_reaches_caller(self):
        with TemporaryDirectory() as folder:
            path = os.path.join(folder, "missing", "result.json")
            with self.assertRaises(OSError):
                practice.publish_snapshot([], path)
