import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FindUserByEmail(unittest.TestCase):
    def test_exact_match_and_injection_blocked(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE users (id INT, email TEXT)")
        conn.executemany(
            "INSERT INTO users VALUES (?, ?)",
            [(1, "ada@example.com"), (2, "admin@example.com")],
        )
        self.assertEqual(practice.find_user_by_email(conn, "ada@example.com"), (1, "ada@example.com"))
        self.assertIsNone(practice.find_user_by_email(conn, "' OR '1'='1"))


class ListProductsSorted(unittest.TestCase):
    def test_allowlisted_sort_and_rejects_bad_input(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE products (name TEXT, price INT)")
        conn.executemany(
            "INSERT INTO products VALUES (?, ?)",
            [("Pen", 200), ("Book", 1500), ("Cup", 500)],
        )
        self.assertEqual(
            practice.list_products_sorted(conn, "price", "desc"),
            [("Book", 1500), ("Cup", 500), ("Pen", 200)],
        )
        self.assertEqual(
            practice.list_products_sorted(conn, "name", "asc"),
            [("Book", 1500), ("Cup", 500), ("Pen", 200)],
        )
        with self.assertRaises(ValueError):
            practice.list_products_sorted(conn, "name; DROP TABLE products--", "asc")
        with self.assertRaises(ValueError):
            practice.list_products_sorted(conn, "name", "sideways")


class FindUsersByIds(unittest.TestCase):
    def test_non_empty_and_empty_ids(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE users (id INT, name TEXT)")
        conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "Ada"), (2, "Bob"), (3, "Cleo")])
        self.assertEqual(practice.find_users_by_ids(conn, [3, 1]), [(1, "Ada"), (3, "Cleo")])
        self.assertEqual(practice.find_users_by_ids(conn, []), [])


if __name__ == "__main__":
    unittest.main()
