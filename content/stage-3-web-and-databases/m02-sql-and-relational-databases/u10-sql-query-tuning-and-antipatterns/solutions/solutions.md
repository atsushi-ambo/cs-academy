# Solutions

## `find_orders_in_month_sargable`

Converting `"YYYY-MM"` into half-open ISO date bounds `[start, end)` (including December-to-January year rollover) lets SQLite evaluate `created_at >= ? AND created_at < ?` as a sargable index range `SEARCH` instead of scanning every row through `substr()`. Query setup takes O(1) time and index lookup runs in O(log n + k) for `k` matching rows.

## `batch_customer_totals`

Pre-populating `totals` with `0` for each requested ID and running a single parameterized `WHERE customer_id IN (...) GROUP BY customer_id` query eliminates N+1 round trips while safely returning `{}` on an empty ID list. For `c` customer IDs and `m` matched rows, work takes one SQL round trip and O(c + m) memory.

## `migrate_eav_to_typed`

Grouping EAV triples by `entity_id` in Python lets us validate required fields (`sku`, non-negative integer `price_cents`) and normalize boolean strings (`in_stock`) before inserting clean typed rows into `products`. For `r` EAV rows, time and extra space are O(r).

## Next practice

- Add a composite covering index `(created_at, id, total_cents)` for `find_orders_in_month_sargable`
- Chunk `batch_customer_totals` if `customer_ids` exceeds SQLite's parameter limit
- Enforce `CHECK (price_cents >= 0)` directly in the `products` DDL
