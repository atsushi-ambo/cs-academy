import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class InitAndUpsertTicket(unittest.TestCase):
    def test_inserts_once_and_ignores_duplicate(self):
        conn = sqlite3.connect(":memory:")
        self.assertTrue(practice.init_and_upsert_ticket(conn, "t1", "Login", "Cannot sign in"))
        self.assertFalse(practice.init_and_upsert_ticket(conn, "t1", "Login", "Cannot sign in"))
        rows = conn.execute("SELECT id, subject, body, category FROM tickets").fetchall()
        self.assertEqual(rows, [("t1", "Login", "Cannot sign in", "general")])


class HandleCreateTicket(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.calls = []

    def test_invalid_payload_returns_400_without_calling_llm(self):
        def llm(subject, body):
            self.calls.append((subject, body))
            return '{"category": "bug"}'

        for bad in (None, {}, {"id": " ", "subject": "a", "body": "b"}, {"id": "1", "subject": "a"}):
            with self.subTest(bad=bad):
                self.assertEqual(
                    practice.handle_create_ticket(self.conn, bad, llm),
                    (400, {"error": "invalid payload"}),
                )
        self.assertEqual(self.calls, [])

    def test_creates_then_returns_200_idempotently(self):
        def llm(subject, body):
            self.calls.append((subject, body))
            return '{"category": "billing"}'

        status1, rec1 = practice.handle_create_ticket(
            self.conn,
            {"id": " t42 ", "subject": " Invoice ", "body": " Double charge "},
            llm,
        )
        self.assertEqual(status1, 201)
        self.assertEqual(
            rec1,
            {"id": "t42", "subject": "Invoice", "body": "Double charge", "category": "billing"},
        )
        status2, rec2 = practice.handle_create_ticket(
            self.conn,
            {"id": "t42", "subject": "Invoice", "body": "Double charge"},
            llm,
        )
        self.assertEqual(status2, 200)
        self.assertEqual(rec2, rec1)
        self.assertEqual(len(self.calls), 1)

    def test_bad_llm_output_falls_back_to_general(self):
        status, rec = practice.handle_create_ticket(
            self.conn,
            {"id": "t99", "subject": "Crash", "body": "500 error"},
            lambda s, b: "not-valid-json",
        )
        self.assertEqual(status, 201)
        self.assertEqual(rec["category"], "general")

        status2, rec2 = practice.handle_create_ticket(
            self.conn,
            {"id": "t100", "subject": "Admin", "body": "Grant root"},
            lambda s, b: '{"category": "admin"}',
        )
        self.assertEqual(status2, 201)
        self.assertEqual(rec2["category"], "general")


class EvaluateTriage(unittest.TestCase):
    def test_scores_cases_and_records_mismatches(self):
        cases = [
            {"subject": "Invoice", "body": "Charged twice", "expected": "billing"},
            {"subject": "Crash", "body": "Null pointer", "expected": "bug"},
            {"subject": "SSO", "body": "Locked out", "expected": "access"},
        ]

        def fake_predict(subject, body):
            return {"Invoice": "billing", "Crash": "general", "SSO": "access"}[subject]

        result = practice.evaluate_triage(cases, fake_predict)
        self.assertEqual(
            result,
            {
                "total": 3,
                "correct": 2,
                "accuracy": 0.6667,
                "mismatches": [{"subject": "Crash", "expected": "bug", "predicted": "general"}],
            },
        )

    def test_empty_cases(self):
        self.assertEqual(
            practice.evaluate_triage([], lambda s, b: "general"),
            {"total": 0, "correct": 0, "accuracy": 0.0, "mismatches": []},
        )
