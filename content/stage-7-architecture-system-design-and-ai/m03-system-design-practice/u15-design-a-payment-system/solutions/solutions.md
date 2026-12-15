# Solutions

## `record_transfer`

Validate distinct non-empty account names, non-empty `tx_id`, and positive integer `amount_cents`, then append balanced `-amount_cents` and `+amount_cents` entries. Runs in O(1) time.

## `verify_ledger_balanced`

Group `delta_cents` by `tx_id` and confirm every transaction sums to `0`. Runs in O(N) over `N` ledger rows.

## `execute_idempotent_payment`

Check `idempotency_store` for `key`. If present, verify `amount_cents` matches (raising `ValueError` on mismatch) and return a copy with `"replayed": True`. Otherwise store and return the new receipt with `"replayed": False`. Runs in O(1) average time.

## Next practice

- Compute per-account balances from an append-only ledger
- Model a refund as a new reversing transaction instead of mutating past entries
