# Back-of-the-envelope capacity estimation

## Why this matters

Capacity estimation turns vague requirements ("10 million users") into concrete engineering constraints (QPS, disk terabytes, RAM gigabytes, and network bandwidth). You do not need four decimal places; getting the right order of magnitude in two minutes guides every downstream choice.

## Core formulas

```text
Average QPS  = (DAU * actions_per_user) / 86,400
Peak QPS     = Average QPS * peak_multiplier   (typically 2x to 3x)
Storage (GB) = daily_records * bytes_per_record * 365 * years * replicas / 10^9
Cache (GB)   = daily_reads * payload_bytes * 0.20 / 10^9
Bandwidth    = QPS * average_payload_bytes
```

## Reference numbers to memorize

- **Time**: `1 day = 86,400 s` (~`10^5 s`), `1 year ≈ 3.15 * 10^7 s`.
- **Binary powers**: `2^10 = 1 KiB`, `2^20 = 1 MiB`, `2^30 = 1 GiB`, `2^40 = 1 TiB`.
- **Latency**: RAM ~100 ns, NVMe SSD ~100 us (1,000x slower), cross-region network ~100 ms (1,000x slower than SSD).

## Common mistakes

- Forgetting to multiply storage by the **replication factor** (typically 3x).
- Sizing servers only for average QPS and crashing during evening or launch spikes.
- Confusing bits (`Mbps`) with bytes (`MB/s`) — 1 byte equals 8 bits.

## Summary

Always state your assumptions out loud, round cleanly, compute QPS, storage, cache, and bandwidth, and tie each number back to a design decision (caching, sharding, or CDN).

### Model answer

Estimating average and peak QPS quickly shows whether a single server can handle traffic or if load balancers and horizontal scaling are required. Projecting daily bytes over several years with 3x replication reveals when a single database node will run out of disk and need sharding or object storage. Applying the 80/20 rule sizes the hot working set so we can keep frequent reads in RAM instead of hitting SSDs that are roughly 1,000x slower.
