# Hands-on · inspect SQLite EXPLAIN QUERY PLAN

This is optional. Use any terminal with Python 3 installed.

## 1. Compare SCAN vs SEARCH vs USING COVERING INDEX

```sh
python3 -c '
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, org_id INT, status TEXT, created_at TEXT, total_cents INT)")
conn.execute("CREATE INDEX idx_created ON orders(created_at)")
conn.execute("CREATE INDEX idx_org_status_total ON orders(org_id, status, total_cents)")

for label, sql in [
    ("non-sargable", "SELECT id FROM orders WHERE substr(created_at, 1, 7) = '\''2026-03'\''"),
    ("sargable", "SELECT id FROM orders WHERE created_at >= '\''2026-03-01'\'' AND created_at < '\''2026-04-01'\''"),
    ("covering", "SELECT total_cents FROM orders WHERE org_id = 1 AND status = '\''paid'\''"),
]:
    plan = conn.execute("EXPLAIN QUERY PLAN " + sql).fetchall()
    print(label, "->", plan[0][3])
'
```

Verify that `non-sargable` shows `SCAN` while `sargable` and `covering` show `SEARCH ... USING COVERING INDEX`.

## 2. Compare N+1 queries against one GROUP BY query

```sh
python3 -c '
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE depts (id INT PRIMARY KEY, name TEXT)")
conn.execute("CREATE TABLE emps (id INT PRIMARY KEY, dept_id INT)")
conn.executemany("INSERT INTO depts VALUES (?, ?)", [(1, "eng"), (2, "ops"), (3, "qa")])
conn.executemany("INSERT INTO emps VALUES (?, ?)", [(1, 1), (2, 1), (3, 2)])
rows = conn.execute("""
    SELECT d.name, COUNT(e.id)
    FROM depts d LEFT JOIN emps e ON e.dept_id = d.id
    GROUP BY d.id, d.name ORDER BY d.name
""").fetchall()
print("single query result:", rows)
'
```

Confirm `qa` appears with count `0` in one query instead of 4 separate queries.

- [ ] Run the `EXPLAIN QUERY PLAN` check and compare `SCAN` vs `SEARCH`.
- [ ] Run the `GROUP BY` check and verify all 3 departments are returned in one query.
