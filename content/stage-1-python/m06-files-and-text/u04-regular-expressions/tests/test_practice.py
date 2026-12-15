import importlib.util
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


class ExtractIpv4s(unittest.TestCase):
    def test_extracts_valid_only(self):
        text = "from 10.0.0.5 to 192.168.1.255; invalid 256.0.0.1 and 999.1.2.3"
        self.assertEqual(m.extract_ipv4s(text), ["10.0.0.5", "192.168.1.255"])

    def test_no_matches(self):
        self.assertEqual(m.extract_ipv4s("no ips here 1.2.3"), [])


class RedactTokens(unittest.TestCase):
    def test_multiple_tokens(self):
        text = "a token=abc-123_x b token=Z9 ok"
        self.assertEqual(
            m.redact_tokens(text),
            "a token=[REDACTED] b token=[REDACTED] ok",
        )

    def test_no_tokens(self):
        self.assertEqual(m.redact_tokens("status=200 ok"), "status=200 ok")


class ParseRequestLine(unittest.TestCase):
    def test_valid_lines(self):
        self.assertEqual(
            m.parse_request_line("GET /health HTTP/1.1"),
            ("GET", "/health", "1.1"),
        )
        self.assertEqual(
            m.parse_request_line("  POST /v1/chat HTTP/2.0  "),
            ("POST", "/v1/chat", "2.0"),
        )

    def test_invalid_lines(self):
        self.assertIsNone(m.parse_request_line("get /health HTTP/1.1"))
        self.assertIsNone(m.parse_request_line("GET health HTTP/1.1"))
        self.assertIsNone(m.parse_request_line("GET /health HTTP/1.1 extra"))


if __name__ == "__main__":
    unittest.main()
