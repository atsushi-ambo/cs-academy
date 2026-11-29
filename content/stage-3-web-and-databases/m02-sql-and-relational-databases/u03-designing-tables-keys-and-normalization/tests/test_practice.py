import re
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


def sql_words(sql):
    tokens = re.findall(
        r"--[^\n]*|/\*[\s\S]*?\*/|'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|\x60[^\x60]*\x60|\[[^\]]*\]"
        r"|[:@$][\w$]+|[A-Za-z_][\w$]*", sql
    )
    return " ".join(token.upper() for token in tokens if token[0].isalpha() or token[0] == "_")


def bound_values(params):
    return list(params.values()) if isinstance(params, dict) else list(params)






def fresh():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = OFF")
    return db


def tables(db):
    rows = db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'").fetchall()
    return sorted(name for (name,) in rows)


class CreateTeams(unittest.TestCase):
    def test_columns_and_keys(self):
        db = fresh()
        practice.create_teams(db)
        self.assertEqual(tables(db), ["teams"])
        db.execute("INSERT INTO teams (name) VALUES ('ops')")
        db.execute("INSERT INTO teams (name) VALUES ('data')")
        self.assertEqual(db.execute("SELECT id, name FROM teams ORDER BY id").fetchall(), [(1, "ops"), (2, "data")])

    def test_rejects_bad_rows(self):
        db = fresh()
        practice.create_teams(db)
        db.execute("INSERT INTO teams (name) VALUES ('ops')")
        for sql, params in (
            ("INSERT INTO teams (name) VALUES (?)", ("ops",)),
            ("INSERT INTO teams (name) VALUES (?)", (None,)),
            ("INSERT INTO teams (id, name) VALUES (?, ?)", (1, "other")),
        ):
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute(sql, params)
        self.assertEqual(db.execute("SELECT count(*) FROM teams").fetchone(), (1,))

    def test_can_run_twice(self):
        db = fresh()
        practice.create_teams(db)
        db.execute("INSERT INTO teams (name) VALUES ('ops')")
        practice.create_teams(db)
        self.assertEqual(db.execute("SELECT count(*) FROM teams").fetchone(), (1,))


class CreateSchema(unittest.TestCase):
    def build(self):
        db = fresh()
        practice.create_schema(db)
        db.execute("INSERT INTO teams (name) VALUES ('ops')")
        db.execute("INSERT INTO teams (name) VALUES ('data')")
        db.execute("INSERT INTO servers (hostname, team_id, cpu_cores) VALUES ('web-01', 1, 4)")
        return db

    def rejects(self, db, sql, params=()):
        with self.assertRaises(sqlite3.IntegrityError):
            db.execute(sql, params)

    def test_valid_rows(self):
        db = self.build()
        self.assertEqual(tables(db), ["servers", "teams"])
        self.assertEqual(db.execute("SELECT id, hostname, team_id, cpu_cores FROM servers").fetchall(),
                         [(1, "web-01", 1, 4)])

    def test_server_rules(self):
        db = self.build()
        insert = "INSERT INTO servers (hostname, team_id, cpu_cores) VALUES (?, ?, ?)"
        self.rejects(db, insert, ("web-01", 2, 8))
        self.rejects(db, insert, ("web-02", 99, 8))
        self.rejects(db, insert, ("web-02", None, 8))
        self.rejects(db, insert, (None, 1, 8))
        self.rejects(db, insert, ("web-02", 1, 0))
        self.rejects(db, insert, ("web-02", 1, -4))
        for bad_cores in (None, "bad", 1.5):
            with self.subTest(cpu_cores=bad_cores):
                self.rejects(db, insert, ("web-02", 1, bad_cores))
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (1,))
        db.execute(insert, ("web-02", 2, 1))
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (2,))

    def test_team_rules(self):
        db = self.build()
        self.rejects(db, "INSERT INTO teams (name) VALUES (?)", ("ops",))
        self.rejects(db, "INSERT INTO teams (name) VALUES (?)", (None,))
        self.rejects(db, "DELETE FROM teams WHERE name = ?", ("ops",))
        db.execute("DELETE FROM teams WHERE name = ?", ("data",))
        self.assertEqual(db.execute("SELECT count(*) FROM teams").fetchone(), (1,))

    def test_can_run_twice(self):
        db = self.build()
        db.commit()
        practice.create_schema(db)
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (1,))
        self.rejects(db, "INSERT INTO servers (hostname, team_id, cpu_cores) VALUES ('x', 99, 1)")


class SplitFlatTable(unittest.TestCase):
    FLAT = [
        ("web-01", "prod", "ops", "ops@example.com"),
        ("web-02", "prod", "ops", "ops@example.com"),
        ("db-01", "prod", "data", "data@example.com"),
        ("db-02", "staging", "data", "data@example.com"),
        ("api-01", "prod", "platform", "platform@example.com"),
    ]

    def build(self, flat):
        db = sqlite3.connect(":memory:")
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("CREATE TABLE server_flat (hostname TEXT, env TEXT, team_name TEXT, team_email TEXT)")
        db.execute("CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, email TEXT NOT NULL)")
        db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL UNIQUE, env TEXT NOT NULL, "
                   "team_id INTEGER NOT NULL REFERENCES teams(id))")
        db.executemany("INSERT INTO server_flat VALUES (?, ?, ?, ?)", flat)
        return db

    def test_split(self):
        db = self.build(self.FLAT)
        statements = []
        db.set_trace_callback(statements.append)
        try:
            practice.split_flat_table(db)
        finally:
            db.set_trace_callback(None)
        words = [sql_words(sql) for sql in statements]
        queries = [sql for sql in words if sql.split()[:1] not in
                   (["BEGIN"], ["COMMIT"], ["END"], ["ROLLBACK"], ["SAVEPOINT"], ["RELEASE"])]
        self.assertLessEqual(len(queries), 4, "copy with INSERT ... SELECT, not row by row")
        inserts = [sql for sql in queries if re.search(r"\bINSERT\b", sql)]
        self.assertGreaterEqual(len(inserts), 2, "use INSERT ... SELECT for both destination tables")
        for sql in inserts:
            self.assertRegex(sql, r"\bINSERT\b(?:(?!\bVALUES\b).)*\bSELECT\b")
        self.assertEqual(db.execute("SELECT name, email FROM teams ORDER BY name").fetchall(),
                         [("data", "data@example.com"), ("ops", "ops@example.com"), ("platform", "platform@example.com")])
        self.assertEqual(db.execute("SELECT s.hostname, s.env, t.name FROM servers s JOIN teams t ON t.id = s.team_id "
                                    "ORDER BY s.hostname").fetchall(),
                         [("api-01", "prod", "platform"), ("db-01", "prod", "data"), ("db-02", "staging", "data"),
                          ("web-01", "prod", "ops"), ("web-02", "prod", "ops")])
        self.assertEqual(db.execute("SELECT count(*) FROM server_flat").fetchone(), (5,))

    def test_empty_and_single(self):
        db = self.build([])
        practice.split_flat_table(db)
        self.assertEqual(db.execute("SELECT count(*) FROM teams").fetchone(), (0,))
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (0,))
        db = self.build([("solo-01", "dev", "lab", "lab@example.com")] * 1)
        practice.split_flat_table(db)
        self.assertEqual(db.execute("SELECT count(*) FROM teams").fetchone(), (1,))
        self.assertEqual(db.execute("SELECT hostname, team_id FROM servers").fetchall(), [("solo-01", 1)])

    def test_many_servers_one_team(self):
        flat = [(f"web-{n:02d}", "prod", "ops", "ops@example.com") for n in range(1, 8)]
        db = self.build(flat)
        practice.split_flat_table(db)
        self.assertEqual(db.execute("SELECT count(*) FROM teams").fetchone(), (1,))
        self.assertEqual(db.execute("SELECT count(*) FROM servers WHERE team_id = 1").fetchone(), (7,))


class AddServer(unittest.TestCase):
    def build(self):
        db = sqlite3.connect(":memory:")
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE)")
        db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL UNIQUE, "
                   "team_id INTEGER NOT NULL REFERENCES teams(id), cpu_cores INTEGER NOT NULL "
                   "CHECK (typeof(cpu_cores) = 'integer' AND cpu_cores > 0))")
        db.executemany("INSERT INTO teams (name) VALUES (?)", [("ops",), ("data",)])
        return db

    def test_returns_new_id_and_stores_row(self):
        db = self.build()
        self.assertEqual(practice.add_server(db, "web-01", "ops", 4), 1)
        self.assertEqual(practice.add_server(db, "db-01", "data", 16), 2)
        self.assertEqual(db.execute("SELECT s.id, s.hostname, t.name, s.cpu_cores FROM servers s "
                                    "JOIN teams t ON t.id = s.team_id ORDER BY s.id").fetchall(),
                         [(1, "web-01", "ops", 4), (2, "db-01", "data", 16)])

    def test_bad_input_raises_and_changes_nothing(self):
        db = self.build()
        practice.add_server(db, "web-01", "ops", 4)
        for args in (("web-01", "data", 8), ("web-02", "nowhere", 8), ("web-03", "ops", 0), ("web-04", "ops", -1)):
            with self.assertRaises(sqlite3.IntegrityError):
                practice.add_server(db, *args)
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (1,))
        self.assertEqual(practice.add_server(db, "web-05", "ops", 2), 2)

    def test_values_are_bound(self):
        db = self.build()
        texts = set()
        for hostname, team, cores in (("web-X1", "ops", 6), ("db-X2", "data", 8)):
            spy = SpyDb(db)
            practice.add_server(spy, hostname, team, cores)
            texts.add(tuple(sql for sql, _ in spy.calls))
            values = [value for _, params in spy.calls for value in bound_values(params)]
            for value in (hostname, team, cores):
                self.assertIn(value, values)
        self.assertEqual(len(texts), 1, "the SQL text must not change with the data")


if __name__ == "__main__":
    unittest.main()
