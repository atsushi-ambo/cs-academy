# Practice solutions

## `mode_to_symbolic`

Iterate over shifts `(6, 3, 0)` to extract owner, group, and other 3-bit octets, appending `r`/`-`, `w`/`-`, `x`/`-` based on bits 4, 2, and 1.

## `can_access`

Handle root (`proc_uid == 0`) first (`r`/`w` always allowed, `x` requires `mode & 0o111`). For non-root users, select the first matching triplet in strict owner -> group -> other order and test `bool(triplet & bit)`.
