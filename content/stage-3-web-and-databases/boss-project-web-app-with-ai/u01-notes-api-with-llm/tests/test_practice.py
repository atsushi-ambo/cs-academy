import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class InitNotesDb(unittest.TestCase):
    def test_creates_table_idempotently(self):
        conn = sqlite3.connect(":memory:")
        practice.init_notes_db(conn)
        practice.init_notes_db(conn)
        conn.execute("INSERT INTO notes (title, body, summary) VALUES (?, ?, ?)", ("T", "B", None))
        row = conn.execute("SELECT id, title, body, summary FROM notes").fetchone()
        self.assertEqual(row, (1, "T", "B", None))


class CreateAndSummarizeNote(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute(
            "CREATE TABLE notes (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, body TEXT NOT NULL, summary TEXT)"
        )
        self.conn.commit()

    def test_valid_note_persisted_and_summarized(self):
        status, data = practice.create_and_summarize_note(
            self.conn,
            {"title": "  HTTP ", "body": "Status codes and headers."},
            lambda t, b: f"TLDR: {t}",
        )
        self.assertEqual(status, 201)
        self.assertEqual(
            data,
            {"id": 1, "title": "HTTP", "body": "Status codes and headers.", "summary": "TLDR: HTTP"},
        )
        row = self.conn.execute("SELECT title, summary FROM notes WHERE id = 1").fetchone()
        self.assertEqual(row, ("HTTP", "TLDR: HTTP"))

    def test_validation_error_skips_llm(self):
        called = []
        status, _ = practice.create_and_summarize_note(
            self.conn,
            {"title": "   ", "body": "Body"},
            lambda t, b: called.append(t),
        )
        self.assertEqual(status, 422)
        self.assertEqual(called, [])

    def test_llm_failure_keeps_saved_note_and_returns_502(self):
        def failing_llm(t, b):
            raise RuntimeError("LLM timeout")

        status, body = practice.create_and_summarize_note(
            self.conn,
            {"title": "SQL", "body": "Use parameters."},
            failing_llm,
        )
        self.assertEqual(status, 502)
        self.assertEqual(body["id"], 1)
        row = self.conn.execute("SELECT title, summary FROM notes WHERE id = 1").fetchone()
        self.assertEqual(row, ("SQL", None))


class RenderNotesPage(unittest.TestCase):
    def test_escapes_xss_and_handles_missing_summary(self):
        html_out = practice.render_notes_page(
            [
                {"title": "<script>alert(1)</script>", "body": "A & B", "summary": "<b>ok</b>"},
                {"title": "Draft", "body": "Pending", "summary": None},
            ]
        )
        self.assertIn("<!doctype html>", html_out.lower())
        self.assertNotIn("<script>", html_out)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)
        self.assertIn("A &amp; B", html_out)
        self.assertIn("&lt;b&gt;ok&lt;/b&gt;", html_out)
        self.assertIn("No summary yet", html_out)


if __name__ == "__main__":
    unittest.main()
