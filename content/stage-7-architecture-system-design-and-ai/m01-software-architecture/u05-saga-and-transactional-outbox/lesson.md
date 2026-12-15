# Saga pattern and transactional outbox

## Why this matters

Distributed services each own their own database, so you cannot wrap an order, a payment, and a shipment inside one local ACID transaction. Sagas keep cross-service workflows consistent via compensating actions, while the transactional outbox guarantees that database writes and domain events never drift apart.

## Orchestrated saga and transactional outbox

```text
[Orchestrator] -> 1. reserve_stock  (comp: release_stock)
               -> 2. charge_card    (comp: refund_card)
               -> 3. book_shipping  (FAILS -> run comps: refund_card, release_stock)

Local DB TX: [ INSERT orders ] + [ INSERT outbox(published=0) ] --commit--> [ Outbox Relay ] -> broker
```

Committing the business row and the outbox event in the same database transaction removes the dual-write crash window.

## Example

```python
completed = ["reserve_stock", "charge_card"]
for step in reversed(completed):
    print("compensate", step)
```

Running compensations in reverse order (`charge_card`, then `reserve_stock`) semantically undoes prior local commits.

## Common mistakes

- Updating the database and then publishing to a message broker outside the transaction (dual-write bug), leaving orphaned state if the process crashes in between.
- Running compensations in forward order instead of reverse order, violating semantic dependencies.
- Forgetting to make compensations and outbox relays idempotent under retries.

## At work

E-commerce checkout, travel booking, and ledger services combine an orchestrated saga (with a non-reversible pivot step such as capturing payment) with a relational `outbox` table polled by a relay worker or CDC stream.

## Summary

Use sagas with reverse compensations to coordinate multi-service transactions, and use a transactional outbox plus idempotent relay to publish events atomically with database state.

### Model answer

Dual-writing directly to a database and a message broker risks crashing between the two operations, leaving state committed without an event or an event published for a rolled-back write. A transactional outbox stores the domain change and outbox event in one atomic database transaction for a relay to publish reliably, while a saga coordinates multi-service steps by running compensating transactions in reverse order when a step fails.
