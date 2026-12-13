import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


def make_accounts_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER NOT NULL)")
    conn.executemany("INSERT INTO accounts VALUES (?, ?)", [(1, 100), (2, 50)])
    conn.commit()
    return conn


class TransferFunds(unittest.TestCase):
    def test_valid_transfer(self):
        conn = make_accounts_db()
        practice.transfer_funds(conn, 1, 2, 40)
        rows = conn.execute("SELECT id, balance FROM accounts ORDER BY id").fetchall()
        self.assertEqual(rows, [(1, 60), (2, 90)])

    def test_rolls_back_on_missing_destination(self):
        conn = make_accounts_db()
        with self.assertRaises(ValueError):
            practice.transfer_funds(conn, 1, 999, 40)
        rows = conn.execute("SELECT id, balance FROM accounts ORDER BY id").fetchall()
        self.assertEqual(rows, [(1, 100), (2, 50)])

    def test_rejects_insufficient_or_non_positive(self):
        conn = make_accounts_db()
        with self.assertRaises(ValueError):
            practice.transfer_funds(conn, 1, 2, 200)
        with self.assertRaises(ValueError):
            practice.transfer_funds(conn, 1, 2, 0)
        rows = conn.execute("SELECT id, balance FROM accounts ORDER BY id").fetchall()
        self.assertEqual(rows, [(1, 100), (2, 50)])


class WithdrawIfEnough(unittest.TestCase):
    def test_succeeds_and_fails_atomically(self):
        conn = make_accounts_db()
        self.assertTrue(practice.withdraw_if_enough(conn, 1, 70))
        self.assertFalse(practice.withdraw_if_enough(conn, 1, 50))
        bal = conn.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0]
        self.assertEqual(bal, 30)


class BatchInsertAtomic(unittest.TestCase):
    def test_commits_all_or_none(self):
        conn = sqlite3.connect(":memory:")
        conn.execute(
            "CREATE TABLE ledger (name TEXT UNIQUE NOT NULL, amount INTEGER CHECK (amount > 0))"
        )
        conn.commit()
        self.assertTrue(practice.batch_insert_atomic(conn, [("a", 10), ("b", 20)]))
        self.assertFalse(practice.batch_insert_atomic(conn, [("c", 30), ("d", -5)]))
        names = [r[0] for r in conn.execute("SELECT name FROM ledger ORDER BY name").fetchall()]
        self.assertEqual(names, ["a", "b"])


if __name__ == "__main__":
    unittest.main()
