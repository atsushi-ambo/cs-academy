# Solutions

## `count_tokens`

Splitting without a separator skips empty pieces. It also leaves commas and other marks in place.
For n characters, this solution uses O(n) time and O(n) extra space for the pieces.

## `choose_next`

Walking the keys once is enough. A strict comparison preserves the first winner in a tie.
For k candidate tokens, this uses O(k) time and O(1) extra space.

## `fit_history`

Every line costs at least one token, so a line that fails also rules out a longer suffix.
Let n be the characters inspected and k the kept lines. Time is O(n + k).
Extra space is O(k) for the slice plus the pieces of the largest line split.

## `complete`

The loop uses only available room. A full window or missing score row ends generation.
Let n be prompt characters and c be the total candidate entries visited, counting repeated visits.
Time is O(n + t + c) for t lookups. Space is O(n + t) including the split and the new tokens.

## Next practice

- Token budget for three alerts
- Stop a repeating completion
- Compare two prompt examples
