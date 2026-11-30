# Solutions

## `leaf_ok`

Membership checks the whole name. The time comparison includes both endpoints.

O(n) time and O(1) extra space for n name entries of bounded length.

## `path_ok`

Each certificate must link to the next one. The last certificate is trusted through the trust store. Example: ['leaf', 'root'], [('leaf', 'root')], ['root'] gives True.

O(t + c × v + c) time for t trusted IDs, c chain entries, and v verified pairs in a list. Extra space is O(1).

## `certificate_result`

Ordering gives operators a consistent first diagnostic. Production implementations can report other details too.

O(1) time and O(1) extra space.

## Next practice

- Missing Intermediate Certificate
- Certificate Validity at Both Edges
