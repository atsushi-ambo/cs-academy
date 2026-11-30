import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ChoosePort(unittest.TestCase):
    def test_first_gap(self):
        self.assertEqual(practice.choose_port({7: ("a", 5), 9: ("b", 6)}, 7, 9), 8)

    def test_last_port(self):
        self.assertEqual(practice.choose_port({65534: ("a", 5)}, 65534, 65535), 65535)

    def test_full(self):
        self.assertEqual(practice.choose_port({10: ("a", 40)}, 10, 10), None)

    def test_empty(self):
        self.assertEqual(practice.choose_port({}, 11, 11), 11)

    def test_allocation_leaves_existing_mappings_alone(self):
        returns = {20: ("inside", 50)}
        self.assertEqual(practice.choose_port(returns, 20, 21), 21)
        self.assertEqual(returns, {20: ("inside", 50)})


class DeliverReply(unittest.TestCase):
    def test_restore(self):
        self.assertEqual(
            practice.deliver_reply((("origin", 443), ("outside", 8)), "outside", {8: ("home", 7)}),
            (("origin", 443), ("home", 7)),
        )

    def test_unknown_port(self):
        self.assertEqual(
            practice.deliver_reply((("origin", 443), ("outside", 7)), "outside", {8: ("home", 7)}),
            None,
        )

    def test_wrong_ip(self):
        self.assertEqual(
            practice.deliver_reply((("origin", 443), ("other", 8)), "outside", {8: ("home", 7)}),
            None,
        )

    def test_empty_table(self):
        self.assertEqual(
            practice.deliver_reply((("origin", 8), ("outside", 8)), "outside", {}), None
        )


class ReusePort(unittest.TestCase):
    def test_match_ip_and_port(self):
        self.assertEqual(practice.reuse_port({8: ("a", 7), 9: ("b", 7)}, ("b", 7)), 9)

    def test_different_port(self):
        self.assertEqual(practice.reuse_port({8: ("a", 7)}, ("a", 8)), None)

    def test_missing_ip(self):
        self.assertEqual(practice.reuse_port({8: ("a", 7)}, ("b", 7)), None)

    def test_empty(self):
        self.assertEqual(practice.reuse_port({}, ("a", 7)), None)


if __name__ == "__main__":
    unittest.main()
