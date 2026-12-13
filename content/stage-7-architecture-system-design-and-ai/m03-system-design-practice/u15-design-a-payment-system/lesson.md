# Design a payment system and double-entry ledger

## Why this matters

In payments, losing a single cent or charging a customer twice destroys trust and violates financial regulations. Correctness relies on exact integer math, idempotency, append-only double-entry ledgers, and external reconciliation.

## Payment flow

```text
Client (Idempotency-Key) --> Payment Service --> DB (Idempotency + Double-Entry Ledger)
                                  |
                                  v
                             PSP (Stripe/Adyen) --webhook--> Payment Service
                                  \--nightly settlement file--> Reconciliation Job
```

## Key design decisions

- **Integer minor units**: Store `$19.99` as `1999` cents (or `Decimal` during parsing) — never binary `float`.
- **Append-only double-entry ledger**: Every transaction writes matching debit (`-amount`) and credit (`+amount`) rows so every `tx_id` sums to `0`. Refunds are new reversing entries, never `UPDATE` or `DELETE`.
- **Idempotency keys**: Deduplicate retries safely; reject the same key if the amount or currency differs.
- **Reconciliation**: Compare external PSP settlement files against the internal ledger nightly to catch dropped webhooks or silent mismatches.

## Common mistakes

- Updating a `balance` column directly without an audit ledger.
- Using `float` for currency arithmetic or `int(float(s) * 100)` for parsing.
- Allowing a client retry to trigger a second PSP charge.

## Summary

Use integer cents, enforce idempotency keys on every charge endpoint, record immutable balanced debit/credit pairs in a double-entry ledger, and reconcile against PSP statements.

### Model answer

Payment systems represent money in integer minor units such as cents because binary floats introduce rounding errors like 0.1 + 0.2 != 0.3. Every transfer is written to an append-only double-entry ledger as a matching debit and credit that sum to zero, giving an immutable audit trail for nightly PSP reconciliation. On the API boundary, client-supplied idempotency keys let the server safely replay the original receipt on network retries while rejecting accidental key reuse with a different amount.
