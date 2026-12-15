# Storage engines: LSM-trees, SSTables, and B-trees

## Why this matters

Every database sits on top of a storage engine that decides how bytes land on disk and how queries find them again.
Choosing between an LSM-tree engine (like RocksDB or Cassandra) and a B-tree engine (like PostgreSQL or InnoDB) directly shapes tail latency, write throughput, and disk wear.

## Two storage architectures

```text
LSM-tree write:  client -> WAL (append) + Memtable -> flush -> SSTable L0 -> compact -> SSTable L1
B-tree write:    client -> WAL (append) -> locate 4KB page -> overwrite page in place (split if full)
```

- **LSM-trees** optimize for write throughput by writing sequentially to immutable sorted files (SSTables) and merging them asynchronously during compaction.
- **B-trees** optimize for predictable reads and in-place transactional updates by keeping each key in one canonical fixed-size page.

## Example

```python
import bisect

keys = [50, 120, 240]
children = ["page-0", "page-1", "page-2", "page-3"]
child = children[bisect.bisect_right(keys, 120)]
print(child)
```

This prints `page-2`. Because `120 >= keys[1]` and `120 < keys[2]`, binary search routes directly to the third child pointer in O(log k) time.

## Common mistakes

- Continuing to search older SSTables after hitting a tombstone (`None`), which resurrects deleted keys.
- Dropping tombstones during partial compaction when older SSTable levels still hold the deleted key.
- Using `<` instead of `<=` on B-tree separator boundaries and routing exact separator matches to the wrong child.

## At work

- Tune LSM-tree compaction budgets and Bloom filter bits per key when p99 read latency spikes.
- Watch disk I/O saturation during major compactions in write-heavy services.
- Keep B-tree fill factor below 100% on randomly inserted keys to reduce frequent page splits.

## Summary

LSM-trees trade background compaction and multi-layer reads for high sequential write throughput, whereas B-trees trade in-place page write amplification for predictable read latency and single-location key storage.

### Model answer

LSM-trees append writes to a WAL and memtable before flushing sorted immutable SSTables, which turns random writes into fast sequential I/O at the cost of background compaction and multi-file reads. B-trees update fixed-size pages in place, providing predictable point-read latency and clean single-location locking for transactions, but suffering higher write amplification when small updates rewrite full pages. Choose LSM-trees for write-heavy workloads and B-trees when predictable read latency and transactional page locks matter most.
