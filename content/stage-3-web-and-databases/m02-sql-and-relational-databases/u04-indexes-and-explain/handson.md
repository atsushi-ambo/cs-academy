# Hands-on: Watch the plan change

Run this in the app's Try step, or save it as `demo.py` in a scratch folder outside the course repository. At a terminal, run `python3 demo.py`.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE deployments (id INTEGER PRIMARY KEY, server_id INTEGER, env TEXT, deployed_at TEXT)")
db.executemany("INSERT INTO deployments (server_id, env, deployed_at) VALUES (?, ?, ?)",
               [(n % 50, "prod" if n % 2 else "dev", f"2026-02-{n % 28 + 1:02d}") for n in range(1000)])


def show(label, sql):
    detail = db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3]
    print(label, detail.split()[0])


lookup = "SELECT id FROM deployments WHERE server_id = 7"
show("before", lookup)
db.execute("CREATE INDEX idx_deployments_server ON deployments (server_id)")
show("after", lookup)
show("wrapped", "SELECT id FROM deployments WHERE server_id + 0 = 7")
```

Expected output:

```text
before SCAN
after SEARCH
wrapped SCAN
```

Now break it on purpose:

1. Print the whole `detail` text instead of the first word. Find the index name in it.
2. Drop the index with `DROP INDEX idx_deployments_server` and run the lookup again.
3. Create an index on `(env, deployed_at)`. Check a query on `env` alone, then a query on `deployed_at` alone. Which one is a SEARCH?

Write one sentence for each result. Then run the final Code exercises in the app.

## Done when

- [ ] The script prints the expected three lines.
- [ ] You can say why the wrapped column gives a SCAN.
- [ ] The final Code exercises pass in the app.
