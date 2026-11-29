import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class CounterTest(unittest.TestCase):
    def test_starts_at_given_count(self):
        counter = practice.Counter(3)
        self.assertEqual(counter.count, 3)
        self.assertEqual(counter.add(-1), 2)
        self.assertEqual(counter.count, 2)

    def test_updates_one_counter_only(self):
        left = practice.Counter(0)
        right = practice.Counter(4)
        self.assertEqual(left.add(0), 0)
        self.assertEqual(left.add(3), 3)
        self.assertEqual(left.add(3), 6)
        self.assertEqual(right.count, 4)


class BinTest(unittest.TestCase):
    def test_representation(self):
        box = practice.Bin("west", 2)
        self.assertEqual(box.label, "west")
        self.assertEqual(box.count, 2)
        self.assertEqual(repr(box), "Bin('west', 2)")

    def test_uses_current_attributes_and_quotes(self):
        box = practice.Bin("", 0)
        self.assertEqual(repr(box), "Bin('', 0)")
        box.label = 'ab\nc"d'
        box.count = -1
        self.assertEqual(repr(box), "Bin(" + repr(box.label) + ", -1)")


class InventoryTest(unittest.TestCase):
    def test_empty_and_first_item(self):
        stock = practice.Inventory({})
        self.assertEqual(stock.quantity("nut"), 0)
        self.assertEqual(stock.distinct_items(), 0)
        self.assertEqual(stock.add("nut", 2), 2)
        self.assertEqual(stock.quantity("nut"), 2)
        self.assertEqual(stock.distinct_items(), 1)

    def test_existing_zero_and_repeated_names(self):
        stock = practice.Inventory({"nut": 2, "bolt": 0})
        self.assertEqual(stock.distinct_items(), 2)
        self.assertEqual(stock.quantity("bolt"), 0)
        self.assertEqual(stock.add("nut", 3), 5)
        self.assertEqual(stock.add("nut", 3), 8)
        self.assertEqual(stock.distinct_items(), 2)

    def test_stocks_own_their_data(self):
        start = {"nut": 2}
        left = practice.Inventory(start)
        right = practice.Inventory(start)
        left.add("nut", 3)
        self.assertEqual(start, {"nut": 2})
        start["nut"] = 100
        self.assertEqual(left.quantity("nut"), 5)
        self.assertEqual(right.quantity("nut"), 2)


if __name__ == "__main__":
    unittest.main()
