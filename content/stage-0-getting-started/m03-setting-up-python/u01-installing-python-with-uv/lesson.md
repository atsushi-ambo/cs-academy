# Installing Python 3.13 with uv

## Why
Operating systems ship an older **system Python** that other OS tools depend on. Using `uv` lets you install Python 3.13 cleanly per project without touching system Python.

## Map
```text
uv python install 3.13   -> downloads a managed Python 3.13
uv python pin 3.13       -> writes "3.13" into .python-version
uv run python --version  -> runs the pinned Python version
```

## Example
```sh
uv python install 3.13
uv python pin 3.13
uv run python --version
```
This prints `Python 3.13.x` inside your project folder.

## Common mistake
Comparing version strings like `"3.9" > "3.13"` as plain text. Alphabetically `"9"` comes after `"1"`, so `"3.9"` looks larger than `"3.13"` unless you compare integers `(3, 9) < (3, 13)`.

## At work
Teams commit `.python-version` and `uv.lock` so every teammate and CI runner uses the exact same Python and packages.

## Summary
Use `uv` to install and pin Python 3.13 per project, leave system Python alone, and always compare versions as tuples of integers.
