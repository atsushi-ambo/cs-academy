import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class LookupRecord(unittest.TestCase):
    def test_type_found(self):
        self.assertEqual(
            practice.lookup_record({"x.": {"A": "192.0.2.1", "AAAA": "2001:db8::1"}}, "x.", "AAAA"),
            ("ANSWER", "2001:db8::1"),
        )

    def test_type_missing(self):
        self.assertEqual(
            practice.lookup_record({"x.": {"A": "192.0.2.1"}}, "x.", "AAAA"), ("NODATA", None)
        )

    def test_name_missing(self):
        self.assertEqual(
            practice.lookup_record({"x.": {"A": "192.0.2.1"}}, "y.", "A"), ("NXDOMAIN", None)
        )

    def test_empty_types(self):
        self.assertEqual(practice.lookup_record({"x.": {}}, "x.", "A"), ("NODATA", None))


class CacheAnswer(unittest.TestCase):
    def test_valid_type(self):
        self.assertEqual(
            practice.cache_answer(
                {("x.", "A"): ("v4", 10), ("x.", "AAAA"): ("v6", 5)}, "x.", "AAAA", 4
            ),
            "v6",
        )

    def test_exact_expiry(self):
        self.assertEqual(practice.cache_answer({("x.", "A"): ("v4", 10)}, "x.", "A", 10), None)

    def test_wrong_type(self):
        self.assertEqual(practice.cache_answer({("x.", "A"): ("v4", 10)}, "x.", "AAAA", 3), None)

    def test_empty(self):
        self.assertEqual(practice.cache_answer({}, "x.", "A", 0), None)

    def test_cache_lookup_does_not_refresh_expiry(self):
        cache = {("desk.", "A"): ("192.0.2.40", 4)}
        self.assertEqual(practice.cache_answer(cache, "desk.", "A", 3), "192.0.2.40")
        self.assertEqual(cache, {("desk.", "A"): ("192.0.2.40", 4)})


class ResolveAlias(unittest.TestCase):
    def test_direct_without_jumps(self):
        self.assertEqual(practice.resolve_alias({}, {"b.": "192.0.2.1"}, "b.", 0), "192.0.2.1")

    def test_at_limit(self):
        self.assertEqual(
            practice.resolve_alias({"a.": "b.", "b.": "c."}, {"c.": "192.0.2.1"}, "a.", 2),
            "192.0.2.1",
        )

    def test_over_limit(self):
        self.assertEqual(
            practice.resolve_alias({"a.": "b.", "b.": "c."}, {"c.": "192.0.2.1"}, "a.", 1), None
        )

    def test_cycle(self):
        self.assertEqual(practice.resolve_alias({"a.": "b.", "b.": "a."}, {}, "a.", 3), None)

    def test_dead_end(self):
        self.assertEqual(practice.resolve_alias({"a.": "b."}, {}, "a.", 3), None)


if __name__ == "__main__":
    unittest.main()
