# Hands-on: Sort a fleet list

Run this in the app's Try step, or save it as `demo.py` in a scratch folder outside the course repository. At a terminal, run `python3 demo.py`.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE servers (hostname TEXT, env TEXT, cpu_cores INTEGER)")
db.executemany("INSERT INTO servers VALUES (?, ?, ?)",
               [("web-01", "prod", 4), ("db-01", "prod", 16), ("web-02", "staging", 2)])
for hostname, cores in db.execute(
        "SELECT hostname, cpu_cores FROM servers WHERE env = ? ORDER BY cpu_cores DESC", ("prod",)):
    print(hostname, cores)
```

Expected output:

```text
db-01 16
web-01 4
```

Now break it on purpose:

1. Change `DESC` to `ASC` and run again. The order flips.
2. Add a row `("old-01", "prod", None)` to the list. Where does the NULL row sort with ASC?
3. Change `env = ?` to `env <> ?` and pass `"prod"`. Which row is left?

Write one sentence for each result. Then run the final Code exercises in the app.

## Done when

- [ ] The script prints the expected two lines.
- [ ] You can say where NULL sorts in ascending order.
- [ ] The final Code exercises pass in the app.
