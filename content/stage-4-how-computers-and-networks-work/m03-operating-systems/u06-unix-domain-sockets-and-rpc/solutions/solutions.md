# Practice solutions

## `collect_frames`

Joining once avoids copying the same unfinished message after every chunk. For c chunks and n characters, time is O(c + n + 1) and space is O(n + 1). A live receiver would process complete frames as they arrive.

## `dispatch`

The dispatcher checks a fixed set of methods. For fixed-width integers and method names, time and extra space are O(1).

## `deliver`

One pass over r replies takes O(r) average time with fixed-size IDs. The output uses O(m) space for m matches, and working space apart from it is O(1).

## Next practice

- Length-prefixed messages
- Out-of-order reply matching
