# Practice solutions

## `read_via_pointer`

Compute each element's address as `base + i * elem_size` for `i` in `range(count)` and read `mem[addr]`. Missing addresses raise `KeyError`.

## `follow_chain`

Start at `start_ptr` and perform `hops` dereferences, returning `None` immediately if the current pointer is `None` or not present in `mem`.
