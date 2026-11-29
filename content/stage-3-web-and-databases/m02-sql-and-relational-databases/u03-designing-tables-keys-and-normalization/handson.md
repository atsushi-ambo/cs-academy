# Hands-on: The foreign key switch

Run this in the app's Try step, or save it as `demo.py` in a scratch folder outside the course repository. At a terminal, run `python3 demo.py`.

```python
import sqlite3


def build(flag):
    db = sqlite3.connect(":memory:")
    db.execute(f"PRAGMA foreign_keys = {flag}")
    db.execute("CREATE TABLE teams (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE)")
    db.execute("CREATE TABLE servers (id INTEGER PRIMARY KEY, hostname TEXT NOT NULL UNIQUE, "
               "team_id INTEGER NOT NULL REFERENCES teams(id))")
    db.execute("INSERT INTO teams (name) VALUES ('ops')")
    return db


for flag in ("OFF", "ON"):
    db = build(flag)
    try:
        db.execute("INSERT INTO servers (hostname, team_id) VALUES ('web-01', 99)")
        print(flag, "stored")
    except sqlite3.IntegrityError as error:
        print(flag, "rejected:", error)
```

Expected output:

```text
OFF stored
ON rejected: FOREIGN KEY constraint failed
```

Now break it on purpose:

1. Change `team_id` 99 to 1. Both runs store the row. Why?
2. Add a second insert with the same hostname `web-01`. Which constraint fails, and what is the message?
3. Run `db.execute("DELETE FROM teams")` in the ON run after inserting a valid server. What happens?

Write one sentence for each result. Then run the final Code exercises in the app.

## Done when

- [ ] The script prints the expected two lines.
- [ ] You can say why the OFF run stored a server for a team that does not exist.
- [ ] The final Code exercises pass in the app.
