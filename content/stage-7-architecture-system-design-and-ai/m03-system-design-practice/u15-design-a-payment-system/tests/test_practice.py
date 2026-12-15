import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RecordTransfer(unittest.TestCase):
    def test_appends_balanced_entries(self):
        ledger = []
        entries = practice.record_transfer(ledger, "tx1", "buyer", "merchant", 1500)
        self.assertEqual(len(ledger), 2)
        self.assertEqual(entries, ledger)
        self.assertEqual(ledger[0]["delta_cents"], -1500)
        self.assertEqual(ledger[1]["delta_cents"], 1500)

    def test_invalid_inputs(self):
        for args in (
            ([], "", "a", "b", 100),
            ([], "t1", "a", "a", 100),
            ([], "t1", "a", "b", 0),
            ([], "t1", "a", "b", -5),
            ([], "t1", "a", "b", True),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.record_transfer(*args)


class VerifyLedgerBalanced(unittest.TestCase):
    def test_balanced_and_unbalanced(self):
        self.assertTrue(practice.verify_ledger_balanced([]))
        self.assertTrue(
            practice.verify_ledger_balanced([
                {"tx_id": "t1", "delta_cents": -500},
                {"tx_id": "t1", "delta_cents": 500},
            ])
        )
        # Two opposite unbalanced txs should still fail per-tx check
        self.assertFalse(
            practice.verify_ledger_balanced([
                {"tx_id": "t1", "delta_cents": -500},
                {"tx_id": "t2", "delta_cents": 500},
            ])
        )


class ExecuteIdempotentPayment(unittest.TestCase):
    def test_charge_replay_and_mismatch(self):
        store = {}
        r1 = practice.execute_idempotent_payment(store, "k1", 999)
        self.assertEqual(r1, {"key": "k1", "amount_cents": 999, "status": "charged", "replayed": False})
        r2 = practice.execute_idempotent_payment(store, "k1", 999)
        self.assertEqual(r2, {"key": "k1", "amount_cents": 999, "status": "charged", "replayed": True})
        with self.assertRaises(ValueError):
            practice.execute_idempotent_payment(store, "k1", 1000)

    def test_invalid_inputs(self):
        for args in (({}, "", 100), ({}, "k1", 0), ({}, "k1", True)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                practice.execute_idempotent_payment(*args)
