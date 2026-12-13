# Hands-on · run an atomic SQLite outbox and saga compensation

This is optional. Use any terminal with Python 3 installed.

## 1. Verify atomic rollback of orders + outbox in SQLite

```sh
python3 -c '
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE orders (id TEXT PRIMARY KEY, total INTEGER)")
conn.execute("CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT, published INTEGER)")
try:
    with conn:
        conn.execute("INSERT INTO orders VALUES (?, ?)", ("ord-1", 500))
        conn.execute("INSERT INTO outbox (order_id, published) VALUES (?, 0)", ("ord-1",))
        raise RuntimeError("crash before commit")
except RuntimeError:
    pass
print("orders:", conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
print("outbox:", conn.execute("SELECT COUNT(*) FROM outbox").fetchone()[0])
'
```

Both counts print `0` because the SQLite transaction rolled back both tables together.

## 2. Trace reverse compensation in a saga

```sh
python3 -c '
done = []
for name, ok in [("reserve", True), ("charge", True), ("ship", False)]:
    if ok:
        done.append(name)
    else:
        print("failed:", name, "compensate:", list(reversed(done)))
        break
'
```

Verify that `charge` is compensated before `reserve`.

- [ ] Run the SQLite rollback check and confirm both counts stay `0`.
- [ ] Run the saga trace and verify reverse compensation order `['charge', 'reserve']`.
