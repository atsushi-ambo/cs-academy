import sys
import unittest
from pathlib import Path
import json


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SavePins(unittest.TestCase):
    def test_replaces_one_key_and_keeps_snapshot(self):
        storage = {"old": "keep", "fav": "[]"}
        pins = ["db", 'a"b', "東"]
        self.assertIsNone(practice.save_pins(storage, "fav", pins))
        self.assertIsInstance(storage["fav"], str)
        self.assertEqual(pins, ["db", 'a"b', "東"])
        pins.append("later")
        self.assertEqual(json.loads(storage["fav"]), ["db", 'a"b', "東"])
        self.assertEqual(storage["old"], "keep")

    def test_empty(self):
        storage = {}
        practice.save_pins(storage, "custom", [])
        self.assertEqual(list(storage), ["custom"])
        self.assertEqual(json.loads(storage["custom"]), [])


class LoadPins(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(practice.load_pins({"x": '["B", "", "a", "B"]'}, "x"), ["B", "", "a", "B"])
        self.assertEqual(practice.load_pins({"x": "[]"}, "x"), [])

    def test_bad_shapes_and_missing(self):
        for text in ('["a", 5]', '{"pin": "a"}', '["a",', "null", '"a"', "[true]", "[null]", '[["a"]]'):
            with self.subTest(text=text):
                storage = {"x": text}
                result = practice.load_pins(storage, "x")
                self.assertEqual(result, [])
                result.append("changed")
                self.assertEqual(practice.load_pins(storage, "x"), [])
                self.assertEqual(storage, {"x": text})
        self.assertEqual(practice.load_pins({"other": "[]"}, "x"), [])


class OpenView(unittest.TestCase):
    def test_known_then_repeat(self):
        history = ["/"]
        routes = {"/notes": "Notes", "/empty": ""}
        self.assertEqual(practice.open_view(history, routes, "/notes"), "Notes")
        self.assertEqual(practice.open_view(history, routes, "/notes"), "Notes")
        self.assertEqual(history, ["/", "/notes", "/notes"])
        self.assertEqual(routes, {"/notes": "Notes", "/empty": ""})

    def test_unknown_and_empty_name(self):
        history = []
        routes = {"/empty": ""}
        self.assertEqual(practice.open_view(history, routes, "/missing"), "Not found")
        self.assertEqual(practice.open_view(history, routes, "/empty"), "")
        self.assertEqual(history, ["/missing", "/empty"])


if __name__ == "__main__":
    unittest.main()
