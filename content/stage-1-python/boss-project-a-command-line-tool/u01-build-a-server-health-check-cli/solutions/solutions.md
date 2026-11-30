# Solutions

## Parse and validate one saved health sample (`parse_sample`)

Python's decoder accepts bare `NaN`, `Infinity`, and `-Infinity` by default.
Give `json.loads` a `parse_constant` function that raises `ValueError` for these spellings.
The decoder checks the whole line before we read the fields we need.
For a line of length n with ordinary bounded fields, parsing and checking take O(n) time and space.

### Next practice

- Parse a check with a latency field

## Count healthy and unhealthy samples (`summarize_samples`)

There is one vote per sample. A repeated host can have a different result on its next check.
For n samples, counting takes O(n) time and a constant number of counters.

### Next practice

- Summarize counts by status family

## Boss project: build the server health-check CLI (`main`)

The function handles shell rules and leaves parsing and counting to the helpers.
For B input characters in ordinary bounded records, the work takes O(B) time.
This version keeps parsed pairs and host names, using O(B) extra space in the worst case.

### Next practice

- Stream health counts without keeping sample rows
