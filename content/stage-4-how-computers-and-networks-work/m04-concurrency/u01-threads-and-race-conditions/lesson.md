# Threads and race conditions

## Why

Threads let one program perform multiple tasks concurrently within a shared memory space. Understanding how instruction interleavings cause lost updates and check-then-act races is essential before reaching for locks or parallel pools.

## Diagram

```text
Thread A                shared = 0              Thread B
--------                ----------              --------
load -> 0                                       load -> 0
add 1 -> 1                                      add 1 -> 1
store 1   ---------->   shared = 1
                        shared = 1  <---------- store 1   (lost update!)
```

## Example

Safe map-reduce pattern in Python:

```python
from concurrent.futures import ThreadPoolExecutor

def count_chunk(text):
    counts = {}
    for ch in text.lower():
        if ch.isalpha():
            counts[ch] = counts.get(ch, 0) + 1
    return counts

with ThreadPoolExecutor(max_workers=2) as pool:
    partials = list(pool.map(count_chunk, ["Hello", "World"]))
```

## Common mistakes

- Assuming `x += 1` or `if bal >= amt: bal -= amt` is atomic.
- Thinking Python's GIL eliminates race conditions—thread switches still occur between bytecodes.

## Real-world use

High-throughput servers, parallel log analyzers, and web backends either isolate per-worker state and merge results or guard shared state with locks.

## Summary

A data race occurs when two threads access the same memory concurrently and at least one writes. Eliminate races by avoiding shared mutable state (thread-local + merge) or synchronizing critical sections.
