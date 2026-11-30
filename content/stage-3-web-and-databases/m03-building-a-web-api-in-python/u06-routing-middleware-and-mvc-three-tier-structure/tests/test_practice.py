import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class MatchPath(unittest.TestCase):
    def test_match_and_capture(self):
        self.assertEqual(practice.match_path("/zones/{z}/nodes/{n}", "/zones/west/nodes/web"),
                         {"z": "west", "n": "web"})
        self.assertEqual(practice.match_path("/servers", "/servers"), {})
        self.assertEqual(practice.match_path("/", "/"), {})
        self.assertEqual(practice.match_path("/nodes/{name}/", "/nodes/db/"), {"name": "db"})

    def test_reject_mismatches(self):
        for template, path in [
            ("/nodes/{name}", "/nodes"), ("/nodes/{name}", "/nodes/"),
            ("/nodes/{name}", "/nodes/web/"), ("/nodes/{name}", "/rooms/web"),
            ("/zones/{z}/nodes/{n}", "/zones/west/rooms/web"),
        ]:
            self.assertIsNone(practice.match_path(template, path))


class TraceRequest(unittest.TestCase):
    def test_order_and_response(self):
        events = ["previous"]
        for method, path, status in [("GET", "/off", 404), ("POST", "/nodes", 201)]:
            start = len(events)
            result = (status, {"path": path})
            def handler(actual_method, actual_path):
                self.assertEqual((actual_method, actual_path), (method, path))
                self.assertEqual(events[start:], [("start", method, path)])
                events.append("handler")
                return result
            self.assertIs(practice.trace_request(handler, method, path, events), result)
            self.assertEqual(events[start:], [("start", method, path), "handler", ("end", status)])
        self.assertEqual(events[0], "previous")


class RestartDecision(unittest.TestCase):
    def test_lookup_and_rule(self):
        states = {"web": "down", "db": "ready", "lab": ""}
        for name, result in [("web", "allowed"), ("db", "blocked"),
                             ("lab", "blocked"), ("absent", "missing")]:
            calls = []
            def lookup(key):
                calls.append(key)
                return states.get(key)
            self.assertEqual(practice.restart_decision(lookup, name), result)
            self.assertEqual(calls, [name])


if __name__ == "__main__":
    unittest.main()
