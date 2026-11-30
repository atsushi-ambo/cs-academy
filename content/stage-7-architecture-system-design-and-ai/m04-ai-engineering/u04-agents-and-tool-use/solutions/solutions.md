# Solutions

## `lookup_room`

The default applies only when a key is missing. The lookup keeps the dictionary as it is.
With k characters in the room key, hashing costs O(k) at most for the key.
The dictionary lookup is O(1) on average after hashing. Extra space is O(1).

## `run_tool`

This function has one clear entry for tool calls. A known tool can still have a bad argument.
With k characters in room, validation takes O(k) time and O(k) space in the worst case.
The read-only lookup does not copy the room dictionary.

## `make_observation`

Both strings are put into the result as they are. Each call creates its own dictionary.
There are always three fields. The work and extra space are both O(1).

## `answer_visitor`

The app owns the tools and the stopping rules. Each successful call adds exactly two history entries.
With r rounds, the loop adds O(r) entries. App work takes O(r + k) time for k argument characters processed.
These bounds exclude work inside the model. Passing the history list itself avoids repeated list copies.

## Next practice

- Track two tool call IDs
- Stop after invalid arguments
- Answer from a read-only timetable
