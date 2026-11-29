# Solutions

## `parse_port`

Text and range errors each get a clear message. The checks add O(1) time and O(1) extra space beyond converting the input string to an integer.

## `record_attempt`

Finally records completion on success and failure. Apart from the call, time is O(1) amortized or O(n) if the list grows. Working space is O(1) apart from list storage.

## `read_with_retry`

The loop calls read at most limit times without storing past failures. Apart from the calls, worst-case time is O(limit) and extra space is O(1).

## Next practice

LeetCode problem: String to Integer (atoi).
