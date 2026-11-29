import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RequestParts(unittest.TestCase):
    def test_get_and_query(self):
        self.assertEqual(practice.request_parts("GET /ready?zone=east HTTP/1.1"),
                         ["GET", "/ready?zone=east", "HTTP/1.1"])

    def test_other_method_and_root(self):
        self.assertEqual(practice.request_parts("POST / HTTP/1.1"), ["POST", "/", "HTTP/1.1"])
        self.assertEqual(practice.request_parts("HEAD /icons/a.svg HTTP/1.0"),
                         ["HEAD", "/icons/a.svg", "HTTP/1.0"])


class HeaderValue(unittest.TestCase):
    def test_first_match_and_colon(self):
        lines = ["Server: demo", "X-TIME: 08:15  ", "x-time: 11:45"]
        self.assertEqual(practice.header_value(lines, "x-time"), "08:15")
        self.assertEqual(lines, ["Server: demo", "X-TIME: 08:15  ", "x-time: 11:45"])

    def test_missing_and_empty_value(self):
        self.assertIsNone(practice.header_value([], "Host"))
        self.assertIsNone(practice.header_value(["X-Host: demo"], "Host"))
        self.assertEqual(practice.header_value(["X-State: "], "X-state"), "")


class ResponseSummary(unittest.TestCase):
    def test_body_keeps_whitespace(self):
        sample = "HTTP/1.1 404 Not Found\r\nServer: demo\r\n\r\nfirst\r\n\r\nsecond "
        self.assertEqual(practice.response_summary(sample), (404, "first\r\n\r\nsecond "))

    def test_empty_body_and_optional_headers(self):
        self.assertEqual(practice.response_summary("HTTP/1.1 204 No Content\r\n\r\n"), (204, ""))
        self.assertEqual(practice.response_summary("HTTP/1.0 200 OK\r\n\r\nready"), (200, "ready"))
        self.assertEqual(practice.response_summary("HTTP/1.1 200\r\n\r\nok"), (200, "ok"))


if __name__ == "__main__":
    unittest.main()
