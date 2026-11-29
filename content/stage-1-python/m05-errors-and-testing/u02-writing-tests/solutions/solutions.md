# Solutions

## `build_fee_checks`

Zero and the two sides of the fee change expose different bugs. The fixed set of tests adds O(1) time and O(1) extra space beyond the target calls.

## `build_slot_checks`

Each invalid edge gets its own check, so a missing range check cannot hide. The suite adds O(1) time and O(1) extra space beyond the fixed number of target calls.

## `build_host_checks`

The mixed case checks order, duplicates, and filtering, while the saved copy catches changes to the input. The checks and copy take O(n) time and O(n) extra space for n host entries, apart from the target.

## Next practice

LeetCode problem: Defanging an IP Address. Write tests for the rule before you implement it.
