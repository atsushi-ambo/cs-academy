# Scope and side effects

## Why

Report functions should be clear about which data they change.
Two reports may share a list by accident.

## Follow the names

```text
caller's saved  -->  list ["db"]  <--  function's labels
```

Both names point to one list. Append through either name changes the shared list.
Assigning a new list to labels moves only the arrow on the right.

## Example

```python
def collect(label, labels=None):
    if labels is None:
        labels = []
    labels.append(label)
    return labels

print(collect("db"))
print(collect("api"))

```

This prints `['db']` and then `['api']`.

## Common mistakes

A list used as a default lives across calls. Create it inside the call instead.
A slice copies the outer list only. Inner lists would still be shared.

## At work

Build a new list for a report preview. Update the original only when the caller expects an edit.

## Summary

A name lives in a scope. Mutation changes an object, while rebinding changes a name.
Use `global` or `nonlocal` only when that outer assignment is part of your plan.

## Model answer

Both names can point to the same list. Append changes that list, so the caller can see the new label. Assignment gives the local name a different list.
