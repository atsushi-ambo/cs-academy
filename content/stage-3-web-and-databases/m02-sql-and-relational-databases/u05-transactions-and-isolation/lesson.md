# Transactions and isolation

## Why

Moving money between two accounts takes two updates: debit A, then credit B. If the process crashes or hits an error in the middle, money disappears unless both changes succeed or fail together. A **transaction** guarantees that all-or-nothing behavior.

## ACID in practice

- **Atomicity**: Every statement in a transaction commits together, or a **rollback** undoes all of them.
- **Consistency**: Constraints (`CHECK`, `UNIQUE`, foreign keys) remain valid before and after the transaction.
- **Isolation**: Concurrent transactions do not see each other's half-finished work.
- **Durability**: Once `COMMIT` returns, the change survives a crash.

## Transactions in Python `sqlite3`

Use `with conn:` (or explicit `commit()` / `rollback()`):

```python
try:
    conn.execute("UPDATE accounts SET balance = balance - 30 WHERE id = 1")
    conn.execute("UPDATE accounts SET balance = balance + 30 WHERE id = 2")
    conn.commit()
except Exception:
    conn.rollback()
    raise
```

## Avoiding lost updates

Reading a balance in Python, checking `if balance >= amount`, and then writing `balance - amount` back creates a race condition (**lost update**) when two requests run at once. Instead, push the guard into a single atomic SQL statement:

```sql
UPDATE accounts
SET balance = balance - ?
WHERE id = ? AND balance >= ?
```

Checking `cursor.rowcount == 1` tells you atomically whether the withdrawal succeeded.

## Common mistakes

- Committing after each individual statement in a multi-step workflow.
- Forgetting `conn.rollback()` inside an `except` block, leaving partial changes open in the transaction.
- Doing check-then-act in Python instead of an atomic conditional `UPDATE`.
