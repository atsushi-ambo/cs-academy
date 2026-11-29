# Defining functions, parameters, return

## Why

A server report often uses the same rule for many records.
Give the rule one name, then call it with different arguments.

## Follow one call

```text
call: label(9)  -> body with delay = 9
use:  print(...) <- return "ok"
```

The caller sends 9 to the parameter named delay. The body sends the label back.

## Example

```python
def label(delay):
    if delay >= 10:
        return "slow"
    return "ok"

print(label(9))
print(label(10))

```

This prints `ok` and then `slow`.

## Common mistakes

Printing a value leaves no number or label for the caller to reuse.
Check every path for a return. A path that reaches the end gives `None`.

## At work

A report can store returned labels, count them, or write them to a log.

## Summary

Define parameters with `def`. Pass arguments in a call.
Return one value, a tuple, or `None`. Return early when the job is done.

## Model answer

A return sends a number back to the caller. The caller can add 1 to that number. A function that only prints the number gives the caller None.
