# Design an online stock-trading platform and order book

## Why this matters

An online stock-trading platform handles strict financial invariants under sub-millisecond latency expectations. If two buy orders hit the last shares at the best ask price simultaneously, the exchange must resolve them deterministically, never overfill a share, and broadcast identical market data to every participant.

## Trading architecture

```text
Client --> Order Gateway (Auth + Risk Check) --> Sequencer (seq per symbol)
                                                       |
                                                       v
Market Data Feed <-- Matching Engine (In-Memory Order Book) --> Execution Ledger
```

## Key design decisions

- **Price-time priority**:
  - **Bids (buy side)** rank highest price first; ties break by earliest sequence number (`seq`).
  - **Asks (sell side)** rank lowest price first; ties break by earliest sequence number (`seq`).
- **Crossing and execution price**: An incoming limit buy matches resting asks whenever `ask_price <= buy_limit_price`, executing at the **resting ask's price**. Any unfilled remainder stays on the bid side of the book (**partial fill**).
- **Single-writer matching per symbol**: Partitioning the **matching engine** by ticker symbol (e.g., one single-threaded event loop per shard) eliminates cross-thread locks on the hot path and keeps matching deterministic.
- **Sequencer and replay**: Assigning monotonic `seq` IDs in an append-only log allows a failed matching engine instance to rebuild its exact in-memory **order book** by replaying events.
- **Exact integer minor units**: Store prices, spreads, and fees in integer cents (or ticks/basis points) rather than floats.

## Common mistakes

- Running database row locks inside the matching hot path, limiting throughput to a few thousand orders per second.
- Charging or matching using binary `float` prices instead of integer cents or ticks.
- Executing a crossing limit order at the incoming aggressive price instead of the resting order's price.

## Summary

Partition matching engines by ticker symbol, assign deterministic sequence numbers, maintain bid/ask queues by price-time priority using integer prices, and publish executions asynchronously to persistence and market data streams.

### Model answer

A trading platform achieves determinism and low latency by partitioning its in-memory matching engines by ticker symbol behind a sequencer that assigns monotonic sequence numbers. Each order book ranks bids highest-price-first and asks lowest-price-first, breaking ties by earliest sequence number under price-time priority. When an incoming limit order crosses the spread, it executes at the resting order's price, supports partial fills, and persists executions asynchronously via an append-only log.
