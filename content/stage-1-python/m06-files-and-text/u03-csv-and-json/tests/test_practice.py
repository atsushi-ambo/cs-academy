import csv
import json
import sys
import unittest
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class ReadQuantities(unittest.TestCase):
    def test_empty_and_header_only(self):
        self.assertEqual(practice.read_quantities(""), [])
        self.assertEqual(practice.read_quantities("item,qty\n"), [])

    def test_order_and_quoted_fields(self):
        self.assertEqual(practice.read_quantities('qty,item\r\n03,"nut, brass"'), [3])
        self.assertEqual(practice.read_quantities('item,qty\n"x\ny",0\nbolt,7\nbolt,7'), [0, 7, 7])


class WriteStockCsv(unittest.TestCase):
    def read_rows(self, text):
        with StringIO(text, newline="") as file:
            return list(csv.reader(file))

    def test_empty(self):
        self.assertEqual(self.read_rows(practice.write_stock_csv([])), [["item", "qty"]])

    def test_round_trip_and_keep_input(self):
        original = [('5" bolt, long', 2), ("box\r\nblue", 0), ('5" bolt, long', 2)]
        rows = original.copy()
        actual = self.read_rows(practice.write_stock_csv(rows))
        self.assertEqual(actual, [["item", "qty"], ['5" bolt, long', "2"],
                                  ["box\r\nblue", "0"], ['5" bolt, long', "2"]])
        self.assertEqual(rows, original)


class InventoryToJson(unittest.TestCase):
    def check_export(self, text, expected):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "stock.csv"
            target = Path(folder) / "stock.json"
            source.write_bytes(text.encode("utf-8"))
            target.write_text("old", encoding="utf-8")
            practice.inventory_to_json(source, target)
            actual = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(actual, expected)
            for row in actual:
                self.assertIs(type(row["qty"]), int)
            self.assertEqual(source.read_bytes(), text.encode("utf-8"))

    def test_empty_and_header_only(self):
        self.check_export("", [])
        self.check_export("item,qty\r\n", [])

    def test_one_row(self):
        self.check_export('qty,item\r\n"02","ねじ, 小"', [{"item": "ねじ, 小", "qty": 2}])

    def test_keeps_duplicates_and_data_order(self):
        self.check_export('item,qty\r\nbolt,4\r\n"line\r\nend",0\r\nbolt,3',
                          [{"item": "bolt", "qty": 4}, {"item": "line\r\nend", "qty": 0},
                           {"item": "bolt", "qty": 3}])


if __name__ == "__main__":
    unittest.main()
