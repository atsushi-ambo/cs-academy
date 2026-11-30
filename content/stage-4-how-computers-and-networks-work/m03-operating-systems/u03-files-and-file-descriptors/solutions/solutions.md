# Practice solutions

## `read_record`

Slicing k bytes takes O(k) time and O(k) result space. The model updates the offset with O(1) extra space.

## `lowest_free`

If the first free number is g, the search makes g + 1 key checks. It takes O(g + 1) average time and O(1) extra space.

## `FileTable`

For first free number g, open and dup take O(g + 1) average time. Read takes O(k) time and result space for k bytes. Close takes O(1) average time. The table needs one entry per FD and one record per distinct open that still has a link.

## Next practice

- Two independent opens
- Redirect both standard output streams
