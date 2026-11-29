# Solutions

## `with_label`

The copy and append leave the input list untouched. The copy takes O(n) time and O(n) space for n input labels.

## `collect_label`

The None check keeps an explicit empty list. Append takes O(1) amortized time, or O(n) during growth. Working space is O(1) apart from list storage.

## `count_label`

The count is local, so calls do not share it. For n labels of fixed maximum length, time is O(n) and extra space is O(1).

## Next practice

LeetCode problem: Number of Good Pairs.
