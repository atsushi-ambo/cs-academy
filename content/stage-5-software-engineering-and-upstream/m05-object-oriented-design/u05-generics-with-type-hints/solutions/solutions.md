# Solutions

## Link a list, a fallback, and the result (`last_or`)

One type variable tells the checker how the return type relates to the arguments.
Indexing and choosing a fallback take O(1) time and extra space.

### Next practice

- Return the second item or a fallback

## Implement an independent generic slot (`Slot`)

The type parameter connects writes and reads. The behavior tests also check that instances stay separate.
Getting or replacing one reference costs O(1) time and extra space.

### Next practice

- Read a generic slot with a default

## Project: build a typed job queue (`WorkQueue`)

The queue preserves item order and lets callers choose the item type. Each add or take uses O(1) time.
With n pending items, stored references use O(n) space.

### Next practice

- Drain a typed queue into a list
