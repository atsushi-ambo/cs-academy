# Practice solutions

## `audit_heap`

Track `live` and `freed` pointer sets while replaying `(op, ptr)` events. Record `"use-after-free"`, `"invalid-access"`, `"double-free"`, or `"invalid-free"` on violations, ignore `free(None)`, and return any remaining `sorted(live)` pointers as leaks.

## `first_fit_alloc`

Copy `free_blocks` and find the first `(start, length)` with `length >= size`. Remove it on an exact fit or shrink it to `(start + size, length - size)`, returning `(start, new_free_blocks)`. Return `(None, list(free_blocks))` if no block fits.
