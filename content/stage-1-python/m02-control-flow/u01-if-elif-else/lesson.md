# if, elif, else

A disk monitor needs one label per reading. Order your checks so a broad rule cannot hide a special case.

```text
used >= 95? -- yes --> critical
    |
    no
    v
used >= 80? -- yes --> warning
    |
    no
    v
    ok
```

Read down the diagram only when a check fails. A passing check goes right to one label.

## Example

```python
used = 95
if used >= 95:
    print("critical")
elif used >= 80:
    print("warning")
else:
    print("ok")
```

Expect `critical`.

## Common mistakes

- Putting the warning check first catches critical readings too.
- Two separate if statements can both run. In a single chain, only one branch can run.
- A guard after a return comes too late. Check invalid or missing inputs before using them.

## At work

Test exact boundaries for alerts and HTTP code ranges. Include an exhausted retry counter in your checks.

## Takeaway

Guard unusable input early. Put special cases before general checks and test each boundary.

## Model answer

If the warning check runs first, it matches 95% and the chain ends. I put the critical check first. I test 94%, 95%, and 96% to see where the label changes.
