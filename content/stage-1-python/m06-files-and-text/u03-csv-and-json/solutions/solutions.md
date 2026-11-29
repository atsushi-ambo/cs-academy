# Solutions

## List quantities from named CSV columns (`read_quantities`)

DictReader supplies the named field as a string. With bounded-size quantities, n characters take O(n) time and O(n) memory for the text and results.

## Write rows that can be read back (`write_stock_csv`)

The writer handles quoting, line breaks, and integer field text. For n output characters, the work and memory are O(n).

## Export an inventory CSV file as JSON (`inventory_to_json`)

An existing target can name the source file even when the paths differ. Check with `samefile` before writing. The list keeps repeated names and row order. `ensure_ascii=False` keeps non-ASCII text readable in the JSON. For n characters across the files and bounded-size quantities, time and memory are O(n).

## Next practice

LeetCode Explore — Array and String.
