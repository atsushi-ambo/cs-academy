import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class FindNode(unittest.TestCase):
    def test_find_and_miss(self):
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE nodes (id INTEGER PRIMARY KEY, name TEXT UNIQUE, zone TEXT)")
        rows = [(3, "Kim's node", "west"), (7, "", "east"), (11, "lab", "east")]
        db.executemany("INSERT INTO nodes VALUES (?, ?, ?)", rows)
        calls = []
        db.set_trace_callback(calls.append)
        for name, expected in [(row[1], row) for row in rows] + [("missing", None), ("Kim", None)]:
            calls.clear()
            self.assertEqual(practice.find_node(db, name), expected)
            self.assertEqual(len(calls), 1)
        self.assertEqual(db.execute("SELECT * FROM nodes ORDER BY id").fetchall(), rows)


class MapNodes(unittest.TestCase):
    def test_mapping_order_and_empty(self):
        rows = [(8, "web", "east"), (3, "", "west"), (3, "", "west")]
        calls, made = [], []
        def factory(node_id, name, zone):
            calls.append((node_id, name, zone))
            node = object()
            made.append(node)
            return node
        self.assertEqual(practice.map_nodes([], factory), [])
        self.assertEqual(calls, [])
        self.assertEqual(practice.map_nodes(rows, factory), made)
        self.assertEqual(calls, [(8, "web", "east"), (3, "", "west"), (3, "", "west")])
        self.assertEqual(rows, calls)


class ListNodes(unittest.TestCase):
    def test_filter_order_and_one_query(self):
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE nodes (id INTEGER, name TEXT, zone TEXT)")
        rows = [(9, "web", "north's edge"), (3, "db", "west"), (1, "lab", "north's edge")]
        db.executemany("INSERT INTO nodes VALUES (?, ?, ?)", rows)
        calls = []
        def factory(node_id, name, zone):
            calls.append((node_id, name, zone))
            return {"id": node_id, "label": name, "zone": zone}
        for zone, order in [("north's edge", [rows[2], rows[0]]), ("", [])]:
            statements = []
            db.set_trace_callback(statements.append)
            calls.clear()
            self.assertEqual(practice.list_nodes(db, zone, factory),
                             [{"id": key, "label": label, "zone": value} for key, label, value in order])
            self.assertEqual(calls, order)
            self.assertEqual(len(statements), 1)
            self.assertIn("ORDER BY", " ".join(statements[0].upper().split()))
        self.assertEqual(db.execute("SELECT * FROM nodes ORDER BY id").fetchall(), sorted(rows))


if __name__ == "__main__":
    unittest.main()
