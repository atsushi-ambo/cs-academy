# Solutions

## `PrefixFormatter`

A new object adds a formatting option. Joining strings of lengths p and m takes O(p + m) time and output space in the worst case.

## `MemorySink`

Each write stores one reference. It takes O(1) amortized time. The sink uses O(n) list space after n writes.

## `AlertService`

The service coordinates the two calls through their interfaces. Its own overhead is O(1) time and space beyond formatting and writing.

## Next practice

- Swap a Queue Formatter
- Design a Small Storage Interface
