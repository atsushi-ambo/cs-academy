# CPU, instructions, and the clock

## Why

Every high-level loop, function call, and `if` statement ultimately runs as machine instructions on a CPU. Knowing how registers, the program counter, and the clock work helps you reason about performance and compiler optimizations.

## Diagram

```text
+---------+     +----------+     +-----------+
|  Fetch  | --> |  Decode  | --> |  Execute  |
| (at PC) |     | (opcode) |     | (ALU/PC)  |
+---------+     +----------+     +-----------+
      ^                                |
      +--------- next PC --------------+
```

## Example

A countdown loop in our tiny ISA:

```text
0: LOAD R0, 3
1: LOAD R1, 1
2: SUB  R0, R1
3: JZ   R0, 5
4: JMP  2
5: HALT
```

## Common mistakes

- Assuming clock frequency (GHz) alone determines speed; instruction count and CPI matter just as much.
- Forgetting that branch instructions overwrite `PC` instead of incrementing it by 1.

## Real-world use

Profilers (`perf`, Instruments) report instructions retired, cycles, and IPC (instructions per cycle) so engineers can tell whether code is CPU-bound or stalled on memory.

## Summary

The CPU repeats fetch-decode-execute on registers guided by `PC`, overlaps work via pipelining, and takes `(Instructions * CPI) / Frequency` seconds to finish.
