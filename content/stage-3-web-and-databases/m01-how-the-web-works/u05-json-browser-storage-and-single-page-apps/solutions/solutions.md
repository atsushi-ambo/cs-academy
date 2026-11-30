# Solutions: JSON, browser storage, and single-page apps

## `save_pins`

JSON handles quotes and other characters inside a list item. For n characters in the encoded list the work and saved space are O(n).

Next practice: Save a Filter Setting.

## `load_pins`

Parsing checks JSON syntax. The type checks enforce the shape the view can display. This takes O(n) time and space for n characters.

Next practice: Restore a List of Recent Searches.

## `open_view`

The URL belongs in history even when no view matches it. Appending is amortized O(1). A fixed-size path takes average O(1) to look up. The extra history entry takes O(1) space.

Next practice: Add Forward History.
