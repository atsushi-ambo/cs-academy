# Locks and deadlocks

## Why

Locks protect shared data from race conditions, but acquiring multiple locks carelessly can freeze your entire program in a deadlock. Knowing how to spot wait-for cycles and enforce lock ordering keeps concurrent code both safe and live.

## Diagram

```text
Deadlock (circular wait):
  T1 --holds--> Lock A <--wants-- T2
  T1 --wants--> Lock B <--holds-- T2

Fix (lock ordering A before B):
  T1: acquire(A) -> acquire(B) -> work -> release(B) -> release(A)
  T2: acquire(A) -> waits until T1 finishes -> acquire(B) -> work
```

## Example

```python
import threading

def transfer(a, b, amount):
    first, second = (a, b) if a.id < b.id else (b, a)
    with first.lock:
        with second.lock:
            if a.balance >= amount:
                a.balance -= amount
                b.balance += amount
```

## Common mistakes

- Acquiring locks without `with` (or `try/finally`), leaving a lock permanently held when an exception occurs.
- Locking `src` then `dst` directly, which deadlocks whenever `transfer(A, B)` and `transfer(B, A)` overlap.

## Real-world use

Database engines run deadlock detectors (finding cycles in a wait-for graph and aborting one transaction), while application and kernel code rely on strict lock hierarchies.

## Summary

Use `with lock:` for exception-safe mutual exclusion, detect deadlocks via wait-for graph cycles, and break circular wait with a global lock ordering.
