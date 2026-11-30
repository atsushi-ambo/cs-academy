# Practice solutions

## `wait_child`

The check and possible deletion use O(1) average time and O(1) extra space.

## `pipe_read`

A string slice copies bytes. A non-empty read takes O(b) time and space for a buffer of b bytes, including the new buffer.

## `pipe_trace`

Each event takes O(1) apart from building or slicing strings. For e events and at most B buffered bytes, time is O(e × (B + 1)). Working space is O(B). The output also stores read pairs and their returned bytes.

## Next practice

- Merge producer traces
- Count open pipe ends
