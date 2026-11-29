# Memory hierarchy and caches

## Why

A CPU reads memory often. A small, fast copy near the CPU saves time when it reads the same area again.
Registers hold values for instructions. Caches keep copies of memory. RAM holds active data.
An SSD keeps files when power is off.

## Diagram

```text
CPU read -> L1 -> L2 -> L3 (if present) -> RAM
            hit stops the search at that level
```

The arrows show a simplified search. Each miss moves the search to the next level.
An SSD is a separate file storage layer, managed by the OS.

## Example

Use four bytes per line and two slots. For addresses 0, 3, 8, 0, follow this trace.

| Address | Line | Slot | Result |
|---|---|---|---|
| 0 | 0 | 0 | Miss. Store line 0. |
| 3 | 0 | 0 | Hit. Keep line 0. |
| 8 | 2 | 0 | Miss. Replace line 0 with line 2. |
| 0 | 0 | 0 | Miss. Replace line 2 with line 0. |

## Common mistakes

A full slot can miss. Compare the whole line number.
Use division for the line number, then remainder for the slot.
The simulator studies reads and a single cache. Real CPUs can use several slots for a given line.

## Real-world use

Scanning a contiguous byte buffer often reuses each line before moving to the next one.
For example, a log reader can scan a buffer in the order of its byte addresses.
Actual speed depends on the hardware and the work done per read.

## Summary

Nearby bytes share a line. A hit uses the saved line. A miss can evict another line.

### Model explanation

Addresses 0 and 3 are both in line 0 when a line holds four bytes. Address 8 is in line 2, which uses the same slot in a two-slot cache. Reading 8 evicts line 0, so the next read at 0 misses.
