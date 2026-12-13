import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class NormalizeTags(unittest.TestCase):
    def test_splits_and_deduplicates(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE raw_posts (id INT, tags TEXT)")
        conn.execute("CREATE TABLE post_tags (post_id INT, tag TEXT)")
        conn.executemany(
            "INSERT INTO raw_posts VALUES (?, ?)",
            [(1, "python, sql, python"), (2, " web , "), (3, "")],
        )
        conn.commit()
        practice.normalize_tags(conn)
        rows = conn.execute(
            "SELECT post_id, tag FROM post_tags ORDER BY post_id, tag"
        ).fetchall()
        self.assertEqual(rows, [(1, "python"), (1, "sql"), (2, "web")])


class AuthorPostCounts(unittest.TestCase):
    def test_single_query_includes_zero_post_authors(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE authors (id INT, name TEXT)")
        conn.execute("CREATE TABLE posts (id INT, author_id INT)")
        conn.executemany("INSERT INTO authors VALUES (?, ?)", [(1, "Ada"), (2, "Grace"), (3, "Linus")])
        conn.executemany("INSERT INTO posts VALUES (?, ?)", [(10, 1), (11, 1), (12, 3)])
        conn.commit()

        queries = []
        conn.set_trace_callback(queries.append)
        result = practice.author_post_counts(conn)
        conn.set_trace_callback(None)

        self.assertEqual(result, [("Ada", 2), ("Grace", 0), ("Linus", 1)])
        self.assertEqual(len(queries), 1, "Expected a single JOIN query, not an N+1 loop")


class FindUnassignedTickets(unittest.TestCase):
    def test_uses_is_null(self):
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE tickets (id INT, title TEXT, assignee_id INT)")
        conn.executemany(
            "INSERT INTO tickets VALUES (?, ?, ?)",
            [(1, "Fix login", None), (2, "Add index", 42), (3, "Audit logs", None)],
        )
        conn.commit()
        self.assertEqual(
            practice.find_unassigned_tickets(conn),
            ["Audit logs", "Fix login"],
        )


if __name__ == "__main__":
    unittest.main()
