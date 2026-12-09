import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CacheAsideGet(unittest.TestCase):
    def test_miss_populates_cache_and_subsequent_read_hits(self):
        cache = {}
        db = {"u1": "alice"}
        self.assertEqual(practice.cache_aside_get(cache, db, "u1", 100, 30), ("alice", False))
        self.assertEqual(cache["u1"], ("alice", 130))
        self.assertEqual(practice.cache_aside_get(cache, db, "u1", 129, 30), ("alice", True))

    def test_expired_entry_reloads_from_db(self):
        cache = {"u1": ("old", 100)}
        db = {"u1": "new"}
        self.assertEqual(practice.cache_aside_get(cache, db, "u1", 100, 50), ("new", False))
        self.assertEqual(cache["u1"], ("new", 150))

    def test_missing_in_db_evicts_expired_entry(self):
        cache = {"gone": ("stale", 50)}
        db = {}
        self.assertEqual(practice.cache_aside_get(cache, db, "gone", 50, 30), (None, False))
        self.assertNotIn("gone", cache)


class WriteThrough(unittest.TestCase):
    def test_updates_both_db_and_cache(self):
        cache = {}
        db = {}
        result = practice.write_through(cache, db, "p1", "ok", 10, 60)
        self.assertEqual(result, "ok")
        self.assertEqual(db["p1"], "ok")
        self.assertEqual(cache["p1"], ("ok", 70))


class ParseCacheControl(unittest.TestCase):
    def test_public_with_max_age_is_cacheable(self):
        self.assertEqual(
            practice.parse_cache_control("Public, max-age=300"),
            {"cacheable_by_cdn": True, "max_age": 300},
        )

    def test_private_and_no_store_disable_cdn_caching(self):
        self.assertEqual(
            practice.parse_cache_control("private, max-age=60"),
            {"cacheable_by_cdn": False, "max_age": 60},
        )
        self.assertEqual(
            practice.parse_cache_control("public, no-store, max-age=120"),
            {"cacheable_by_cdn": False, "max_age": 120},
        )

    def test_missing_or_zero_max_age_not_cacheable(self):
        self.assertEqual(
            practice.parse_cache_control("public, max-age=0"),
            {"cacheable_by_cdn": False, "max_age": 0},
        )
        self.assertEqual(
            practice.parse_cache_control(""),
            {"cacheable_by_cdn": False, "max_age": 0},
        )
