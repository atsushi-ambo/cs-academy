# Solutions

## `lookup_addresses`

Returning a copy lets a caller change the result without editing the table. For a addresses and a name of length n, average time is O(n + a) and extra space is O(a).

## `certificate_status`

The caller gets a distinct reason for the first failed check. The date check still passes at `not_after`. Time is O(n) for n fixed-size names. Extra space is O(1).

## `release_status`

A layer that fails can explain later symptoms. Set equality catches old or missing addresses. For n total addresses of bounded length, time and extra space are O(n) on average.

## Next practice

- Dual Stack Deployment Check
- Certificate Renewal Drill
