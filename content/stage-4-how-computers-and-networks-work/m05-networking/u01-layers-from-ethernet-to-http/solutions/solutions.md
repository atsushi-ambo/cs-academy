# Solutions

## `wrap_layers`

Each new pair keeps a reference to the earlier result. The last pair is the outside.

O(h) time and O(h) space for h new layers.

## `read_status`

Split separates the status token from the reason phrase. This model assumes a valid status token when present.

O(n) time and space in the length of the line.

## `first_failed`

The first false value is the lowest failed check in this model. Later results cannot move it.

O(1) time and space for four checks. In a variable-length checklist the scan takes O(n) time.

## Next practice

- Layer Trace for a Status Page
- First Failed Layer
