# Practice solutions

## `run_cpu`

Maintain `regs` and `pc`, fetching `program[pc]` each iteration. Arithmetic and `LOAD` increment `pc`, `JMP` and `JZ` update `pc` directly, and `HALT` stops the loop.

## `cpu_metrics`

Sum the instruction counts and `count * cpi_table[op]` for total cycles, then divide `total_cycles` by `ghz` to obtain execution time in nanoseconds.
