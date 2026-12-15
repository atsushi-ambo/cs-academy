# Hands-on lab: observe rollback and isolation in SQLite

Run a short script in your terminal to test commit, rollback, and savepoints on a temporary SQLite file:

```sh
python3 -c '
import sqlite3, tempfile, os

path = os.path.join(tempfile.gettempdir(), "tx_lab.db")
if os.path.exists(path):
    os.remove(path)

c1 = sqlite3.connect(path)
c2 = sqlite3.connect(path)
c1.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
c1.execute("INSERT INTO accounts VALUES (1, 100), (2, 50)")
c1.commit()

# Uncommitted change in c1 is not visible to c2 (no dirty read)
c1.execute("UPDATE accounts SET balance = balance - 40 WHERE id = 1")
print("c2 before commit:", c2.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0])

c1.rollback()
print("c1 after rollback:", c1.execute("SELECT balance FROM accounts WHERE id = 1").fetchone()[0])
c1.close(); c2.close(); os.remove(path)
'
```

Confirm `c2 before commit: 100` (no dirty read) and `c1 after rollback: 100`.
