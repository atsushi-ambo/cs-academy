# OLTP, OLAP, and columnar storage

## Why this matters

Running heavy analytical queries directly against a row-oriented OLTP database starves user-facing traffic and wastes disk bandwidth reading unneeded columns.
Modern analytics platforms (BigQuery, ClickHouse, Parquet, DuckDB) separate OLAP workloads and store data by column to achieve orders-of-magnitude faster scans.

## Row vs columnar layout

```text
Row store:     [row0: id, country, amount, notes] [row1: id, country, amount, notes] ...
Column store:  country: [US, JP, JP, ...] | amount: [50, 120, 80, ...] | notes: [...]
```

When a query computes `SUM(amount) WHERE country = 'JP'`, a row store reads `id` and `notes` for every row, whereas a column store reads only `country` and `amount`.

## Example

```python
def rle_encode(values):
    runs = []
    for v in values:
        if runs and runs[-1][0] == v:
            runs[-1] = (v, runs[-1][1] + 1)
        else:
            runs.append((v, 1))
    return runs

print(rle_encode(["JP", "JP", "JP", "US", "US"]))
```

This prints `[('JP', 3), ('US', 2)]`. Sorting a column before encoding turns scattered duplicates into long runs that compress tightly.

## Common mistakes

- Sorting one column independently of the others, which scrambles row alignment across columns.
- Using columnar storage for high-frequency single-row updates (updating one row touches every column file).
- Forgetting to handle empty result sets when computing averages or ratios.

## At work

- Partition and cluster Parquet or BigQuery tables by `event_date` and high-selectivity filter columns to maximize pruning and RLE.
- Keep OLTP databases focused on live transactions and stream data into an OLAP warehouse via ETL or CDC.
- Project only the columns you need (`SELECT col1, col2`) rather than `SELECT *` on columnar stores.

## Summary

OLTP favors row-oriented storage for fast single-record access, while OLAP favors columnar storage for column pruning, high RLE compression on sorted columns, and cache-friendly vectorized aggregations.

### Model answer

OLTP systems handle high-concurrency point reads and writes on individual records, where row-oriented storage keeps all fields of a row together. OLAP workloads scan millions of rows while touching only a handful of columns, so columnar storage lets the engine prune unused columns and cut disk I/O dramatically. Storing homogeneous column values together—especially after sorting—also enables run-length encoding (RLE) and tight CPU-cache scans.
