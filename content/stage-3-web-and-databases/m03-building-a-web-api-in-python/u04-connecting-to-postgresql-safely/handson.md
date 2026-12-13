# Hands-on lab: prove parameterization stops SQL injection

Run this quick experiment in your terminal to compare an unsafe f-string query against a parameterized query using Python's built-in `sqlite3`:

```sh
python3 -c '
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (id INT, email TEXT)")
conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "ada@x.com"), (2, "root@x.com")])

attack = "x\" OR \"1\"=\"1"

unsafe = conn.execute(f"SELECT email FROM users WHERE email = \"{attack}\"").fetchall()
safe = conn.execute("SELECT email FROM users WHERE email = ?", (attack,)).fetchall()

print("unsafe rows:", unsafe)
print("safe rows:", safe)
'
```

Verify `unsafe rows` leaks both users while `safe rows` returns `[]`. If you have PostgreSQL running locally, repeat the same check with `psycopg.connect(os.environ["DATABASE_URL"])` and `%s` placeholders.
