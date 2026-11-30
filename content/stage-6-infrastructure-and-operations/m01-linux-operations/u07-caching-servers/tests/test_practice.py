import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CacheTtl(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(practice.cache_ttl({}, "tea", 25), -2)

    def test_no_limit(self):
        self.assertEqual(practice.cache_ttl({"tea": (0, None)}, "tea", 25), -1)

    def test_boundary_and_unchanged(self):
        cache = {"tea": (0, 25), "rice": (3, 40)}
        self.assertEqual(practice.cache_ttl(cache, "tea", 24), 1)
        self.assertEqual(practice.cache_ttl(cache, "tea", 25), -2)
        self.assertEqual(practice.cache_ttl(cache, "tea", 26), -2)
        self.assertEqual(cache, {"tea": (0, 25), "rice": (3, 40)})


class FetchPrice(unittest.TestCase):
    def test_hit_preserves_deadline(self):
        cache = {"tea": (0, 10)}
        self.assertEqual(practice.fetch_price({"tea": 9}, cache, "tea", 9, 2), (0, "cache"))
        self.assertEqual(cache, {"tea": (0, 10)})

    def test_hit_without_deadline(self):
        cache = {"tea": (4, None)}
        self.assertEqual(practice.fetch_price({}, cache, "tea", 50, 2), (4, "cache"))
        self.assertEqual(cache, {"tea": (4, None)})

    def test_miss_fills_with_zero(self):
        origin = {"tea": 0}
        cache = {"rice": (3, 30)}
        self.assertEqual(practice.fetch_price(origin, cache, "tea", 10, 5), (0, "origin"))
        self.assertEqual(cache, {"tea": (0, 15), "rice": (3, 30)})
        self.assertEqual(origin, {"tea": 0})

    def test_expired_refreshes_at_boundary(self):
        cache = {"tea": (8, 10)}
        self.assertEqual(practice.fetch_price({"tea": 5}, cache, "tea", 10, 6), (5, "origin"))
        self.assertEqual(cache, {"tea": (5, 16)})

    def test_missing_origin_clears_expired_copy(self):
        cache = {"tea": (8, 10), "rice": (3, 30)}
        self.assertEqual(practice.fetch_price({}, cache, "tea", 12, 6), (None, "missing"))
        self.assertEqual(cache, {"rice": (3, 30)})
        self.assertEqual(practice.fetch_price({}, cache, "tea", 12, 6), (None, "missing"))


class ChangePrice(unittest.TestCase):
    def test_write_before_invalidation(self):
        origin = {"tea": 4}

        class ObserveRemoval(dict):
            def pop(self, key, *args):
                assert origin[key] == 5
                return super().pop(key, *args)

            def __delitem__(self, key):
                assert origin[key] == 5
                super().__delitem__(key)

        cache = ObserveRemoval(tea=(4, 10), rice=(7, None))
        self.assertIsNone(practice.change_price(origin, cache, "tea", 5))
        self.assertEqual(origin, {"tea": 5})
        self.assertEqual(cache, {"rice": (7, None)})

    def test_missing_and_same_value_retry(self):
        origin = {"rice": 3}
        cache = {}
        self.assertIsNone(practice.change_price(origin, cache, "tea", 0))
        self.assertIsNone(practice.change_price(origin, cache, "tea", 0))
        self.assertEqual(origin, {"tea": 0, "rice": 3})
        self.assertEqual(cache, {})

    def test_same_value_still_invalidates(self):
        origin = {"tea": 4}
        cache = {"tea": (8, 30)}
        practice.change_price(origin, cache, "tea", 4)
        self.assertEqual(cache, {})
