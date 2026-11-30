# Solutions

## Define the wire shape (`make_payload`)

Use a list to match the JSON array after reading. Do not sort or remove repeats.
For n hosts, copying the list takes O(n) time and O(n) extra space.

### Next practice

- Encode a check with several tags

## Write an integration check for a store (`check_round_trip`)

One round trip checks both directions. The grader also tests wrong hosts and a bool in the count field.
Time and extra space are O(1) for this fixed fixture, excluding the injected store's own overhead.

### Next practice

- Catch a store that drops empty lists

## Project: publish a snapshot (`publish_snapshot`)

The return value crosses both the write and read boundaries.
For n checks, counting takes O(n) time and a fixed number of counters.
The snapshot stores two counts and no per-check rows. Its text uses O(log(n + 2)) digits.

### Next practice

- Save two snapshots and compare failure counts
