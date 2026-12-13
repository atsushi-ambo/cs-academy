# Hands-on lab: count queries to spot N+1

Run this short script in your terminal using `sqlite3`'s `set_trace_callback` to count how many SQL statements execute in an N+1 loop versus a single `LEFT JOIN`:

```sh
python3 -c '
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE authors (id INT, name TEXT)")
conn.execute("CREATE TABLE posts (id INT, author_id INT)")
conn.executemany("INSERT INTO authors VALUES (?, ?)", [(i, f"u{i}") for i in range(1, 21)])
conn.executemany("INSERT INTO posts VALUES (?, ?)", [(i, (i % 20) + 1) for i in range(1, 61)])

count = 0
def trace(sql):
    global count
    count += 1

conn.set_trace_callback(trace)

# N+1 pattern
count = 0
for aid, name in conn.execute("SELECT id, name FROM authors").fetchall():
    conn.execute("SELECT COUNT(*) FROM posts WHERE author_id = ?", (aid,)).fetchone()
print("N+1 query count:", count)

# Single JOIN query
count = 0
conn.execute("""
    SELECT a.name, COUNT(p.id)
    FROM authors a LEFT JOIN posts p ON p.author_id = a.id
    GROUP BY a.id, a.name
""").fetchall()
print("JOIN query count:", count)
'
```

Verify `N+1 query count: 21` and `JOIN query count: 1`.
