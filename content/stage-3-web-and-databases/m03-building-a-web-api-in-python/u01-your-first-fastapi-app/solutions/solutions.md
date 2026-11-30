# Solutions

## `find_handler`

Use both fields as a key. A dictionary lookup takes O(1) average time for fixed-size keys.
It uses O(1) extra space.

## `request_path`

Split at the first question mark. The first part exists even when there is no question mark.
For n characters, splitting takes O(n) time and O(n) extra space in the worst case.

## `respond`

Look up the handler before calling it. A known path with another method is 405, an unknown path is 404. Serialize successful results and error bodies in the same format.
For fixed-size route keys, lookup is O(1) on average. For flat data with b JSON characters, serialization takes O(b)
time and space. The handler has its own cost.

## Next practice

- Room-hours defaults
- A JSON maintenance notice
