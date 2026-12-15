# Design a hotel and ticket reservation system

## Why this matters

When hundreds of travelers or concertgoers click "Book" on the last remaining room or front-row seat at the same second, naive read-then-write database queries cause overselling. A reliable reservation system coordinates concurrency control, temporary checkout holds, and retry-safe confirmations without locking out legitimate buyers.

## Reservation lifecycle

```text
Search / Browse --> Place Soft Hold (TTL = 600s) --> Checkout & Payment
                           |                                |
                    [TTL expires]                  [Idempotency-Key]
                           v                                v
                   Inventory Released              Confirmed Booking
```

## Key design decisions

- **Optimistic vs. pessimistic locking**:
  - **Optimistic locking** adds a `version` column and executes `UPDATE ... SET available = available - qty, version = version + 1 WHERE version = expected_version AND available >= qty`. It excels when contention is low to moderate (hotel room types).
  - **Pessimistic locking** (`SELECT ... FOR UPDATE`) serializes access at the database row level and avoids retry storms when contention is extreme (a hyped concert drop).
- **Soft holds with TTL**: Holding a room or seat during checkout prevents another user from stealing it mid-payment, while a strict **TTL** (`expires_at > now_ts`) ensures abandoned carts automatically return to the available pool.
- **Inventory pools vs. seat maps**: Hotels group interchangeable rooms into an **inventory pool** per room type and date, whereas concerts or airlines track individual seat IDs.
- **Overbooking vs. strict caps**: Hotels often configure a small **overbooking** buffer (e.g., 5%) to offset historical no-shows; assigned event seating enforces a strict zero-oversell cap.
- **Idempotent confirmation**: Network timeouts after payment must never create two bookings; storing an **idempotency key** lets retries replay the confirmed booking or reject mismatched payloads.

## Common mistakes

- Checking `available >= qty` in application memory before running an unguarded SQL `UPDATE`.
- Holding inventory forever when a user closes their browser tab before paying.
- Rejecting a retried confirmation request instead of replaying the existing reservation.

## Summary

Combine atomic version-checked updates (or row locks under high contention), TTL-bounded soft holds, and idempotent confirmation endpoints to prevent overselling and duplicate bookings.

### Model answer

Reservation systems prevent overselling by using optimistic locking (checking an expected version and remaining capacity atomically) or pessimistic row locks under extreme contention. During checkout, a short-lived soft hold with a TTL temporarily reserves the inventory and automatically frees it if the buyer abandons payment. Finally, confirmation endpoints require an idempotency key so retried requests replay the original booking rather than creating duplicates.
