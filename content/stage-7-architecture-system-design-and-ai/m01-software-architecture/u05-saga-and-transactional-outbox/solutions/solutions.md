# Solutions

## `run_orchestrated_saga`

Executing each step's `forward_fn` sequentially and recording `(name, compensate_fn)` in `completed_fns` ensures that if any step returns `False` or raises, `reversed(completed_fns)` invokes compensations in exact reverse order. For `k` saga steps, time and extra space are O(k) (excluding step callbacks).

## `record_order_with_outbox`

Wrapping both `INSERT INTO orders` and `INSERT INTO outbox` inside a single explicit SQLite transaction (`BEGIN` / `commit` / `rollback`) ensures neither table ends up with partial state on duplicate primary keys or failures. Time and extra space are O(1).

## `relay_pending_outbox`

Fetching unpublished rows ordered by `id` up to `limit`, publishing each one, and setting `published = 1` before stopping on the first failure preserves delivery order and avoids re-sending committed rows on the next poll. For `n` fetched rows, time and extra space are O(n).

## Next practice

- Add a `compensate` retry counter for compensations that fail transiently
- Support a non-reversible pivot step in `run_orchestrated_saga`
- Add a `published_at` timestamp column to the `outbox` table
