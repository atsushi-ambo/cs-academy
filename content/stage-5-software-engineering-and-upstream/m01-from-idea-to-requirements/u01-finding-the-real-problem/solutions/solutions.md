# Solutions

## `count_incidents`

Filter before counting distinct IDs. A single pass takes O(n) expected time for n notes. The set holds O(k) IDs for k distinct matches.

## `trial_status`

The sample guard runs before the outcome check. Summing Booleans takes O(n) time for n outcomes and O(1) extra space.

## `needs_more_evidence`

Sample size uses len, so it takes constant time per group. The pass takes O(g) time for g groups and O(k) space for k reported names.

## Next practice

- Renewal Attempts by Time Window
- One Report per Incident
