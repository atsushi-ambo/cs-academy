# Code review: giving and receiving

## Why
A one-character change can hide a disk alert. Review checks behavior before users depend on the patch.

## Diagram
```text
patch -> review claim -> check against requirement -> reply -> confirm the result
```
The reviewer checks the claim first. The author replies. The reviewer can then confirm the update.

## Example
```python
used = 90
expected = True
actual = used > 90
print(actual == expected)
```
This prints `False`. The patch skips 90%, but the rule says to alert at 90%.

## Common mistakes
A note that only says "fix this" gives the author no evidence to check.
An AI claim can sound right. Check its case using the requirement and a test.

## Real-world use
During a patch review, include the input that fails and the user effect. When replying, name the test you ran.

## Summary
Explain the location, evidence, and request. Verify claims before using them in a review decision.
