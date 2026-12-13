# How to read official documentation

## Why
Blog posts get outdated quickly, while official documentation stays accurate for your exact Python version. Learning to scan a doc page in 30 seconds saves hours.

## Map
```text
str.split(sep=None, maxsplit=-1)   <-- 1. Signature: both params have defaults (optional)
Return a list of the words...      <-- 2. Return value & behavior
Added in version 3.9               <-- 3. Version badge: check against your Python!
```

## Example
Look at `dict.get(key, default=None)`:
- `key` has no `=`, so it is **required**.
- `default=None` has a **default value**, so it is **optional**.
- Return value: the value for `key`, or `default` if `key` is missing.

## Common mistake
Trying to read an entire documentation page from top to bottom. Instead, jump straight to the **signature**, **return value**, **example**, and **version badges**.

## At work
You can also read official docs offline right in the terminal with `python3 -c 'help(str.split)'` — it shows the built-in **docstring**.

## Summary
Scan official docs in four places: signature (required vs optional), return value vs side effects, short example, and version badges.
