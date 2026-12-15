# Connecting to PostgreSQL safely (parameters)

## Why

When your API connects to PostgreSQL (typically via `psycopg`), never build SQL strings with `f"..."`, `+`, or `%`. String formatting turns user data into executable SQL, opening the door to **SQL injection**.

## Parameterized queries (`%s` in psycopg, `?` in sqlite3)

In `psycopg` (PostgreSQL), placeholders are `%s` (or `%(name)s`). In Python's built-in `sqlite3` (used in our offline sandbox), placeholders are `?` (or `:name`). Both drivers send the SQL template and the **bind parameters** separately so user input is always treated as data:

```python
# PostgreSQL (psycopg):
cur.execute("SELECT id, email FROM users WHERE email = %s", (email,))

# SQLite (stdlib sqlite3):
cur.execute("SELECT id, email FROM users WHERE email = ?", (email,))
```

Notice the trailing comma in `(email,)`. Without it, `("ada@x.com")` is just a string, not a **single-element tuple**!

## What parameters cannot bind: table and column names

Placeholders only work for values, never for SQL identifiers like column names or `ASC`/`DESC`. When a user picks a sort column, map it through a strict **identifier allowlist** dictionary:

```python
SORT_COLS = {"name": "name", "price": "price"}
col = SORT_COLS[sort_by]  # raises KeyError or validate and raise ValueError
```

## Dynamic `IN (...)` clauses

To query a variable-length list of IDs, generate one placeholder per item and pass the list/tuple as parameters:

```python
placeholders = ", ".join("?" for _ in ids)
conn.execute(f"SELECT id, name FROM users WHERE id IN ({placeholders})", tuple(ids))
```

## Connection hygiene

Read your PostgreSQL **DSN** from an environment variable (`os.environ["DATABASE_URL"]`), never hardcode passwords in Git, and use `with psycopg.connect(dsn) as conn:` (or a **connection pool** in production) so connections close cleanly.
