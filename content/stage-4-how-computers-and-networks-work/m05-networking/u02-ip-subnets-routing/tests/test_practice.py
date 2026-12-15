import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SameSubnet(unittest.TestCase):
    def test_subnet_membership(self):
        self.assertTrue(practice.same_subnet("192.168.1.10", "192.168.1.250", 24))
        self.assertFalse(practice.same_subnet("192.168.1.10", "192.168.2.10", 24))
        self.assertTrue(practice.same_subnet("10.0.1.1", "10.0.1.62", 26))
        self.assertFalse(practice.same_subnet("10.0.1.1", "10.0.1.65", 26))
        self.assertTrue(practice.same_subnet("1.2.3.4", "200.1.1.1", 0))


class RouteLookup(unittest.TestCase):
    def test_longest_prefix_match(self):
        routes = [
            ("0.0.0.0/0", "gw-default"),
            ("10.0.0.0/8", "gw-corp"),
            ("10.0.5.0/24", "gw-lab"),
            ("10.0.5.9/32", "gw-host"),
        ]
        self.assertEqual(practice.route_lookup(routes, "10.0.5.9"), "gw-host")
        self.assertEqual(practice.route_lookup(routes, "10.0.5.42"), "gw-lab")
        self.assertEqual(practice.route_lookup(routes, "10.9.0.1"), "gw-corp")
        self.assertEqual(practice.route_lookup(routes, "8.8.8.8"), "gw-default")

    def test_no_matching_route(self):
        routes = [("192.168.1.0/24", "eth0")]
        self.assertIsNone(practice.route_lookup(routes, "10.0.0.1"))
