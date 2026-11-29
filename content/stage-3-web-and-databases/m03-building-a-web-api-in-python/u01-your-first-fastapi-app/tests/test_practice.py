import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FindHandler(unittest.TestCase):
    def test_method_and_path(self):
        def north():
            self.fail("Lookup should not call a handler")

        def south():
            self.fail("Lookup should not call a handler")

        routes = {("GET", "/north"): north, ("POST", "/north"): south}
        self.assertIs(practice.find_handler(routes, "GET", "/north"), north)
        self.assertIs(practice.find_handler(routes, "POST", "/north"), south)
        self.assertIsNone(practice.find_handler(routes, "GET", "/south"))
        self.assertIsNone(practice.find_handler({}, "GET", "/north"))
        self.assertEqual(routes, {("GET", "/north"): north, ("POST", "/north"): south})


class RequestPath(unittest.TestCase):
    def test_target_forms(self):
        for target, expected in [
            ("/room/west?day=sat", "/room/west"), ("/health", "/health"),
            ("/?day=sat?extra", "/"), ("/north?", "/north"), ("/a%20b/", "/a%20b/"),
        ]:
            self.assertEqual(practice.request_path(target), expected)


class Respond(unittest.TestCase):
    def test_dispatch_and_serialization(self):
        import json

        calls = []
        def hours(options):
            calls.append(options.copy())
            return {"day": options.get("day", "mon"), "open": True}

        routes = {("GET", "/hours"): hours}
        query = {"day": "sun"}
        status, body = practice.respond(routes, "GET", "/hours", query)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"day": "sun", "open": True})
        for method, path in [("POST", "/hours"), ("GET", "/unknown")]:
            status, body = practice.respond(routes, method, path, {})
            self.assertEqual((status, json.loads(body)), (404, {"error": "not found"}))
        self.assertEqual(calls, [{"day": "sun"}])
        self.assertEqual(query, {"day": "sun"})
        self.assertEqual(routes, {("GET", "/hours"): hours})


if __name__ == "__main__":
    unittest.main()
