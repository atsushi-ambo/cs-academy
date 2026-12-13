import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class StatusClass(unittest.TestCase):
    def test_standard_families(self):
        self.assertEqual(practice.status_class(200), "2xx")
        self.assertEqual(practice.status_class(204), "2xx")
        self.assertEqual(practice.status_class(301), "3xx")
        self.assertEqual(practice.status_class(404), "4xx")
        self.assertEqual(practice.status_class(503), "5xx")

    def test_other_codes(self):
        self.assertEqual(practice.status_class(100), "other")
        self.assertEqual(practice.status_class(600), "other")


class ParseCookieHeader(unittest.TestCase):
    def test_multiple_cookies(self):
        self.assertEqual(
            practice.parse_cookie_header("session=abc123; theme=dark"),
            {"session": "abc123", "theme": "dark"},
        )

    def test_value_with_equals_and_blanks(self):
        self.assertEqual(
            practice.parse_cookie_header(" token=a=b== ; ; lang=en "),
            {"token": "a=b==", "lang": "en"},
        )
        self.assertEqual(practice.parse_cookie_header(""), {})


class BuildSetCookie(unittest.TestCase):
    def test_default_flags(self):
        self.assertEqual(
            practice.build_set_cookie("sid", "xyz"),
            "sid=xyz; HttpOnly; Secure",
        )

    def test_optional_max_age_and_flags(self):
        self.assertEqual(
            practice.build_set_cookie("theme", "dark", http_only=False, secure=False, max_age=3600),
            "theme=dark; Max-Age=3600",
        )
        self.assertEqual(
            practice.build_set_cookie("sid", "abc", http_only=True, secure=True, max_age=600),
            "sid=abc; Max-Age=600; HttpOnly; Secure",
        )


if __name__ == "__main__":
    unittest.main()
