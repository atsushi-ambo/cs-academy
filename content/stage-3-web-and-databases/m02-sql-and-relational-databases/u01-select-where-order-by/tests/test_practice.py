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


SERVERS = [
    (1, "web-01", "prod", 4, "ops", None),
    (2, "web-02", "prod", 4, "ops", None),
    (3, "web-03", "staging", 2, None, None),
    (4, "db-01", "prod", 16, "data", None),
    (5, "db-02", "staging", 8, "data", "2026-03-01"),
    (6, "cache-01", "prod", 8, None, None),
    (7, "batch-01", "dev", 2, "data", "2026-01-15"),
    (8, "web-10", "prod", 4, "ops", None),
    (9, "Web-04", "dev", 2, "ops", None),
    (10, "api-01", "prod", 8, "platform", None),
]


def make_db():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL, env TEXT NOT NULL, "
               "cpu_cores INTEGER NOT NULL, owner TEXT, retired_on TEXT)")
    db.executemany("INSERT INTO servers VALUES (?, ?, ?, ?, ?, ?)", SERVERS)
    return db


class ServersByCores(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.servers_by_cores(db, "prod"),
                         [("db-01", 16), ("api-01", 8), ("cache-01", 8),
                          ("web-01", 4), ("web-02", 4), ("web-10", 4)])
        self.assertEqual(practice.servers_by_cores(db, "dev"), [("Web-04", 2), ("batch-01", 2)])
        self.assertEqual(practice.servers_by_cores(db, "nowhere"), [])
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (10,))
        empty = sqlite3.connect(":memory:")
        empty.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT, env TEXT, "
                      "cpu_cores INTEGER, owner TEXT, retired_on TEXT)")
        self.assertEqual(practice.servers_by_cores(empty, "prod"), [])

    def test_one_bound_statement(self):
        db = make_db()
        self.assert_same_text(db, practice.servers_by_cores, [("prod",), ("staging",), ("dev",)],
                              keyword="ORDER BY")
        result, _, values = self.run_spied(db, practice.servers_by_cores, "staging")
        self.assertIn("staging", values)
        self.assertEqual(result, [("db-02", 8), ("web-03", 2)])


class TopServers(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.top_servers(db, 3), [("db-01",), ("api-01",), ("cache-01",)])
        self.assertEqual(practice.top_servers(db, 1), [("db-01",)])
        self.assertEqual(practice.top_servers(db, 0), [])
        everything = practice.top_servers(db, 100)
        self.assertEqual(len(everything), 10)
        self.assertEqual(everything[-3:], [("Web-04",), ("batch-01",), ("web-03",)])
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (10,))

    def test_limit_is_bound(self):
        db = make_db()
        self.assert_same_text(db, practice.top_servers, [(1,), (3,), (7,)], keyword="LIMIT")
        result, _, values = self.run_spied(db, practice.top_servers, 2)
        self.assertIn(2, values)
        self.assertEqual(result, [("db-01",), ("api-01",)])


class ActiveReport(OneBoundStatement):
    def test_contract(self):
        db = make_db()
        self.assertEqual(practice.active_report(db, "web", 4),
                         [("web-01",), ("web-02",), ("web-10",)])
        self.assertEqual(practice.active_report(db, "web", 2),
                         [("web-01",), ("web-02",), ("web-10",), ("Web-04",), ("web-03",)])
        self.assertEqual(practice.active_report(db, "db", 1), [("db-01",)])
        self.assertEqual(practice.active_report(db, "", 16), [("db-01",)])
        self.assertEqual(practice.active_report(db, "zzz", 1), [])
        self.assertEqual(practice.active_report(db, "web", 99), [])
        self.assertEqual(db.execute("SELECT count(*) FROM servers").fetchone(), (10,))

    def test_literal_prefix_and_ascii_case(self):
        db = make_db()
        for server_id, hostname in enumerate(("%-one", "_-one", "!-one", "Ä-x", "ä-x"), 11):
            db.execute("INSERT INTO servers VALUES (?, ?, 'dev', 4, NULL, NULL)", (server_id, hostname))
        for prefix, hostname in (("%", "%-one"), ("_", "_-one"), ("!", "!-one"), ("Ä", "Ä-x")):
            with self.subTest(prefix=prefix):
                self.assertEqual(practice.active_report(db, prefix, 4), [(hostname,)])
        self.assertEqual(practice.active_report(db, "WEB", 4),
                         [("web-01",), ("web-02",), ("web-10",)])

    def test_one_bound_statement(self):
        db = make_db()
        texts = set()
        for prefix, cores in (("web", 4), ("cache", 2), ("api", 8)):
            _, sql, values = self.run_spied(db, practice.active_report, prefix, cores)
            texts.add(sql)
            self.assertIn(cores, values)
            self.assertTrue(any(isinstance(value, str) and prefix.lower() in value.lower() for value in values))
        self.assertEqual(len(texts), 1, "the SQL text must not change with the data")


if __name__ == "__main__":
    unittest.main()
