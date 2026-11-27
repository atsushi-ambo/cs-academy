import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class SpyDb:
    def __init__(self, db):
        self.db = db
        self.calls = []

    def execute(self, sql, params=()):
        self.calls.append((sql, params))
        return self.db.execute(sql, params)

    def cursor(self):
        return SpyCursor(self, self.db.cursor())

    def __getattr__(self, name):
        return getattr(self.db, name)


class SpyCursor:
    def __init__(self, spy, cursor):
        self.spy = spy
        self.cursor = cursor

    def execute(self, sql, params=()):
        self.spy.calls.append((sql, params))
        self.cursor.execute(sql, params)
        return self

    def __getattr__(self, name):
        return getattr(self.cursor, name)


def bound_values(params):
    return list(params.values()) if isinstance(params, dict) else list(params)


class OneBoundStatement(unittest.TestCase):
    def run_spied(self, db, function, *args):
        spy = SpyDb(db)
        result = function(spy, *args)
        self.assertEqual(len(spy.calls), 1, "run exactly one SQL statement with db.execute")
        sql, params = spy.calls[0]
        return result, sql, bound_values(params)

    def assert_same_text(self, db, function, argument_sets, *, keyword=None):
        texts = set()
        for args in argument_sets:
            _, sql, values = self.run_spied(db, function, *args)
            texts.add(sql)
            for value in args:
                if isinstance(value, str) and value:
                    self.assertNotIn(value, sql, "the value must not be placed in the SQL text")
            if keyword:
                self.assertIn(keyword, sql.upper())
        self.assertEqual(len(texts), 1, "the SQL text must not change with the data")



def make_db(rows=600):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, team_id INTEGER)")
    db.execute("CREATE TABLE deployments (id INTEGER PRIMARY KEY, server_id INTEGER NOT NULL, env TEXT NOT NULL, "
               "status TEXT NOT NULL, deployed_at TEXT NOT NULL)")
    db.execute("CREATE TABLE incidents (id INTEGER PRIMARY KEY, server_id INTEGER NOT NULL, severity INTEGER NOT NULL, "
               "opened_at TEXT NOT NULL)")
    db.executemany("INSERT INTO servers (hostname, team_id) VALUES (?, ?)",
                   [(f"host-{n:03d}", n % 5 + 1) for n in range(40)])
    db.executemany(
        "INSERT INTO deployments (server_id, env, status, deployed_at) VALUES (?, ?, ?, ?)",
        [(i % 40 + 1, ("prod", "staging", "dev")[i % 3], ("ok", "failed", "ok")[i % 3],
          f"2026-{(i // 28) % 12 + 1:02d}-{i % 28 + 1:02d} {i % 24:02d}:00:00") for i in range(rows)])
    db.executemany(
        "INSERT INTO incidents (server_id, severity, opened_at) VALUES (?, ?, ?)",
        [(i % 40 + 1, i % 3 + 1, f"2026-{(i // 28) % 12 + 1:02d}-{i % 28 + 1:02d}") for i in range(300)])
    return db


def details(db, sql, params=()):
    return [row[3] for row in db.execute("EXPLAIN QUERY PLAN " + sql, params)]


def user_indexes(db):
    rows = db.execute("SELECT name FROM sqlite_master WHERE type = 'index' AND name NOT LIKE 'sqlite_%'").fetchall()
    return [name for (name,) in rows]


class PlanKinds(unittest.TestCase):
    def test_kinds(self):
        db = make_db()
        self.assertEqual(practice.plan_kinds(db, "SELECT * FROM deployments"), ["SCAN"])
        self.assertEqual(practice.plan_kinds(db, "SELECT * FROM servers WHERE id = ?", (5,)), ["SEARCH"])
        self.assertEqual(practice.plan_kinds(db, "SELECT id FROM deployments ORDER BY deployed_at"), ["SCAN", "USE"])
        lookup = "SELECT id FROM deployments WHERE server_id = ?"
        self.assertEqual(practice.plan_kinds(db, lookup, (3,)), ["SCAN"])
        db.execute("CREATE INDEX idx_deployments_server ON deployments (server_id)")
        self.assertEqual(practice.plan_kinds(db, lookup, (3,)), ["SEARCH"])
        self.assertEqual(practice.plan_kinds(db, "SELECT id FROM deployments WHERE server_id = 3"), ["SEARCH"])
        self.assertEqual(practice.plan_kinds(db, "SELECT id FROM deployments WHERE server_id + 0 = ?", (3,)), ["SCAN"])

    def test_only_explains_and_changes_nothing(self):
        db = make_db()
        before = db.execute("SELECT count(*) FROM deployments").fetchone()
        spy = SpyDb(db)
        practice.plan_kinds(spy, "SELECT id FROM deployments WHERE env = ?", ("prod",))
        self.assertTrue(spy.calls)
        for sql, _ in spy.calls:
            self.assertTrue(sql.strip().upper().startswith("EXPLAIN QUERY PLAN"), "only explain the query")
        self.assertEqual(db.execute("SELECT count(*) FROM deployments").fetchone(), before)
        self.assertEqual(user_indexes(db), [])


class CreateHostIndex(unittest.TestCase):
    QUERY = "SELECT id FROM deployments WHERE server_id = ?"

    def test_lookup_uses_the_index(self):
        db = make_db()
        self.assertTrue(details(db, self.QUERY, (7,))[0].startswith("SCAN"))
        practice.create_host_index(db)
        plan = details(db, self.QUERY, (7,))
        self.assertTrue(plan[0].startswith("SEARCH"), plan)
        self.assertIn("server_id=?", plan[0])
        self.assertEqual(db.execute("SELECT count(*) FROM deployments").fetchone(), (600,))

    def test_one_index_and_safe_to_repeat(self):
        db = make_db()
        practice.create_host_index(db)
        practice.create_host_index(db)
        self.assertEqual(len(user_indexes(db)), 1, "one index is enough; each extra index slows writes")

    def test_empty_table(self):
        db = make_db(rows=0)
        practice.create_host_index(db)
        self.assertTrue(details(db, self.QUERY, (7,))[0].startswith("SEARCH"))


class CreateLatestIndex(unittest.TestCase):
    QUERY = "SELECT id FROM deployments WHERE server_id = ? ORDER BY deployed_at DESC LIMIT 1"

    def test_no_sort_step(self):
        db = make_db()
        self.assertTrue(any("TEMP B-TREE" in d for d in details(db, self.QUERY, (7,))))
        practice.create_latest_index(db)
        plan = details(db, self.QUERY, (7,))
        self.assertTrue(plan[0].startswith("SEARCH"), plan)
        self.assertIn("server_id=?", plan[0])
        self.assertFalse(any("TEMP B-TREE" in d for d in plan), plan)

    def test_one_index_and_safe_to_repeat(self):
        db = make_db()
        practice.create_latest_index(db)
        practice.create_latest_index(db)
        self.assertEqual(len(user_indexes(db)), 1)
        self.assertEqual(db.execute("SELECT count(*) FROM deployments").fetchone(), (600,))
        lookup = details(db, "SELECT id FROM deployments WHERE server_id = ?", (3,))
        self.assertTrue(lookup[0].startswith("SEARCH"), "the same index also serves the plain lookup")


class AddNeededIndexes(unittest.TestCase):
    QUERIES = [
        ("SELECT id FROM incidents WHERE server_id = ? AND severity = ?", (3, 1), ["server_id=?", "severity=?"]),
        ("SELECT id FROM incidents WHERE server_id = ?", (3,), ["server_id=?"]),
        ("SELECT id FROM incidents WHERE opened_at >= ?", ("2026-03-01",), ["opened_at>"]),
    ]

    def test_every_query_searches(self):
        db = make_db()
        for sql, params, _ in self.QUERIES:
            self.assertTrue(details(db, sql, params)[0].startswith("SCAN"))
        practice.add_needed_indexes(db)
        for sql, params, parts in self.QUERIES:
            first = details(db, sql, params)[0]
            self.assertTrue(first.startswith("SEARCH"), (sql, first))
            for part in parts:
                self.assertIn(part, first, sql)

    def test_no_extra_indexes(self):
        db = make_db()
        practice.add_needed_indexes(db)
        practice.add_needed_indexes(db)
        self.assertLessEqual(len(user_indexes(db)), 2, "two indexes are enough for these three queries")
        self.assertEqual(db.execute("SELECT count(*) FROM incidents").fetchone(), (300,))
        self.assertEqual(user_indexes(db) and len(set(user_indexes(db))), len(user_indexes(db)))

    def test_other_tables_untouched(self):
        db = make_db()
        practice.add_needed_indexes(db)
        for name in ("servers", "deployments"):
            self.assertEqual(db.execute(f"PRAGMA index_list({name})").fetchall(), [])


if __name__ == "__main__":
    unittest.main()
