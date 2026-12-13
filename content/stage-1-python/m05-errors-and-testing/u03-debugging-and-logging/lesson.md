# Debugging with print, the debugger, and logging

> Reference sheet. In the app you learn this unit step by step (`steps.yaml`).
> Use this page to review everything on one page.

## 1. A repeatable debugging loop

1. **Reproduce** the bug with the smallest possible input.
2. **Read** the traceback from the bottom up (exception type, message, failing line).
3. **Inspect** actual runtime values instead of guessing.
4. **Fix** the root cause and add a regression test.

## 2. Better print debugging: `repr()` and `f"{var=}"`

Plain `print()` hides types and whitespace. Use `f"{var=}"` to print both the
expression and its `repr()`:

```python
host = "web01 "
port = "443"
print(f"{host=} {port=}")
# host='web01 ' port='443'
```

## 3. The built-in debugger: `breakpoint()` and `pdb`

Insert `breakpoint()` in your script and run it in a terminal. Useful `pdb`
commands:

- `n` — execute the next line (step over calls)
- `s` — step into a function call
- `p <expr>` — print an expression's value
- `l` — list source code around the current line
- `c` — continue execution
- `q` — quit the debugger

## 4. Structured diagnostics with `logging`

Unlike `print()`, Python's `logging` module supports severity levels,
timestamps, and configurable outputs (**handlers** and **formatters**):

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("healthcheck")
logger.debug("skipped at INFO level")
logger.info("checking %s:%d", "web01", 443)
logger.warning("slow response: %dms", 820)
```

Standard levels: `DEBUG` (10) < `INFO` (20) < `WARNING` (30) < `ERROR` (40) <
`CRITICAL` (50).

## Summary

- Use `f"{var=}"` for quick, unambiguous inspection.
- Use `breakpoint()` / `pdb` when control flow or state changes are complex.
- Use `logging` in real tools and services so verbosity can be controlled
  without editing code.
