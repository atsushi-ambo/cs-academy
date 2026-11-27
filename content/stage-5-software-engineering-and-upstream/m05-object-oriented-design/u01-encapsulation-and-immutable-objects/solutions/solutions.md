# Practice solutions

## `Port`

One setter holds the whole rule, and `__init__` assigns through it, so the constructor and later changes are checked the same way. The check runs before the store, so a rejected value leaves the old one. Each call takes O(1) time and O(1) space.

## `Server`

The name has only a getter, so it is read-only. The port goes through a validating setter. Tags live in a private list, come in through `add_tag`, and go out as a tuple copy, so no caller holds a handle to the inner list. Reading `tags` copies k tags in O(k) time and O(k) space. Everything else takes O(1) time, except `add_tag`, which scans the list for a duplicate in O(k).

## `Endpoint`

The fields live in private names behind read-only properties, so assignment raises AttributeError. `__eq__` and `__hash__` use the pair of fields, so equal endpoints collapse in a set. The constructor keeps the port invariant true for every object, and `with_port` builds a new object, so the original stays the same. A frozen dataclass would write all of this for you. All operations take O(1) time and O(1) space.

## Next practice

Rewrite one of your own classes so no caller can reach its private list. Then try LeetCode Explore "Hash Table" problems and notice why keys must not change after insertion. Practice names: Design HashSet, Design HashMap.
