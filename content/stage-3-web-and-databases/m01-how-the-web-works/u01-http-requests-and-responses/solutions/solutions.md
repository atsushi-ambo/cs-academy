# Solutions: HTTP requests and responses (curl hands-on)

## `request_parts`

The list keeps each field in its original order. Splitting takes O(n) time and O(n) space for a line of n characters.

Next practice: Pick the Path from a Log Line.

## `header_value`

Header names have no case distinction. The first colon is enough to separate name and value. The scan takes O(n) time for n input characters. It keeps at most O(k) extra space for the longest inspected line or name.

Next practice: Find a Header in a Log.

## `response_summary`

Each split keeps the relevant part of the message intact. The work takes O(n) time and O(n) extra space for n characters.

Next practice: Group Response Logs by Status.
