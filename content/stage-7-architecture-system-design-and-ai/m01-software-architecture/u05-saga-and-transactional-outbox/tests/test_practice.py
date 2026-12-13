import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


def make_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE orders (id TEXT PRIMARY KEY, total_cents INTEGER NOT NULL)")
    conn.execute(
        """
        CREATE TABLE outbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aggregate_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            payload TEXT NOT NULL,
            published INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    return conn


class RunOrchestratedSaga(unittest.TestCase):
    def test_commits_all_when_all_succeed(self):
        log = []
        steps = [
            ("reserve", lambda: log.append("reserve") or True, lambda: log.append("unreserve")),
            ("charge", lambda: log.append("charge") or True, lambda: log.append("refund")),
        ]
        res = practice.run_orchestrated_saga(steps)
        self.assertEqual(
            res,
            {"status": "committed", "completed": ["reserve", "charge"], "compensated": [], "failed": None},
        )
        self.assertEqual(log, ["reserve", "charge"])

    def test_compensates_in_reverse_order_on_failure_or_exception(self):
        log = []

        def fail_ship():
            raise RuntimeError("carrier down")

        steps = [
            ("reserve", lambda: log.append("f1") or True, lambda: log.append("c1")),
            ("charge", lambda: log.append("f2") or True, lambda: log.append("c2")),
            ("ship", fail_ship, lambda: log.append("c3")),
        ]
        res = practice.run_orchestrated_saga(steps)
        self.assertEqual(
            res,
            {
                "status": "compensated",
                "completed": ["reserve", "charge"],
                "compensated": ["charge", "reserve"],
                "failed": "ship",
            },
        )
        self.assertEqual(log, ["f1", "f2", "c2", "c1"])


class RecordOrderWithOutbox(unittest.TestCase):
    def test_atomic_insert_and_duplicate_rollback(self):
        conn = make_db()
        self.assertTrue(practice.record_order_with_outbox(conn, "ord-1", 1500, "OrderCreated"))
        self.assertFalse(practice.record_order_with_outbox(conn, "ord-1", 1500, "OrderCreated"))
        orders = conn.execute("SELECT id, total_cents FROM orders").fetchall()
        outbox = conn.execute("SELECT aggregate_id, event_type, published FROM outbox").fetchall()
        self.assertEqual(orders, [("ord-1", 1500)])
        self.assertEqual(outbox, [("ord-1", "OrderCreated", 0)])


class RelayPendingOutbox(unittest.TestCase):
    def test_marks_sent_and_stops_on_failure(self):
        conn = make_db()
        for oid in ("ord-1", "ord-2", "ord-3"):
            conn.execute("INSERT INTO orders VALUES (?, 100)", (oid,))
            conn.execute(
                "INSERT INTO outbox (aggregate_id, event_type, payload, published) VALUES (?, 'OrderCreated', '{}', 0)",
                (oid,),
            )
        conn.commit()

        delivered = []

        def publish(event):
            if event["aggregate_id"] == "ord-2":
                return False
            delivered.append(event["aggregate_id"])
            return True

        sent_ids, failed_id = practice.relay_pending_outbox(conn, publish, 5)
        self.assertEqual(sent_ids, [1])
        self.assertEqual(failed_id, 2)
        self.assertEqual(delivered, ["ord-1"])
        rows = conn.execute("SELECT id, published FROM outbox ORDER BY id").fetchall()
        self.assertEqual(rows, [(1, 1), (2, 0), (3, 0)])

    def test_invalid_limit(self):
        conn = make_db()
        with self.assertRaises(ValueError):
            practice.relay_pending_outbox(conn, lambda e: True, 0)
