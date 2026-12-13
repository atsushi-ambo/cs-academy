# Transaction isolation: MVCC, snapshot isolation, and write skew

## Why this matters

Weak isolation levels hide race conditions that only appear under production concurrency—double-spent balances, double-booked meeting rooms, or violated business invariants.
Knowing exactly what MVCC snapshot isolation prevents (and what it allows) tells you when `REPEATABLE READ` is enough and when you need explicit locks or `SERIALIZABLE`.

## MVCC visibility and write skew

```text
Key "alice":  (tx1: True) -> (tx5: False, committed)
Key "bob":    (tx1: True) -> (tx6: False, committed)

tx5 (snapshot=4): reads {alice, bob} -> writes {alice}   \  disjoint writes!
tx6 (snapshot=4): reads {alice, bob} -> writes {bob}     /  both commit -> write skew
```

Each transaction sees a frozen snapshot via MVCC, so readers never block writers.
Because `tx5` and `tx6` update different keys, first-committer-wins does not detect a conflict even though their combined commits break the invariant.

## Example

```python
versions = [(1, 100), (4, 150), (7, 200)]
committed = {1, 4}
snapshot = 6
visible = [(tx, val) for tx, val in versions if tx <= snapshot and tx in committed]
print(max(visible, key=lambda p: p[0])[1])
```

This prints `150` (`tx4`). Version `tx7` is both after the snapshot and uncommitted.

## Common mistakes

- Assuming PostgreSQL's `REPEATABLE READ` (snapshot isolation) prevents all concurrency bugs, including write skew.
- Trying to use `SELECT ... FOR UPDATE` on a range query where no rows exist yet (phantoms cannot be locked if there is no row to lock).
- Forgetting to check `txid in committed` when reasoning about MVCC visibility.

## At work

- Use atomic SQL updates (`UPDATE accounts SET balance = balance - 10 WHERE id = 1 AND balance >= 10`) or unique constraints whenever an invariant maps to a single key.
- Use `SELECT ... FOR UPDATE` on existing rows or upgrade to `SERIALIZABLE` when enforcing multi-row invariants.
- Always implement retry loops for serialization/conflict failures (`SQLSTATE 40001`).

## Summary

MVCC enables non-blocking snapshot isolation that prevents dirty reads, read skew, and same-row lost updates, but disjoint-key write skew and phantoms require row locks, unique constraints, or serializable isolation.

### Model answer

MVCC keeps multiple transaction-tagged versions of each row so a transaction reads the latest committed version at or before its snapshot ID without blocking writers. Snapshot isolation eliminates dirty reads, read skew, and same-row lost updates when paired with first-committer-wins conflict checks. However, write skew can still happen when two concurrent transactions read overlapping rows to check a shared invariant and then write to disjoint keys, so neither triggers a same-row write conflict.
