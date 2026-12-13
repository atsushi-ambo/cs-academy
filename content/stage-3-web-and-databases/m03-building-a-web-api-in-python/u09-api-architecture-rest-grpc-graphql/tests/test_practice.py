import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class KeysetPaginate(unittest.TestCase):
    def test_paginates_stably_and_sets_next_cursor(self):
        items = [{"id": 3, "name": "c"}, {"id": 1, "name": "a"}, {"id": 2, "name": "b"}, {"id": 4, "name": "d"}]
        p1 = practice.keyset_paginate(items, None, 2)
        self.assertEqual(p1, {"items": [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}], "next_cursor": 2})

        p2 = practice.keyset_paginate(items, p1["next_cursor"], 2)
        self.assertEqual(p2, {"items": [{"id": 3, "name": "c"}, {"id": 4, "name": "d"}], "next_cursor": None})

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            practice.keyset_paginate([], None, 0)


class GatewayRouteAndLimit(unittest.TestCase):
    def test_longest_prefix_and_sliding_window(self):
        routes = {"/": "root", "/api": "api-v1", "/api/v2": "api-v2", "/api/v2/orders": "orders"}
        res1 = practice.gateway_route_and_limit(routes, "/api/v2/orders/42", [5, 12, 18], 20, 10, 3)
        self.assertEqual(res1, {"allowed": True, "service": "orders", "remaining": 0})

        res2 = practice.gateway_route_and_limit(routes, "/api/v2/orders/42", [12, 18, 19], 20, 10, 3)
        self.assertEqual(res2, {"allowed": False, "service": "orders", "remaining": 0})

    def test_boundary_and_unmatched(self):
        self.assertIsNone(practice.gateway_route_and_limit({"/api/v2": "v2"}, "/api/v20/items", [], 10, 5, 2))


class ValidateAndProjectGraphql(unittest.TestCase):
    def test_projects_requested_fields_within_depth(self):
        record = {
            "id": 1,
            "name": "Ada",
            "secret_hash": "omit",
            "profile": {"city": "Tokyo", "internal_note": "omit"},
        }
        query = {"id": True, "profile": {"city": True}}
        self.assertEqual(
            practice.validate_and_project_graphql(query, record, 2),
            {"id": 1, "profile": {"city": "Tokyo"}},
        )

    def test_rejects_query_exceeding_max_depth(self):
        query = {"user": {"posts": {"comments": True}}}
        with self.assertRaisesRegex(ValueError, "query too deep"):
            practice.validate_and_project_graphql(query, {}, 2)
