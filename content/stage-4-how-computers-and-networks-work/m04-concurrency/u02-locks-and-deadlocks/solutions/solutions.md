# Practice solutions

## `has_deadlock`

Build the wait-for map `waits_on[tid] = holds[lock]` for every thread waiting on a held lock. Walk outgoing edges from each thread with a per-walk `seen` set; revisiting a thread means a cycle (deadlock) exists.

## `apply_transfers`

Copy `balances`, record each transfer's sorted lock pair `(min, max)`, and validate `src != dst`, `amount > 0`, account existence, and sufficient funds before moving money.
