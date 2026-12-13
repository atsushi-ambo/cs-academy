import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ExtractJsonObject(unittest.TestCase):
    def test_parses_plain_and_fenced_json_objects(self):
        self.assertEqual(practice.extract_json_object('{"a": 1}'), {"a": 1})
        fenced = '```json\n{"priority": "high", "ok": true}\n```'
        self.assertEqual(practice.extract_json_object(fenced), {"priority": "high", "ok": True})
        plain_fence = '```\n{"x": 2}\n```'
        self.assertEqual(practice.extract_json_object(plain_fence), {"x": 2})

    def test_rejects_non_object_or_malformed_json(self):
        for bad in ("[1, 2, 3]", '"hello"', "{bad json", ""):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, "^invalid json object$"):
                    practice.extract_json_object(bad)


class BackoffDelay(unittest.TestCase):
    def test_exponential_with_cap(self):
        self.assertEqual(practice.backoff_delay(0, 0.5, 4.0), 0.5)
        self.assertEqual(practice.backoff_delay(1, 0.5, 4.0), 1.0)
        self.assertEqual(practice.backoff_delay(3, 0.5, 4.0), 4.0)
        self.assertEqual(practice.backoff_delay(5, 0.5, 4.0), 4.0)

    def test_invalid_settings_raise(self):
        for args in ((-1, 0.5, 4.0), (0, 0.0, 4.0), (0, -1.0, 4.0), (0, 5.0, 2.0)):
            with self.subTest(args=args):
                with self.assertRaisesRegex(ValueError, "^invalid backoff settings$"):
                    practice.backoff_delay(*args)


class RouteWithFallback(unittest.TestCase):
    def test_retries_and_falls_back_with_trace(self):
        def flaky(_):
            raise TimeoutError("slow")

        def backup(prompt):
            return f"answered:{prompt}"

        res = practice.route_with_fallback(
            "hi",
            [{"name": "p1", "call": flaky}, {"name": "p2", "call": backup}],
            max_retries=1,
        )
        self.assertEqual(res["provider"], "p2")
        self.assertEqual(res["output"], "answered:hi")
        self.assertEqual(
            res["attempts"],
            [
                {"provider": "p1", "status": "TimeoutError"},
                {"provider": "p1", "status": "TimeoutError"},
                {"provider": "p2", "status": "ok"},
            ],
        )

    def test_fails_fast_on_permission_error_and_raises_when_all_fail(self):
        called = []

        def denied(_):
            called.append("p1")
            raise PermissionError("bad key")

        def never(_):
            called.append("p2")
            return "nope"

        with self.assertRaises(PermissionError):
            practice.route_with_fallback(
                "hi", [{"name": "p1", "call": denied}, {"name": "p2", "call": never}], max_retries=2
            )
        self.assertEqual(called, ["p1"])

        with self.assertRaisesRegex(RuntimeError, "^all providers failed$"):
            practice.route_with_fallback(
                "hi", [{"name": "p1", "call": lambda _: (_ for _ in ()).throw(ValueError("bad"))}], max_retries=0
            )

        with self.assertRaisesRegex(ValueError, "^invalid max_retries$"):
            practice.route_with_fallback("hi", [], max_retries=-1)
