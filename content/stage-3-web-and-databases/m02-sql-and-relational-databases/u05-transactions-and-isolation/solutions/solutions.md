# Solutions: Transactions and isolation

## `transfer_funds`

Both updates happen before a single `conn.commit()`. Checking `rowcount == 1` on both the conditional debit and the destination credit guarantees that missing accounts or insufficient balances trigger `conn.rollback()` and leave both rows untouched.

## `withdraw_if_enough`

Putting `balance >= ?` inside the `WHERE` clause makes the check and debit a single atomic database operation, preventing concurrent lost updates. Returning `cur.rowcount == 1` reports whether the debit occurred.

## `batch_insert_atomic`

Inserting every row before committing ensures that a constraint failure on a later row triggers `conn.rollback()`, leaving zero partial rows from the failed batch.
