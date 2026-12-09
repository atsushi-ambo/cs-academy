import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class EncodeBase62(unittest.TestCase):
    def test_zero_and_known_values(self):
        self.assertEqual(practice.encode_base62(0), "0")
        self.assertEqual(practice.encode_base62(9), "9")
        self.assertEqual(practice.encode_base62(10), "a")
        self.assertEqual(practice.encode_base62(36), "A")
        self.assertEqual(practice.encode_base62(61), "Z")
        self.assertEqual(practice.encode_base62(62), "10")
        self.assertEqual(practice.encode_base62(125), "21")

    def test_invalid_inputs_raise(self):
        for bad in (-1, -100, True, False, 1.5, "10", None):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.encode_base62(bad)


class DecodeBase62(unittest.TestCase):
    def test_known_codes(self):
        self.assertEqual(practice.decode_base62("0"), 0)
        self.assertEqual(practice.decode_base62("Z"), 61)
        self.assertEqual(practice.decode_base62("10"), 62)
        self.assertEqual(practice.decode_base62("1a"), 72)
        self.assertEqual(practice.decode_base62("21"), 125)

    def test_invalid_codes_raise(self):
        for bad in ("", "abc-1", "a b", "10!", None, 123):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                practice.decode_base62(bad)


class ResolveShortCode(unittest.TestCase):
    def test_cache_hit_skips_db(self):
        cache = {"a1": "https://cached.example"}
        db = {"a1": "https://db.example"}
        result = practice.resolve_short_code("a1", cache, db)
        self.assertEqual(result, {"url": "https://cached.example", "source": "cache"})
        self.assertEqual(db, {"a1": "https://db.example"})

    def test_db_hit_populates_cache(self):
        cache = {}
        db = {"b2": "https://example.com/page"}
        result = practice.resolve_short_code("b2", cache, db)
        self.assertEqual(result, {"url": "https://example.com/page", "source": "db"})
        self.assertEqual(cache, {"b2": "https://example.com/page"})

    def test_miss_returns_none_without_mutating(self):
        cache = {}
        db = {"b2": "https://example.com/page"}
        self.assertIsNone(practice.resolve_short_code("missing", cache, db))
        self.assertEqual(cache, {})
        self.assertEqual(db, {"b2": "https://example.com/page"})
