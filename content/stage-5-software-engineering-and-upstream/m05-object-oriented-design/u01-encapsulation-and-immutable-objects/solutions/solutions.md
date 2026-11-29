# Practice solutions

## `Port`

One setter holds the whole rule, and `__init__` assigns through it, so the constructor and later changes are checked the same way. The check runs before the store, so a rejected value leaves the old one. Each call takes O(1) time and O(1) space.

## `Server`

The name has only a getter, so it is read-only. The port goes through a validating setter. Tags live in a private list, come in through `add_tag`, and go out as a tuple copy, so no caller holds a handle to the inner list. Reading `tags` copies k tags in O(k) time and space. Each `add_tag` checks the current list in O(k) time. Building a server from k distinct tags therefore takes Θ(k²) comparisons and O(k) space.

## `Endpoint`

The frozen dataclass blocks ordinary assignment and compares and hashes the two immutable fields. The generated constructor calls `__post_init__` to check the port. `with_port` builds a new endpoint. Port validation and replacing it take O(1) time and auxiliary space. Formatting an address takes O(h) time and output space for a host of length h.

## Next practice

Rewrite one of your own classes so no caller can reach its private list. Then try LeetCode Explore "Hash Table" problems and notice why keys must not change after insertion. Practice names: Design HashSet, Design HashMap.
