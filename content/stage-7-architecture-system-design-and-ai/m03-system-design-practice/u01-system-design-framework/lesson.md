# A framework for system design interviews

## Why this matters

System design interviews are intentionally open-ended. A clear four-step structure turns a vague prompt into concrete numbers, a clean diagram, and justified trade-offs.

## The four steps

```text
1. Scope & Requirements  -->  2. Capacity Estimation  -->  3. High-Level Design  -->  4. Deep Dive & Bottlenecks
   (functional + NFRs)        (QPS, storage, BW)           (APIs, services, DB)       (cache, shard, SPOF)
```

1. **Scope and requirements**: Ask what the system must do (functional requirements) and how fast, reliable, and large it must be (non-functional requirements).
2. **Capacity estimation**: Convert DAU and requests per user into average QPS, peak QPS, multi-year storage, and bandwidth.
3. **High-level design**: Sketch clients, load balancers, stateless app servers, and storage layers.
4. **Deep dive and bottlenecks**: Compare your estimates against single-node limits. Add caching, replication, or partitioning only where the numbers demand it.

## Example

```python
dau = 1_000_000
avg_qps = (dau * 10) / 86_400
peak_qps = avg_qps * 3
print(round(avg_qps, 2), round(peak_qps, 2))
```

This prints `115.74 347.22`. Even one modest web server can handle ~350 QPS, so you would focus on availability (at least two servers behind a load balancer) rather than exotic sharding.

## Common mistakes

- Jumping straight into microservices or Kafka before estimating whether traffic is 10 QPS or 100,000 QPS.
- Using floor division (`//`) when sizing servers, which under-provisions capacity.
- Multiplying by `cache_hit_rate` instead of `1 - cache_hit_rate` when estimating database read load.

## Summary

Clarify requirements, estimate QPS and storage, sketch the core flow, and use component limits to justify every scaling decision.

### Model answer

First, clarify functional and non-functional requirements so you solve the right problem. Second, run back-of-the-envelope capacity estimations for QPS, storage, and bandwidth. Third, draw the high-level architecture and APIs. Fourth, deep dive into bottlenecks and single points of failure. Estimating capacity early prevents over-engineering and proves with numbers where caching or sharding is required.
