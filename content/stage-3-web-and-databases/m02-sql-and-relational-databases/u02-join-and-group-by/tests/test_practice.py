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


class OneBoundStatement(unittest.TestCase):
    def run_spied(self, db, function, *args):
        spy = SpyDb(db)
        result = function(spy, *args)
        self.assertEqual(len(spy.calls), 1, "run exactly one SQL statement")
        sql, params = spy.calls[0]
        return result, sql, bound_values(params)

    def assert_same_text(self, db, function, argument_sets, *, keyword=None):
        texts = set()
        for args in argument_sets:
            _, sql, values = self.run_spied(db, function, *args)
            texts.add(sql)
            for value in args:
                self.assertIn(value, values)
            if keyword:
                self.assertRegex(sql_words(sql), rf"\b{keyword}\b")
        self.assertEqual(len(texts), 1, "the SQL text must not change with the data")


TEAMS = [(1, "platform"), (2, "data"), (3, "ops"), (4, "security")]
SERVERS = [
    (1, "web-01", 3, "prod"),
    (2, "web-02", 3, "prod"),
    (3, "db-01", 2, "prod"),
    (4, "db-02", 2, "staging"),
    (5, "api-01", 1, "prod"),
    (6, "lab-01", None, "dev"),
]
DEPLOYMENTS = [
    (1, 1, "v1.0", "2026-01-10", "ok", 30),
    (2, 1, "v1.1", "2026-02-01", "failed", 45),
    (3, 1, "v1.2", "2026-02-03", "ok", 20),
    (4, 2, "v1.2", "2026-02-03", "ok", 25),
    (5, 3, "v9", "2026-01-20", "ok", 120),
    (6, 3, "v10", "2026-02-10", "failed", None),
    (7, 5, "v3", "2026-02-05", "ok", 60),
]


def make_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, team_id INTEGER, env TEXT NOT NULL)")
    db.execute("CREATE TABLE deployments (id INTEGER PRIMARY KEY, server_id INTEGER NOT NULL, version TEXT NOT NULL, "
               "deployed_at TEXT NOT NULL, status TEXT NOT NULL, duration_s INTEGER)")
    db.executemany("INSERT INTO teams VALUES (?, ?)", TEAMS)
    db.executemany("INSERT INTO servers VALUES (?, ?, ?, ?)", SERVERS)
    db.executemany("INSERT INTO deployments VALUES (?, ?, ?, ?, ?, ?)", DEPLOYMENTS)
    return db


def rows_total(db):
    return [db.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in ("teams", "servers", "deployments")]


class ServersWithTeam(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.servers_with_team(db),
                         [("api-01", "platform"), ("db-01", "data"), ("db-02", "data"),
                          ("web-01", "ops"), ("web-02", "ops")])
        self.assertEqual(rows_total(db), [4, 6, 7])

    def test_empty_tables_and_unmatched_rows(self):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, team_id INTEGER, env TEXT NOT NULL)")
        self.assertEqual(practice.servers_with_team(db), [])
        db.execute("INSERT INTO servers VALUES (1, 'lonely', NULL, 'dev')")
        db.execute("INSERT INTO servers VALUES (2, 'lost', 99, 'dev')")
        self.assertEqual(practice.servers_with_team(db), [])
        db.execute("INSERT INTO teams VALUES (1, 'ops')")
        db.execute("INSERT INTO servers VALUES (3, 'web-01', 1, 'prod')")
        self.assertEqual(practice.servers_with_team(db), [("web-01", "ops")])

    def test_one_statement(self):
        _, sql, _ = self.run_spied(make_db(), practice.servers_with_team)
        self.assertIn("JOIN", sql.upper())


class DeploymentsPerTeam(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.deployments_per_team(db),
                         [("ops", 4), ("data", 2), ("platform", 1), ("security", 0)])
        self.assertEqual(rows_total(db), [4, 6, 7])

    def test_same_name_teams_are_separate(self):
        db = make_db()
        db.execute("INSERT INTO teams VALUES (5, 'ops')")
        self.assertEqual(practice.deployments_per_team(db),
                         [("ops", 4), ("data", 2), ("platform", 1), ("ops", 0), ("security", 0)])

    def test_team_without_servers_and_server_without_deploys(self):
        db = make_db()
        db.execute("INSERT INTO teams VALUES (5, 'alpha')")
        db.execute("INSERT INTO servers VALUES (7, 'alpha-01', 5, 'dev')")
        db.execute("INSERT INTO teams VALUES (6, 'beta')")
        self.assertEqual(practice.deployments_per_team(db),
                         [("ops", 4), ("data", 2), ("platform", 1), ("alpha", 0), ("beta", 0), ("security", 0)])
        db.execute("INSERT INTO deployments VALUES (8, 7, 'v1', '2026-03-01', 'ok', 5)")
        self.assertEqual(practice.deployments_per_team(db)[2:4], [("alpha", 1), ("platform", 1)])

    def test_empty(self):
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, team_id INTEGER, env TEXT NOT NULL)")
        db.execute("CREATE TABLE deployments (id INTEGER PRIMARY KEY, server_id INTEGER NOT NULL, version TEXT NOT NULL, "
                   "deployed_at TEXT NOT NULL, status TEXT NOT NULL, duration_s INTEGER)")
        self.assertEqual(practice.deployments_per_team(db), [])

    def test_one_statement(self):
        _, sql, _ = self.run_spied(make_db(), practice.deployments_per_team)
        self.assertRegex(sql_words(sql), r"\bGROUP BY\b")


class TeamSummary(OneBoundStatement):
    def test_same_name_teams_are_separate(self):
        db = make_db()
        db.execute("INSERT INTO teams VALUES (5, 'ops')")
        rows = practice.team_summary(db, "failed")
        self.assertEqual([row[0] for row in rows], ["data", "ops", "ops", "platform", "security"])
        self.assertCountEqual(rows[1:3], [("ops", 1, 45.0), ("ops", 0, None)])

    def test_failed(self):
        db = make_db()
        self.assertEqual(practice.team_summary(db, "failed"),
                         [("data", 1, None), ("ops", 1, 45.0), ("platform", 0, None), ("security", 0, None)])

    def test_ok(self):
        db = make_db()
        self.assertEqual(practice.team_summary(db, "ok"),
                         [("data", 1, 120.0), ("ops", 3, 25.0), ("platform", 1, 60.0), ("security", 0, None)])

    def test_unknown_status_keeps_every_team(self):
        db = make_db()
        self.assertEqual(practice.team_summary(db, "retried"),
                         [("data", 0, None), ("ops", 0, None), ("platform", 0, None), ("security", 0, None)])
        self.assertEqual(rows_total(db), [4, 6, 7])

    def test_one_bound_statement(self):
        db = make_db()
        self.assert_same_text(db, practice.team_summary, [("failed",), ("ok",), ("retried",)])
        _, _, values = self.run_spied(db, practice.team_summary, "failed")
        self.assertIn("failed", values)


if __name__ == "__main__":
    unittest.main()
