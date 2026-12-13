import importlib.util
import json
import os
import pathlib
import unittest

UNIT_DIR = pathlib.Path(__file__).resolve().parent.parent
TARGET = os.environ.get("CS_ACADEMY_TARGET", "exercises")
if TARGET not in {"exercises", "solutions"}:
    raise SystemExit("CS_ACADEMY_TARGET must be 'exercises' or 'solutions'")

_spec = importlib.util.spec_from_file_location(
    "practice", UNIT_DIR / TARGET / "practice.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


class BuildChatRequest(unittest.TestCase):
    def test_with_system_and_user(self):
        req = m.build_chat_request("demo-llm", "Be brief.", "What is HTTP 429?", temperature=0.5)
        self.assertEqual(
            req,
            {
                "model": "demo-llm",
                "temperature": 0.5,
                "messages": [
                    {"role": "system", "content": "Be brief."},
                    {"role": "user", "content": "What is HTTP 429?"},
                ],
            },
        )

    def test_without_system_prompt(self):
        req = m.build_chat_request("demo-llm", "   ", "Hello")
        self.assertEqual(req["temperature"], 0.2)
        self.assertEqual(req["messages"], [{"role": "user", "content": "Hello"}])

    def test_empty_model_or_user_raises(self):
        with self.assertRaises(ValueError):
            m.build_chat_request(" ", "sys", "hi")
        with self.assertRaises(ValueError):
            m.build_chat_request("demo", "sys", "")


class BuildAuthHeaders(unittest.TestCase):
    def test_valid_key(self):
        self.assertEqual(
            m.build_auth_headers("  sk-test-123  "),
            {
                "Authorization": "Bearer sk-test-123",
                "Content-Type": "application/json",
            },
        )

    def test_empty_key_raises(self):
        with self.assertRaises(ValueError):
            m.build_auth_headers("   ")


class ParseChatResponse(unittest.TestCase):
    def test_valid_response(self):
        raw = json.dumps(
            {
                "choices": [{"message": {"role": "assistant", "content": "All good."}}],
                "usage": {"total_tokens": 21},
            }
        )
        self.assertEqual(
            m.parse_chat_response(200, raw),
            {"text": "All good.", "total_tokens": 21},
        )

    def test_missing_usage_defaults_to_zero(self):
        raw = json.dumps({"choices": [{"message": {"content": "Hi"}}]})
        self.assertEqual(
            m.parse_chat_response(200, raw),
            {"text": "Hi", "total_tokens": 0},
        )

    def test_non_200_raises_runtime_error(self):
        with self.assertRaises(RuntimeError):
            m.parse_chat_response(429, '{"error": "rate limit"}')

    def test_invalid_json_or_schema_raises_value_error(self):
        with self.assertRaises(ValueError):
            m.parse_chat_response(200, "not-json")
        with self.assertRaises(ValueError):
            m.parse_chat_response(200, '{"choices": []}')


if __name__ == "__main__":
    unittest.main()
