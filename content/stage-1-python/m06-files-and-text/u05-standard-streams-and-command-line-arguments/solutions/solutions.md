# Solutions

## Count matching lines from an input stream (`count_lines`)

Iterating over the stream lets the code process one line at a time. For n input characters and longest line length L, time is O(n) and extra memory is O(L).

## Parse a label and a repeat count (`parse_label_args`)

The parser handles positions, option names, and conversion. This interface accepts a fixed number of argument words. Scanning or converting text costs up to O(n) time and O(n) extra memory for n characters, with counts that fit a bounded integer size.

## Build a testable log tally command (`main`)

The argument check exits early with a distinct status and leaves stdin unread. For valid arguments, scanning n input characters takes O(n) time and O(L) extra memory for the largest line, plus space to format the count.

## Next practice

LeetCode Explore — Arrays 101.
