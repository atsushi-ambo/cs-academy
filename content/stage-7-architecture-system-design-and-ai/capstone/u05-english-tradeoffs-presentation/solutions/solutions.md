# Solutions

## `validate_talk_timing`

Checking all four timing and balance rules independently surfaces every issue at once while ensuring trade-offs receive at least 20% of the talk.
For s sections, this runs in O(s) time and O(1) extra space.

## `format_tradeoff_card`

Validating and stripping every field upfront guarantees a clean, complete 4-line trade-off summary without blank placeholders.
For total string length n, this runs in O(n) time and O(n) space.

## `score_presentation_deck`

Scanning slides once for bullet density and summing durations verifies that a deck is readable and fits the 4-to-5 minute window.
For b total bullets across s slides, this runs in O(s + b) time and O(1) extra space.
