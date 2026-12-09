import importlib.util
import os
import pathlib
import unittest

UNIT_DIR = pathlib.Path(__file__).resolve().parent.parent
TARGET = os.environ.get("CS_ACADEMY_TARGET", "exercises")
if TARGET not in {"exercises", "solutions"}:
    raise SystemExit("CS_ACADEMY_TARGET must be 'exercises' or 'solutions'")

_spec = importlib.util.spec_from_file_location(
    "practice", UNIT_DIR / TARGET / "practice.py"
)
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)


class MinMaxPair(unittest.TestCase):
    def test_normal(self):
        result = m.min_max_pair([8, 3, 12, 5])
        self.assertIsInstance(result, tuple)
        self.assertEqual(result, (3, 12))

    def test_single_item(self):
        self.assertEqual(m.min_max_pair([7]), (7, 7))

    def test_negative_values(self):
        self.assertEqual(m.min_max_pair([-10, -2, -30]), (-30, -2))

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            m.min_max_pair([])

    def test_does_not_mutate_input(self):
        data = [4, 1, 9]
        m.min_max_pair(data)
        self.assertEqual(data, [4, 1, 9])


class HeadAndRest(unittest.TestCase):
    def test_multiple_items(self):
        result = m.head_and_rest(["web01", "web02", "db01"])
        self.assertIsInstance(result, tuple)
        self.assertEqual(result, ("web01", ["web02", "db01"]))

    def test_single_item(self):
        self.assertEqual(m.head_and_rest(["only"]), ("only", []))

    def test_tuple_input(self):
        self.assertEqual(m.head_and_rest((10, 20, 30)), (10, [20, 30]))

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            m.head_and_rest([])

    def test_does_not_mutate_input(self):
        data = ["a", "b", "c"]
        head, rest = m.head_and_rest(data)
        rest.append("d")
        self.assertEqual(data, ["a", "b", "c"])
        self.assertEqual(head, "a")


class BuildPortMap(unittest.TestCase):
    def test_normal(self):
        records = [("web01", 80, "http"), ("web01", 443, "https"), ("db01", 5432, "postgres")]
        self.assertEqual(
            m.build_port_map(records),
            {("web01", 80): "http", ("web01", 443): "https", ("db01", 5432): "postgres"},
        )

    def test_empty(self):
        self.assertEqual(m.build_port_map([]), {})

    def test_latest_wins_on_same_key(self):
        records = [("web01", 80, "http"), ("web01", 80, "redirect")]
        self.assertEqual(m.build_port_map(records), {("web01", 80): "redirect"})


if __name__ == "__main__":
    unittest.main()
