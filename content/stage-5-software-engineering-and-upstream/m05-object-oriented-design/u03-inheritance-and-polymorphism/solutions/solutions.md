# Practice solutions

## `PageAlert`

`PageAlert` overrides only what changes. Its `__init__` calls `super().__init__(text)` so the parent sets up `text`, and its `label` calls `super().label()` and adds the on-call name. The parent's `label` calls `self.severity()`, so the child's severity (3) shows up without rewriting the label. Every call takes O(1) time and O(1) space for short strings.

## `broadcast`

The loop calls `send` on each object and never asks its class, so a new subclass works with no change here. That is polymorphic dispatch. A failure is caught per channel, so one bad channel does not stop the rest. For n channels it takes O(n) time plus the cost of each send, and O(n) space for the result list.

## `WritableFile`

The parent keeps only the promise every file can keep: `read`. `write` lives in the subclass, which inherits `read` unchanged. Code that only reads can accept either class, and code that writes asks for a `WritableFile`. No subclass has to raise an error to remove a method. Reading is O(1). Appending builds a new string, which takes O(n) time for n characters.

## Next practice

Take one `if type(x) == ...` chain from your own scripts and replace it with a method on each class. Then try LeetCode Explore "Object-Oriented" style design problems such as Design Parking Lot or Design Elevator as class sketches: Design Parking System is a good start.
