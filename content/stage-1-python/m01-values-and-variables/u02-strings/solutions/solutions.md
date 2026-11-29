# Strings solutions

## `service_slug`

Strip before replacing spaces, so edge spaces never turn into dashes. For n characters, time is O(n). Intermediate strings and the output can take O(n) space.

## `timing_label`

The count width is a minimum, so wide counts keep all their digits. The time always shows two decimal places. Time and result space are O(1) for the stated bounds.

## `parse_event`

Two cuts leave any later separator in the message. Stripping each field preserves the inner spaces. For a line of n characters, worst-case time and space are O(n).

## Next practice

LeetCode Explore: Array and String.
