import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FindBoundaryViolations(unittest.TestCase):
    def test_flags_private_and_undeclared_cross_module_calls(self):
        edges = [
            ("orders.checkout", "orders._calc_tax"),
            ("orders.checkout", "inventory.reserve"),
            ("orders.checkout", "inventory._stock"),
            ("orders.checkout", "billing.charge"),
            ("billing.refund", "orders.lookup"),
        ]
        allowed = {"orders": ["inventory"], "billing": []}
        self.assertEqual(
            practice.find_boundary_violations(edges, allowed),
            [
                ("orders.checkout", "inventory._stock"),
                ("orders.checkout", "billing.charge"),
                ("billing.refund", "orders.lookup"),
            ],
        )
        self.assertEqual(allowed, {"orders": ["inventory"], "billing": []})

    def test_empty_edges(self):
        self.assertEqual(practice.find_boundary_violations([], {}), [])


class FanoutLatencyMs(unittest.TestCase):
    def test_sequential_and_parallel_modes(self):
        times = [20, 50, 30]
        self.assertEqual(practice.fanout_latency_ms(times, "sequential", overhead_ms=5), 115)
        self.assertEqual(practice.fanout_latency_ms(times, "parallel", overhead_ms=5), 55)
        self.assertEqual(practice.fanout_latency_ms(times, "parallel"), 50)
        self.assertEqual(times, [20, 50, 30])

    def test_empty_and_invalid_mode(self):
        self.assertEqual(practice.fanout_latency_ms([], "parallel", overhead_ms=10), 0)
        self.assertEqual(practice.fanout_latency_ms([], "sequential", overhead_ms=10), 0)
        with self.assertRaisesRegex(ValueError, "^invalid mode$"):
            practice.fanout_latency_ms([10], "batch")


class StranglerRoute(unittest.TestCase):
    def test_longest_prefix_and_boundary_safety(self):
        routes = {"/orders": "orders-svc", "/orders/export": "export-svc", "/billing": "billing-svc"}
        self.assertEqual(practice.strangler_route("/orders", routes), "orders-svc")
        self.assertEqual(practice.strangler_route("/orders/42", routes), "orders-svc")
        self.assertEqual(practice.strangler_route("/orders/export/csv", routes), "export-svc")
        self.assertEqual(practice.strangler_route("/orders-legacy", routes), "monolith")
        self.assertEqual(practice.strangler_route("/users/7", routes, default="legacy"), "legacy")
        self.assertEqual(
            routes,
            {"/orders": "orders-svc", "/orders/export": "export-svc", "/billing": "billing-svc"},
        )

    def test_empty_routes(self):
        self.assertEqual(practice.strangler_route("/orders", {}), "monolith")


class DetectCycles(unittest.TestCase):
    def test_acyclic_and_diamond_graphs(self):
        diamond = {"api": ["orders", "auth"], "orders": ["db"], "auth": ["db"], "db": []}
        self.assertFalse(practice.detect_cycles(diamond))
        self.assertFalse(practice.detect_cycles({}))
        self.assertEqual(diamond, {"api": ["orders", "auth"], "orders": ["db"], "auth": ["db"], "db": []})

    def test_cycles_self_loops_and_disconnected_components(self):
        self.assertTrue(practice.detect_cycles({"a": ["b"], "b": ["c"], "c": ["a"]}))
        self.assertTrue(practice.detect_cycles({"a": ["a"]}))
        disconnected = {"ok1": ["ok2"], "ok2": [], "x": ["y"], "y": ["x"]}
        self.assertTrue(practice.detect_cycles(disconnected))
