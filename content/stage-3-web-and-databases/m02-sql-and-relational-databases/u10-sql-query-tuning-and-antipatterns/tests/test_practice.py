import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FindOrdersInMonthSargable(unittest.TestCase):
    def test_sargable_range_and_december_rollover(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, total_cents INT NOT NULL)")
        conn.execute("CREATE INDEX idx_orders_created ON orders(created_at)")
        conn.executemany(
            "INSERT INTO orders VALUES (?, ?, ?)",
            [
                (1, "2026-11-30", 100),
                (2, "2026-12-01", 250),
                (3, "2026-12-31", 400),
                (4, "2027-01-01", 900),
            ],
        )
        rows = practice.find_orders_in_month_sargable(conn, "2026-12")
        self.assertEqual(rows, [(2, 250), (3, 400)])

        plan = conn.execute(
            "EXPLAIN QUERY PLAN SELECT id, total_cents FROM orders WHERE created_at >= ? AND created_at < ? ORDER BY id",
            ("2026-12-01", "2027-01-01"),
        ).fetchall()
        self.assertTrue(plan[0][3].startswith("SEARCH"))

    def test_invalid_month_raises(self):
        conn = sqlite3.connect(":memory:")
        with self.assertRaises(ValueError):
            practice.find_orders_in_month_sargable(conn, "2026-13")


class BatchCustomerTotals(unittest.TestCase):
    def test_batches_totals_and_handles_missing_or_empty(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE orders (id INT PRIMARY KEY, customer_id INT NOT NULL, total_cents INT NOT NULL)")
        conn.executemany(
            "INSERT INTO orders VALUES (?, ?, ?)",
            [(1, 10, 300), (2, 10, 450), (3, 20, 120), (4, 99, 999)],
        )
        self.assertEqual(practice.batch_customer_totals(conn, [10, 20, 30]), {10: 750, 20: 120, 30: 0})
        self.assertEqual(practice.batch_customer_totals(conn, []), {})


class MigrateEavToTyped(unittest.TestCase):
    def make_eav_db(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE product_eav (entity_id INT, attr_name TEXT, attr_value TEXT)")
        conn.execute(
            "CREATE TABLE products (id INT PRIMARY KEY, sku TEXT NOT NULL, price_cents INT NOT NULL, in_stock INT NOT NULL)"
        )
        return conn

    def test_migrates_valid_rows_with_default_stock(self):
        conn = self.make_eav_db()
        conn.executemany(
            "INSERT INTO product_eav VALUES (?, ?, ?)",
            [
                (1, "sku", "SKU-1"),
                (1, "price_cents", "1999"),
                (1, "in_stock", "true"),
                (2, "sku", "SKU-2"),
                (2, "price_cents", "500"),
            ],
        )
        self.assertEqual(practice.migrate_eav_to_typed(conn), 2)
        rows = conn.execute("SELECT id, sku, price_cents, in_stock FROM products ORDER BY id").fetchall()
        self.assertEqual(rows, [(1, "SKU-1", 1999, 1), (2, "SKU-2", 500, 0)])

    def test_rejects_invalid_or_missing_attributes(self):
        conn = self.make_eav_db()
        conn.executemany(
            "INSERT INTO product_eav VALUES (?, ?, ?)",
            [(1, "sku", "SKU-1"), (1, "price_cents", "-10")],
        )
        with self.assertRaises(ValueError):
            practice.migrate_eav_to_typed(conn)
