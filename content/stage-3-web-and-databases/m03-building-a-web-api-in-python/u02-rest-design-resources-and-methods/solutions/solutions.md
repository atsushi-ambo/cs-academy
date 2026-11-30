# Solutions

## `read_ticket`

A missing key is different from a present key with an empty title. Build the response from the key and title.
A dictionary lookup costs O(1) average time and the fixed-size response uses O(1) space.

## `create_ticket`

Store the title and build the item URL. A real API needs an ID source that stays unique across requests.
In this model, the caller already has an unused ID.
Dictionary assignment is O(1) on average. Formatting an ID of d digits adds O(d) time and space.

## `delete_ticket`

Delete the matching key regardless of the title. This makes repeated calls leave the same resource state.
Lookup and removal take O(1) average time and O(1) extra space.

## Next practice

- A collection reader
- A repeatable ticket replacement
