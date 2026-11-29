# Practice solutions

## `to_cents`

Split the text at the dot and rebuild the amount from whole numbers, so no float is ever involved. A text without a dot is whole dollars.
Time is O(k) for a text of k characters and extra space is O(k).

## `split_bill`

Everyone pays `total // people`. The `total % people` leftover cents go one each to the first people, so the shares add up exactly
and differ by at most one cent. Time and space are O(people).

## `format_cents`

`//` gives the dollars and `%` gives the rest. `zfill(2)` keeps the leading zero in '0.05'. The work is O(k) for k digits.

## `nearly_equal`

`abs(a - b) <= tolerance` is the tolerance test. The extra `a == b` makes equal infinities count as close,
because inf - inf is nan. A nan makes every comparison False, so it is never close to anything. Time and space are O(1).

## Next practice

LeetCode problem names: Add Strings, Fraction to Recurring Decimal, Sqrt(x).
Python docs tutorial: Floating-Point Arithmetic: Issues and Limitations.
