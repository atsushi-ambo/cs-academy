# Hands-on: The row that vanished

Run this in the app's Try step, or save it as `demo.py` in a scratch folder outside the course repository. At a terminal, run `python3 demo.py`.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE teams (id INTEGER, name TEXT)")
db.execute("CREATE TABLE servers (hostname TEXT, team_id INTEGER)")
db.executemany("INSERT INTO teams VALUES (?, ?)", [(1, "ops"), (2, "data")])
db.executemany("INSERT INTO servers VALUES (?, ?)", [("web-01", 1), ("web-02", 1), ("db-01", 2)])
for kind in ("INNER", "LEFT"):
    sql = ("SELECT t.name, COUNT(*), COUNT(s.hostname) FROM teams t "
           f"{kind} JOIN servers s ON s.team_id = t.id GROUP BY t.name ORDER BY t.name")
    print(kind, db.execute(sql).fetchall())
db.execute("INSERT INTO teams VALUES (3, 'security')")
print(db.execute("SELECT t.name, COUNT(*), COUNT(s.hostname) FROM teams t "
                 "LEFT JOIN servers s ON s.team_id = t.id GROUP BY t.name ORDER BY t.name").fetchall())
```

Expected output:

```text
INNER [('data', 1, 1), ('ops', 2, 2)]
LEFT [('data', 1, 1), ('ops', 2, 2)]
[('data', 1, 1), ('ops', 2, 2), ('security', 1, 0)]
```

Now break it on purpose:

1. Look at the `security` row. Why is the first number 1 and the second number 0?
2. Change `COUNT(*)` to `COUNT(s.hostname)` in the last query. What does security show now?
3. Add `WHERE s.hostname LIKE 'web%'` to the last query. What happens to `security` and `data`?

Write one sentence for each result. Then run the final Code exercises in the app.

## Done when

- [ ] The script prints the expected three lines.
- [ ] You can say why COUNT(*) and COUNT(column) differ after a LEFT JOIN.
- [ ] The final Code exercises pass in the app.
