# Practice solutions

## `implies_all`

An implication `p -> q` is equivalent to `(not p) or q`. Checking it across all pairs with `all(...)` handles empty inputs naturally via vacuous truth in O(n) time and O(1) extra space.

## `permission_diff`

Converting both inputs to sets takes O(n + m) time. Set differences `req - gr` and `gr - req` compute missing and extra permissions directly, and `sorted(...)` produces deterministic lists.

## `classify_users`

Using Python set operators `&` (intersection), `-` (difference), and `|` (union) expresses each category clearly without nested loops.
