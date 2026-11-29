# Solutions

## Build a counter for one shelf (`Counter`)

Each instance keeps its count as an attribute. With integers of bounded size, construction and each update use O(1) time and extra memory.

## Give a bin a readable label (`Bin`)

The label's representation preserves quotes and special characters. For bounded-size counts and n characters in the representation, time and extra memory are O(n).

## Track spare parts with an Inventory (`Inventory`)

For n starting items, construction uses O(n) time and space. With bounded-size keys and counts, lookup and add take O(1) time on average. Counting stored names with len takes O(1) time. The dictionary uses O(k) space for k stored items.

## Next practice

LeetCode — Design Parking System.
