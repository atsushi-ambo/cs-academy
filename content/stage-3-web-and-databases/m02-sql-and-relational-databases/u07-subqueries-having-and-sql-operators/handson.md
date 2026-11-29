# Hands-on: The NOT IN trap

Run this in the app's Try step, or save it as `demo.py` in a scratch folder outside the course repository. At a terminal, run `python3 demo.py`.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE servers (id INTEGER, hostname TEXT)")
db.execute("CREATE TABLE incidents (id INTEGER, server_id INTEGER)")
db.executemany("INSERT INTO servers VALUES (?, ?)", [(1, "web-01"), (2, "web-02"), (3, "db-01")])
db.executemany("INSERT INTO incidents VALUES (?, ?)", [(1, 1), (2, 1)])
not_in = "SELECT hostname FROM servers WHERE id NOT IN (SELECT server_id FROM incidents) ORDER BY hostname"
not_exists = ("SELECT hostname FROM servers s WHERE NOT EXISTS "
              "(SELECT 1 FROM incidents i WHERE i.server_id = s.id) ORDER BY hostname")
print(db.execute(not_in).fetchall())
print(db.execute(not_exists).fetchall())
db.execute("INSERT INTO incidents VALUES (3, NULL)")
print(db.execute(not_in).fetchall())
print(db.execute(not_exists).fetchall())
```

Expected output:

```text
[('db-01',), ('web-02',)]
[('db-01',), ('web-02',)]
[]
[('db-01',), ('web-02',)]
```

Now break it on purpose:

1. Delete the NULL incident and run again. The two queries agree.
2. Change `NOT IN (SELECT server_id FROM incidents)` to `NOT IN (SELECT server_id FROM incidents WHERE server_id IS NOT NULL)`. Does the third line change?
3. Run `print(db.execute("SELECT 2 NOT IN (1, NULL)").fetchone())`. What do you see?

Write one sentence for each result. Then run the final Code exercises in the app.

## Done when

- [ ] The script prints the expected four lines.
- [ ] You can say why one NULL empties a NOT IN result.
- [ ] The final Code exercises pass in the app.
