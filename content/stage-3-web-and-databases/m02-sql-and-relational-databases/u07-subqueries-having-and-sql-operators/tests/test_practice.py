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
    (1, "web-01", 3, "prod", 4),
    (2, "web-02", 3, "prod", 4),
    (3, "db-01", 2, "prod", 16),
    (4, "db-02", 2, "staging", 8),
    (5, "api-01", 1, "prod", 8),
    (6, "lab-01", None, "dev", 2),
]
INCIDENTS = [
    (1, 1, 1, "2026-01-05", "2026-01-05", 30),
    (2, 1, 2, "2026-01-20", "2026-01-21", 120),
    (3, 1, 2, "2026-02-02", None, None),
    (4, 3, 1, "2026-01-11", "2026-01-11", 45),
    (5, 3, 3, "2026-02-09", "2026-02-09", 10),
    (6, 5, 2, "2026-02-01", "2026-02-01", 15),
    (7, None, 1, "2026-02-15", "2026-02-15", 60),
]


SCHEMA = [
    "CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT NOT NULL)",
    "CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, team_id INTEGER, env TEXT NOT NULL, cpu_cores INTEGER NOT NULL)",
    "CREATE TABLE incidents (id INTEGER PRIMARY KEY, server_id INTEGER, severity INTEGER NOT NULL, "
    "opened_at TEXT NOT NULL, resolved_at TEXT, minutes_down INTEGER)",
]


def make_db(seed=True):
    db = sqlite3.connect(":memory:")
    for statement in SCHEMA:
        db.execute(statement)
    if seed:
        db.executemany("INSERT INTO teams VALUES (?, ?)", TEAMS)
        db.executemany("INSERT INTO servers VALUES (?, ?, ?, ?, ?)", SERVERS)
        db.executemany("INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?)", INCIDENTS)
    return db


def totals(db):
    return [db.execute(f"SELECT count(*) FROM {name}").fetchone()[0] for name in ("teams", "servers", "incidents")]


class BusyServers(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.busy_servers(db, 2), [("web-01", 3), ("db-01", 2)])
        self.assertEqual(practice.busy_servers(db, 1), [("web-01", 3), ("db-01", 2), ("api-01", 1)])
        self.assertEqual(practice.busy_servers(db, 3), [("web-01", 3)])
        self.assertEqual(practice.busy_servers(db, 4), [])
        self.assertEqual(totals(db), [4, 6, 7])

    def test_same_hostname_servers_are_separate(self):
        db = make_db()
        db.execute("INSERT INTO servers VALUES (7, 'web-01', 3, 'dev', 2)")
        db.execute("INSERT INTO incidents VALUES (8, 7, 1, '2026-02-20', NULL, NULL)")
        self.assertEqual(practice.busy_servers(db, 1),
                         [("web-01", 3), ("db-01", 2), ("api-01", 1), ("web-01", 1)])

    def test_ties_and_empty(self):
        db = make_db()
        db.execute("INSERT INTO incidents VALUES (8, 5, 3, '2026-02-20', '2026-02-20', 5)")
        self.assertEqual(practice.busy_servers(db, 2), [("web-01", 3), ("api-01", 2), ("db-01", 2)])
        self.assertEqual(practice.busy_servers(make_db(seed=False), 1), [])

    def test_one_bound_statement(self):
        db = make_db()
        self.assert_same_text(db, practice.busy_servers, [(1,), (2,), (3,)], keyword="HAVING")
        result, _, values = self.run_spied(db, practice.busy_servers, 2)
        self.assertIn(2, values)
        self.assertEqual(result, [("web-01", 3), ("db-01", 2)])


class ServersWithOpenIncident(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.servers_with_open_incident(db), [("web-01",)])
        self.assertEqual(totals(db), [4, 6, 7])

    def test_each_server_once_and_sorted(self):
        db = make_db()
        db.execute("INSERT INTO incidents VALUES (8, 1, 1, '2026-02-21', NULL, NULL)")
        db.execute("INSERT INTO incidents VALUES (9, 5, 2, '2026-02-22', NULL, NULL)")
        db.execute("INSERT INTO incidents VALUES (10, NULL, 2, '2026-02-23', NULL, NULL)")
        self.assertEqual(practice.servers_with_open_incident(db), [("api-01",), ("web-01",)])

    def test_none_open(self):
        db = make_db()
        db.execute("UPDATE incidents SET resolved_at = '2026-02-03' WHERE resolved_at IS NULL")
        self.assertEqual(practice.servers_with_open_incident(db), [])
        self.assertEqual(practice.servers_with_open_incident(make_db(seed=False)), [])

    def test_one_statement(self):
        _, sql, _ = self.run_spied(make_db(), practice.servers_with_open_incident)
        self.assertRegex(sql_words(sql), r"\bEXISTS\b")


class DowntimeBucket(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.downtime_bucket(db),
                         [(1, "medium"), (2, "long"), (3, "unknown"), (4, "medium"),
                          (5, "short"), (6, "short"), (7, "medium")])

    def test_boundaries(self):
        db = make_db(seed=False)
        values = [0, 29, 30, 99, 100, None]
        db.executemany("INSERT INTO incidents VALUES (?, 1, 1, '2026-03-01', NULL, ?)",
                       [(i + 1, v) for i, v in enumerate(values)])
        self.assertEqual(practice.downtime_bucket(db),
                         [(1, "short"), (2, "short"), (3, "medium"), (4, "medium"), (5, "long"), (6, "unknown")])
        self.assertEqual(practice.downtime_bucket(make_db(seed=False)), [])

    def test_one_statement(self):
        _, sql, _ = self.run_spied(make_db(), practice.downtime_bucket)
        self.assertRegex(sql_words(sql), r"\bCASE\b")
        self.assertRegex(sql_words(sql), r"\bBETWEEN\b")


class WorstTeams(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.worst_teams(db, 100), [("ops", 150)])
        self.assertEqual(practice.worst_teams(db, 50), [("ops", 150), ("data", 55)])
        self.assertEqual(practice.worst_teams(db, 15), [("ops", 150), ("data", 55), ("platform", 15)])
        self.assertEqual(practice.worst_teams(db, 56), [("ops", 150)])
        self.assertEqual(practice.worst_teams(db, 1000), [])
        self.assertEqual(totals(db), [4, 6, 7])

    def test_same_name_teams_are_separate(self):
        db = make_db()
        db.execute("INSERT INTO teams VALUES (5, 'ops')")
        db.execute("INSERT INTO servers VALUES (7, 'lab-02', 5, 'dev', 2)")
        db.execute("INSERT INTO incidents VALUES (8, 7, 1, '2026-02-20', '2026-02-20', 20)")
        self.assertEqual(practice.worst_teams(db, 20), [("ops", 150), ("data", 55), ("ops", 20)])

    def test_ties_and_unowned_incidents(self):
        db = make_db()
        db.execute("INSERT INTO incidents VALUES (8, 5, 2, '2026-02-20', '2026-02-20', 40)")
        db.execute("INSERT INTO incidents VALUES (9, 6, 2, '2026-02-21', '2026-02-21', 500)")
        db.execute("INSERT INTO incidents VALUES (10, NULL, 2, '2026-02-22', '2026-02-22', 900)")
        self.assertEqual(practice.worst_teams(db, 55), [("ops", 150), ("data", 55), ("platform", 55)])
        self.assertEqual(practice.worst_teams(make_db(seed=False), 0), [])

    def test_one_bound_statement(self):
        db = make_db()
        self.assert_same_text(db, practice.worst_teams, [(10,), (50,), (100,)])
        _, _, values = self.run_spied(db, practice.worst_teams, 50)
        self.assertIn(50, values)


if __name__ == "__main__":
    unittest.main()
